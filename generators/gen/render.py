from psroot import ROOT
import math
import subprocess
import sys
import json
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter

from sprites import make_sprite
from audio import build_audio

W, H, FPS = 1080, 1920, 30
COLS, ROWS = 11, 12
GX0, GY0, CELL = 150, 590, 72
PUZZLE_T = 6.4
TOTAL_T = 10.0
SPR = 58
FONT_SCRIPT = ROOT + "/fonts/DancingScript%5Bwght%5D.ttf"
FONT_COND = ROOT + "/fonts/Oswald%5Bwght%5D.ttf"
LETTERS = "ABCDEFGHIJK"

KIND_CFG = {
    #            move duration, gap range, density
    "bird":      dict(dur=0.36, gap=(0.7, 2.2), n=58),
    "fish":      dict(dur=0.60, gap=(0.8, 2.4), n=56),
    "butterfly": dict(dur=0.70, gap=(0.9, 2.4), n=54),
    "bee":       dict(dur=0.30, gap=(0.6, 2.0), n=58),
    "ladybug":   dict(dur=0.95, gap=(0.9, 2.3), n=54),
}
TOP_VIEW = {"butterfly", "ladybug"}


def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght is not None:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def paper(rng):
    base = np.full((H, W), 244.0)
    blot = gaussian_filter(rng.standard_normal((H // 8, W // 8)), 10)
    blot = np.kron(blot / (np.abs(blot).max() + 1e-6), np.ones((8, 8)))
    grain = gaussian_filter(rng.standard_normal((H, W)), 0.7) * 3.2
    yy, xx = np.mgrid[0:H, 0:W]
    vig = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2
    g = base + blot * 4 + grain - vig * 14
    g = np.clip(g, 0, 255)
    rgb = np.stack([g, g, g - 2], -1).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")


def grid_layer(rng):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgba(0.18, 0.18, 0.18, 0.95)
    c.set_line_cap(cairo.LINE_CAP_BUTT)

    def rough_line(x0, y0, x1, y1, width):
        L = math.hypot(x1 - x0, y1 - y0)
        steps = int(L / 7)
        for i in range(steps):
            if rng.random() < 0.05:
                continue
            t0 = i / steps
            t1 = (i + 0.85 + rng.random() * 0.15) / steps
            jx, jy = rng.normal(0, 0.35, 2)
            c.set_line_width(width * (0.75 + 0.5 * rng.random()))
            c.move_to(x0 + (x1 - x0) * t0 + jx, y0 + (y1 - y0) * t0 + jy)
            c.line_to(x0 + (x1 - x0) * t1 + jx, y0 + (y1 - y0) * t1 + jy)
            c.stroke()

    gx1, gy1 = GX0 + COLS * CELL, GY0 + ROWS * CELL
    for i in range(COLS + 1):
        x = GX0 + i * CELL
        rough_line(x, GY0, x, gy1, 3.0 if i in (0, COLS) else 2.0)
    for j in range(ROWS + 1):
        y = GY0 + j * CELL
        rough_line(GX0, y, gx1, y, 3.0 if j in (0, ROWS) else 2.0)
    s.flush()
    a = np.frombuffer(s.get_data(), dtype=np.uint8).reshape(H, W, 4)
    img = Image.frombuffer("RGBA", (W, H), a[..., [2, 1, 0, 3]].tobytes())
    return img


def text_center(d, x, y, txt, f, fill):
    bb = d.textbbox((0, 0), txt, font=f)
    d.text((x - (bb[0] + bb[2]) / 2, y - (bb[1] + bb[3]) / 2), txt, font=f, fill=fill)


def build_background(cfg, rng):
    img = paper(rng)
    grid = grid_layer(rng)
    img.paste(grid, (0, 0), grid)
    d = ImageDraw.Draw(img)
    ink = (42, 42, 42)
    ft = font(FONT_SCRIPT, 86, 520)
    fs = font(FONT_SCRIPT, 58, 560)
    text_center(d, W / 2, 282, cfg["line1"], ft, ink)
    text_center(d, W / 2, 388, cfg["line2"], ft, ink)
    text_center(d, W / 2, 486, cfg["line3"], fs, ink)
    fl = font(FONT_COND, 28, 500)
    for i, L in enumerate(LETTERS):
        text_center(d, GX0 + (i + 0.5) * CELL, GY0 - 26, L, fl, (50, 50, 50))
    for j in range(ROWS):
        text_center(d, GX0 - 28, GY0 + (j + 0.5) * CELL, str(j + 1), fl, (50, 50, 50))
    # soften very slightly so text sits in the paper
    img = img.filter(ImageFilter.GaussianBlur(0.4))
    return img


class Agent:
    pass


def ease(p):
    return 0.5 - 0.5 * math.cos(math.pi * p)


def simulate(kind, rng):
    kc = KIND_CFG[kind]
    cells = [(c, r) for r in range(ROWS) for c in range(COLS)]
    idx = rng.choice(len(cells), kc["n"], replace=False)
    # static one: interior cell
    interior = [i for i in idx if 1 <= cells[i][0] <= COLS - 2 and 1 <= cells[i][1] <= ROWS - 2]
    static_i = interior[rng.integers(len(interior))]
    occ = set()
    agents = []
    for i in idx:
        a = Agent()
        a.cell = cells[i]
        occ.add(a.cell)
        a.ox, a.oy = rng.uniform(-6, 6, 2)
        a.facing = 1 if rng.random() < 0.6 else -1
        a.rot = rng.uniform(-8, 8)
        a.angle = rng.uniform(0, 360) if kind == "ladybug" else 0.0
        a.static = (i == static_i)
        a.move = None
        a.next_t = rng.uniform(0.05, 2.6)
        a.moves = 0
        agents.append(a)

    def cell_xy(cell, ox, oy):
        return GX0 + (cell[0] + 0.5) * CELL + ox, GY0 + (cell[1] + 0.5) * CELL + oy

    nframes = int(round(TOTAL_T * FPS))
    pf = int(round(PUZZLE_T * FPS))
    states = []
    events = []
    for f in range(pf):
        t = f / FPS
        frame = []
        for a in agents:
            if a.move is None and not a.static and t >= a.next_t:
                nb = [(a.cell[0] + dx, a.cell[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                      if (dx or dy)]
                nb = [n for n in nb if 0 <= n[0] < COLS and 0 <= n[1] < ROWS and n not in occ]
                if nb:
                    tgt = nb[rng.integers(len(nb))]
                    occ.add(tgt)
                    nox, noy = rng.uniform(-6, 6, 2)
                    p0 = cell_xy(a.cell, a.ox, a.oy)
                    p1 = cell_xy(tgt, nox, noy)
                    dur = kc["dur"] * rng.uniform(0.85, 1.2)
                    a.move = dict(t0=t, dur=dur, p0=p0, p1=p1, src=a.cell, tgt=tgt, nox=nox, noy=noy,
                                  ang0=a.angle, ang1=math.degrees(math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0])),
                                  rot0=a.rot, rot1=rng.uniform(-8, 8), seed=rng.random() * 100)
                    dx = p1[0] - p0[0]
                    if abs(dx) > 1 and kind not in TOP_VIEW:
                        a.facing = 1 if dx > 0 else -1
                    events.append(t)
                    a.moves += 1
                else:
                    a.next_t = t + 0.2
            if a.move is not None:
                m = a.move
                p = min(1.0, (t - m["t0"]) / m["dur"])
                x, y, rot, sx = motion(kind, a, m, p, t)
                if p >= 1.0:
                    occ.discard(m["src"])
                    a.cell = m["tgt"]
                    a.ox, a.oy = m["nox"], m["noy"]
                    a.rot = m["rot1"]
                    if kind == "ladybug":
                        a.angle = m["ang1"]
                    a.move = None
                    a.next_t = t + rng.uniform(*kc["gap"])
            else:
                x, y = cell_xy(a.cell, a.ox, a.oy)
                rot = a.angle if kind == "ladybug" else a.rot
                sx = 1.0
            frame.append((x, y, rot, sx, a.facing))
        states.append(frame)
    for f in range(pf, nframes):
        states.append(states[pf - 1])
    st = [a for a in agents if a.static][0]
    min_moves = min(a.moves for a in agents if not a.static)
    answer = f"{LETTERS[st.cell[0]]}{st.cell[1] + 1}"
    return states, events, answer, min_moves


def lerp_angle(a0, a1, p):
    d = (a1 - a0 + 540) % 360 - 180
    return a0 + d * p


def motion(kind, a, m, p, t):
    (x0, y0), (x1, y1) = m["p0"], m["p1"]
    f = a.facing
    if kind == "bird":
        e = ease(p)
        x = x0 + (x1 - x0) * e
        y = y0 + (y1 - y0) * e - 28 * math.sin(math.pi * p)
        rot = m["rot0"] + (m["rot1"] - m["rot0"]) * e + f * 20 * math.sin(2 * math.pi * p)
        return x, y, rot, 1.0
    if kind == "fish":
        e = ease(p)
        x = x0 + (x1 - x0) * e
        y = y0 + (y1 - y0) * e
        rot = m["rot0"] + (m["rot1"] - m["rot0"]) * e + 11 * math.sin(4 * math.pi * p) * math.sin(math.pi * p)
        return x, y, rot, 1.0
    if kind == "butterfly":
        e = ease(p)
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) + 1e-6
        px, py = -dy / L, dx / L
        wob = 10 * math.sin(3 * math.pi * p)
        x = x0 + dx * e + px * wob
        y = y0 + dy * e + py * wob - 30 * math.sin(math.pi * p)
        rot = m["rot0"] + (m["rot1"] - m["rot0"]) * e - (dx / L) * 16 * math.sin(math.pi * p)
        flap = abs(math.cos(2 * math.pi * 5.5 * (t - m["t0"])))
        sx = 1.0 - (1.0 - (0.3 + 0.7 * flap)) * min(1.0, math.sin(math.pi * p) * 3)
        return x, y, rot, sx
    if kind == "bee":
        e = ease(p)
        env = math.sin(math.pi * p)
        jx = 4 * math.sin(t * 61 + m["seed"]) * env
        jy = 4 * math.sin(t * 47 + m["seed"] * 2) * env
        x = x0 + (x1 - x0) * e + jx
        y = y0 + (y1 - y0) * e + jy - 12 * env
        rot = m["rot0"] + (m["rot1"] - m["rot0"]) * e + f * 10 * math.sin(2 * math.pi * p)
        return x, y, rot, 1.0
    if kind == "ladybug":
        turn = 0.3
        if p < turn:
            ang = lerp_angle(m["ang0"], m["ang1"], ease(p / turn))
            return x0, y0, ang, 1.0
        q = (p - turn) / (1 - turn)
        e = ease(q)
        wig = 3 * math.sin(q * math.pi * 6)
        x = x0 + (x1 - x0) * e
        y = y0 + (y1 - y0) * e
        return x, y, m["ang1"] + wig, 1.0
    raise ValueError(kind)


def render_sprite(base, rot, sx, facing):
    s = base
    if facing < 0:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    if sx < 0.999:
        w = max(4, int(round(s.width * sx)))
        s2 = Image.new("RGBA", s.size, (0, 0, 0, 0))
        r = s.resize((w, s.height), Image.BICUBIC)
        s2.paste(r, ((s.width - w) // 2, 0))
        s = s2
    if abs(rot) > 0.05:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    return s


def outro_overlay(cfg, frame_img, k):
    # k: seconds since outro start
    dark = Image.new("RGB", (W, H), (34, 34, 34))
    out = Image.blend(frame_img, dark, 0.78)
    d = ImageDraw.Draw(out)
    pop = min(1.0, k / 0.28)
    # ease-out-back
    s = 1 + 2.2 * (pop - 1) ** 3 + 1.2 * (pop - 1) ** 2 if pop < 1 else 1.0
    alpha = min(1.0, k / 0.12)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    fb = font(FONT_COND, max(8, int(118 * s)), 600)
    fsub = font(FONT_SCRIPT, max(8, int(66 * s)), 600)
    text_center(ld, W / 2, 880, cfg["outro1"], fb, (255, 255, 255, int(255 * alpha)))
    text_center(ld, W / 2, 1000, cfg["outro2"], fsub, (255, 255, 255, int(235 * alpha)))
    out.paste(layer, (0, 0), layer)
    return out


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    if not cfg["out"].startswith("/"):
        cfg["out"] = ROOT + "/" + cfg["out"]
        import os as _o; _o.makedirs(_o.path.dirname(cfg["out"]), exist_ok=True)
    kind = cfg["kind"]
    rng = np.random.default_rng(cfg["seed"])
    for attempt in range(30):
        states, events, answer, min_moves = simulate(kind, rng)
        if min_moves >= 2:
            break
    bg = build_background(cfg, rng)
    sprites = [make_sprite(kind, seed=cfg["seed"] * 100 + i, out=SPR) for i in range(6)]
    audio_path = cfg["out"].replace(".mp4", ".wav")
    build_audio(kind, events, PUZZLE_T, TOTAL_T, audio_path, seed=cfg["seed"])
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", audio_path, "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
           "-movflags", "+faststart", cfg["out"]]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    pf = int(round(PUZZLE_T * FPS))
    last = None
    for f, frame in enumerate(states):
        if f < pf:
            img = bg.copy()
            for i, (x, y, rot, sx, facing) in enumerate(frame):
                spr = render_sprite(sprites[i % len(sprites)], rot, sx, facing)
                img.paste(spr, (int(round(x - spr.width / 2)), int(round(y - spr.height / 2))), spr)
            last = img
        else:
            img = outro_overlay(cfg, last, (f - pf) / FPS)
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    proc.wait()
    print(json.dumps({"out": cfg["out"], "answer": answer, "min_moves": min_moves, "events": len(events)}))


if __name__ == "__main__":
    main(sys.argv[1])
