from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy.ndimage import gaussian_filter
from common import *

OUT = ROOT + "/p2/out/Puzzle 10 - neon memory test.mp4"
WAV = ROOT + "/p2/out/p10.wav"
T_SHOW, T_HIDE, T_Q, T_END, TOTAL = 0.6, 4.6, 5.0, 11.0, 13.0
GX = [250, 540, 830]
GY = [640, 900, 1160]
BOX = 220
NEON = {
    "pink": (255, 60, 200), "cyan": (40, 230, 255), "lime": (120, 255, 90),
    "yellow": (255, 230, 60), "orange": (255, 140, 40), "purple": (170, 110, 255),
}


def shape_path(c, kind, r):
    if kind == "star":
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.42
            (c.move_to if i == 0 else c.line_to)(rr * math.cos(a), rr * math.sin(a))
        c.close_path()
    elif kind == "heart":
        c.move_to(0, r * 0.85)
        c.curve_to(-r * 1.25, -r * 0.05, -r * 0.6, -r * 1.05, 0, -r * 0.4)
        c.curve_to(r * 0.6, -r * 1.05, r * 1.25, -r * 0.05, 0, r * 0.85)
        c.close_path()
    elif kind == "bolt":
        pts = [(0.15, -1), (-0.55, 0.12), (-0.05, 0.12), (-0.2, 1), (0.55, -0.15), (0.05, -0.15)]
        for i, (x, y) in enumerate(pts):
            (c.move_to if i == 0 else c.line_to)(x * r, y * r)
        c.close_path()
    elif kind == "moon":
        c.arc(0, 0, r * 0.85, math.radians(50), math.radians(310))
        c.arc_negative(r * 0.38, -r * 0.05, r * 0.62, math.radians(260), math.radians(100))
        c.close_path()
    elif kind == "triangle":
        c.move_to(0, -r * 0.9); c.line_to(r * 0.9, r * 0.7); c.line_to(-r * 0.9, r * 0.7); c.close_path()
    elif kind == "circle":
        c.arc(0, 0, r * 0.8, 0, 2 * math.pi)
    elif kind == "diamond":
        c.move_to(0, -r); c.line_to(r * 0.7, 0); c.line_to(0, r); c.line_to(-r * 0.7, 0); c.close_path()
    elif kind == "square":
        c.rectangle(-r * 0.7, -r * 0.7, r * 1.4, r * 1.4)
    elif kind == "plus":
        w = r * 0.32
        pts = [(-w, -r), (w, -r), (w, -w), (r, -w), (r, w), (w, w), (w, r), (-w, r), (-w, w), (-r, w), (-r, -w), (-w, -w)]
        for i, (x, y) in enumerate(pts):
            (c.move_to if i == 0 else c.line_to)(x * 0.85, y * 0.85)
        c.close_path()


def neon_shape(c, kind, x, y, r, col, alpha=1.0):
    c.save(); c.translate(x, y)
    shape_path(c, kind, r)
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, alpha)
    c.set_line_width(10)
    c.stroke_preserve()
    c.set_source_rgba(1, 1, 1, 0.85 * alpha)
    c.set_line_width(3)
    c.stroke()
    c.restore()


def neon_box(c, x, y, col, alpha=1.0, lw=5):
    c.save()
    s = BOX / 2
    rr = 26
    c.new_sub_path()
    c.arc(x + s - rr, y - s + rr, rr, -math.pi / 2, 0)
    c.arc(x + s - rr, y + s - rr, rr, 0, math.pi / 2)
    c.arc(x - s + rr, y + s - rr, rr, math.pi / 2, math.pi)
    c.arc(x - s + rr, y - s + rr, rr, math.pi, 1.5 * math.pi)
    c.close_path()
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, alpha)
    c.set_line_width(lw)
    c.stroke()
    c.restore()


def background(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top = np.array([12, 4, 28], np.float32)
    bot = np.array([40, 6, 60], np.float32)
    p = (yy / H)[..., None]
    img = top * (1 - p) + bot * p
    # synthwave floor grid
    hz = 1420
    m = yy > hz
    depth = np.where(m, (yy - hz) / (H - hz), 0)
    z = 1 / np.maximum(depth, 0.02)
    hl = m & ((z % 1.0) < 0.06 * z / 3 + 0.05)
    vx = (xx - W / 2) / np.maximum(depth, 0.02)
    vl = m & ((np.abs(vx) % 160) < 4 / np.maximum(depth, 0.05))
    line = (hl | vl) & m
    fade = np.clip(depth * 1.6, 0, 1)[..., None]
    img = np.where(line[..., None], img * (1 - fade) + np.array([255, 60, 200]) * 0.55 * fade + img * fade * 0.4, img)
    img += gaussian_filter(rng.standard_normal((H, W)), 0.8)[..., None] * 2
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def text_layer(items):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (x, y, txt, f, col) in items:
        d.text((x, y), txt, font=f, fill=col + (255,), anchor="mm")
    return lay


def main():
    rng = np.random.default_rng(1010)
    shapes = ["star", "heart", "bolt", "moon", "triangle", "circle", "diamond", "square", "plus"]
    rng.shuffle(shapes)
    cols = list(NEON.keys())
    colors = [cols[i % 6] for i in rng.permutation(9)]
    target = int(rng.choice([0, 2, 6, 8, 1, 3, 5, 7]))  # avoid centre
    tr, tc = divmod(target, 3)
    distract = [s for s in shapes if s != shapes[target]]
    rng.shuffle(distract)
    opts = [shapes[target]] + distract[:3]
    rng.shuffle(opts)
    answer = "ABCD"[opts.index(shapes[target])]

    bg = background(rng)
    title = glow(text_layer([(W / 2, 250, "MEMORY TEST", font("archivo", 108), NEON["pink"])]), 16, 1.6)
    sub_mem = glow(text_layer([(W / 2, 370, "memorize in 4 seconds", font("poppins_b", 50), NEON["cyan"])]), 10, 1.2)
    sub_q = glow(text_layer([(W / 2, 370, "what was in the glowing box?", font("poppins_b", 48), NEON["yellow"])]), 10, 1.2)

    # memorise grid layer
    s, c = surf()
    for i in range(9):
        r_, c_ = divmod(i, 3)
        neon_box(c, GX[c_], GY[r_], (120, 80, 200), 0.6, 4)
        neon_shape(c, shapes[i], GX[c_], GY[r_], 68, NEON[colors[i]])
    grid_full = glow(s2pil(s), 16, 1.5)
    s, c = surf()
    for i in range(9):
        r_, c_ = divmod(i, 3)
        neon_box(c, GX[c_], GY[r_], (120, 80, 200), 0.6, 4)
    grid_empty = glow(s2pil(s), 12, 1.2)
    s, c = surf()
    neon_box(c, GX[tc], GY[tr], NEON["pink"], 1.0, 8)
    hl = glow(s2pil(s), 18, 1.8)
    hl = Image.alpha_composite(hl, glow(text_layer([(GX[tc], GY[tr] + 4, "?", font("archivo", 130), (255, 255, 255))]), 14, 1.4))
    # options
    s, c = surf()
    OX = [210, 430, 650, 870]
    OY = 1430
    for k, o in enumerate(opts):
        neon_shape(c, o, OX[k], OY, 56, (235, 235, 255))
    opt_lay = glow(s2pil(s), 12, 1.2)
    opt_lay = Image.alpha_composite(opt_lay, glow(text_layer(
        [(OX[k], OY + 110, "ABCD"[k], font("archivo", 60), NEON["cyan"]) for k in range(4)]), 10, 1.2))

    enc = Encoder(OUT)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        img = bg.copy()
        # title flicker-on
        if t < 0.5:
            on = (f % 3 != 0) or t > 0.35
            if on:
                img.alpha_composite(title)
        else:
            img.alpha_composite(title)
        if T_SHOW <= t < T_HIDE:
            img.alpha_composite(sub_mem)
            k = t - T_SHOW
            g = grid_full
            if k < 0.25:
                g = Image.fromarray((np.array(g).astype(np.float32) * [1, 1, 1, ease(k / 0.25)]).astype(np.uint8))
            img.alpha_composite(g)
            rem = int(math.ceil(T_HIDE - t))
            img.alpha_composite(glow(text_layer([(W / 2, 1390, str(rem), font("archivo", 120), NEON["yellow"])]), 12, 1.3))
        elif T_HIDE <= t < T_Q:
            # glitch: RGB split + slice jitter
            k = (t - T_HIDE) / (T_Q - T_HIDE)
            g = grid_full if (f % 2 == 0 and k < 0.6) else grid_empty
            a = np.array(g)
            sh = int(30 * (1 - k))
            out = np.zeros_like(a)
            out[..., 0] = np.roll(a[..., 0], sh, axis=1)
            out[..., 1] = a[..., 1]
            out[..., 2] = np.roll(a[..., 2], -sh, axis=1)
            out[..., 3] = np.maximum.reduce([np.roll(a[..., 3], sh, 1), a[..., 3], np.roll(a[..., 3], -sh, 1)])
            for _ in range(6):
                y0 = int(rng.integers(500, 1300)); hgt = int(rng.integers(10, 60))
                out[y0:y0 + hgt] = np.roll(out[y0:y0 + hgt], int(rng.integers(-60, 60)), axis=1)
            img.alpha_composite(Image.fromarray(out))
        elif t >= T_Q:
            img.alpha_composite(sub_q)
            img.alpha_composite(grid_empty)
            pulse = 0.65 + 0.35 * math.sin(2 * math.pi * 1.6 * (t - T_Q))
            img.alpha_composite(Image.fromarray((np.array(hl).astype(np.float32) * [1, 1, 1, pulse]).astype(np.uint8)))
            k = t - T_Q
            if k < 0.3:
                img.alpha_composite(Image.fromarray((np.array(opt_lay).astype(np.float32) * [1, 1, 1, k / 0.3]).astype(np.uint8)))
            else:
                img.alpha_composite(opt_lay)
            if t < T_END:
                rem = T_END - t
                d = ImageDraw.Draw(img)
                x0, x1, y = 160, 920, 1620
                d.rounded_rectangle((x0, y - 10, x1, y + 10), 10, fill=(60, 30, 90))
                col = NEON["cyan"] if rem > 3 else NEON["pink"]
                d.rounded_rectangle((x0, y - 10, x0 + (x1 - x0) * rem / (T_END - T_Q), y + 10), 10, fill=col)
            else:
                k2 = t - T_END
                sc = ease_out_back(k2 / 0.3)
                if sc > 0.02:
                    img.alpha_composite(glow(text_layer([(W / 2, 1640, "comment A, B, C or D",
                                                          font("poppins_b", max(6, int(64 * sc))), NEON["yellow"])]), 12, 1.4))
        enc.write(img)

    # ---- audio: synthwave arp ----
    mix = Mix(TOTAL, seed=10)
    r = mix.rng
    bpm = 100
    beat = 60 / bpm
    chords = [(45, 52, 57, 60), (41, 48, 53, 57), (43, 50, 55, 59), (40, 47, 52, 55)]
    t = 0.0
    ci = 0
    while t < TOTAL - 0.5:
        ch = chords[ci % 4]
        bar = beat * 4
        mix.add(pad_note([midi(n) for n in ch], min(bar, TOTAL - t), 0.12, 1500), t)
        for k in range(16):
            ts = t + k * beat / 4
            if ts >= TOTAL - 0.3:
                break
            n = ch[[0, 1, 2, 3, 2, 1][k % 6]] + 12
            tq = tt(beat / 4 * 0.95)
            ph = np.cumsum(np.full(len(tq), midi(n))) / SR
            saw = 2 * (ph % 1) - 1
            pl = lp(saw, 2600) * np.exp(-tq / 0.07)
            g = 0.10 if T_HIDE <= ts < T_Q else (0.14 if ts < T_Q else 0.09)
            mix.add(pl * g, ts, pan=0.35 if k % 2 else -0.35)
        for k in range(4):
            mix.add(sfx_kick(0.45), t + k * beat)
            mix.add(sfx_hat(r, 0.1), t + k * beat + beat / 2)
        t += bar
        ci += 1
    for k in range(4):
        mix.add(sfx_beep(1318.5, 0.08, 0.25), T_SHOW + k)
    gl = hp(r.standard_normal(int(0.4 * SR)), 800) * (np.sign(np.sin(np.arange(int(0.4 * SR)) / SR * 2 * np.pi * 37)) * 0.5 + 0.5)
    mix.add(gl * np.linspace(1, 0, len(gl)) * 0.35, T_HIDE)
    mix.add(sfx_whoosh(r, 0.4, 300, 6000, 0.4), T_HIDE)
    for s in range(int(T_END - T_Q)):
        mix.add(sfx_tick(r, 2600, 0.35), T_Q + s)
        if T_END - (T_Q + s) <= 3:
            mix.add(sfx_beep(988, 0.1, 0.28), T_Q + s)
    mix.add(sfx_boom(r, 0.75), T_END)
    mix.add(sfx_ding(1568, 0.35), T_END + 0.05)
    mix.save(WAV)
    enc.finish(WAV)
    return answer, shapes[target], colors[target]


if __name__ == "__main__":
    print("answer", main())
