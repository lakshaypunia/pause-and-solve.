from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from common import *
from glass_sim import GLASSES, OUTLETS, simulate

OUT = ROOT + "/p3/out/Puzzle 12 - which glass fills first.mp4"
WAV = ROOT + "/p3/out/p12.wav"
T_POUR0, T_POUR1, POUR_LVL = 0.5, 2.7, 0.24
T_CD = 15.0
NAVY = (28, 40, 72)
ORANGE = (255, 122, 40)


def bgimg(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = (yy / H)[..., None]
    c0 = np.array([250, 244, 232], np.float32)
    c1 = np.array([214, 236, 236], np.float32)
    img = c0 * (1 - p) + c1 * p
    img += gaussian_filter(rng.standard_normal((H, W)), 0.8)[..., None] * 2.2
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def outlet_xy(g, o):
    G = GLASSES[g]
    x = G["x"] - G["w"] / 2 if o["side"] == "L" else G["x"] + G["w"] / 2
    return x, G["yb"] - o["frac"] * G["h"]


def pipe_path(g, o):
    x0, y0 = outlet_xy(g, o)
    T = GLASSES[o["to"]]
    tx, ttop = T["x"], T["yb"] - T["h"]
    return [(x0, y0), (tx, y0), (tx, ttop - 18)]


def draw_pipes(c):
    for g, outs in OUTLETS.items():
        for o in outs:
            pts = pipe_path(g, o)
            for lw, col in ((30, (0.30, 0.34, 0.40)), (20, (0.70, 0.74, 0.80))):
                c.set_line_width(lw)
                c.set_line_cap(cairo.LINE_CAP_BUTT)
                c.set_line_join(cairo.LINE_JOIN_ROUND)
                c.set_source_rgb(*col)
                c.move_to(*pts[0])
                for p in pts[1:]:
                    c.line_to(*p)
                c.stroke()
            # highlight
            c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.6)
            c.move_to(pts[0][0], pts[0][1] - 5); c.line_to(pts[1][0], pts[1][1] - 5); c.stroke()
            # spout lip
            ex, ey = pts[-1]
            c.set_source_rgb(0.30, 0.34, 0.40)
            c.rectangle(ex - 19, ey - 4, 38, 10); c.fill()
            if o["blocked"]:
                if abs(pts[1][0] - pts[0][0]) > 120:
                    mx, my = (pts[0][0] + pts[1][0]) / 2, pts[0][1]
                else:
                    mx, my = pts[1][0], (pts[1][1] + pts[2][1]) / 2
                c.arc(mx, my, 30, 0, 2 * math.pi)
                c.set_source_rgb(0.90, 0.16, 0.20); c.fill()
                c.set_source_rgb(1, 1, 1)
                c.rectangle(mx - 17, my - 5, 34, 10); c.fill()


def draw_glass(c, g, level):
    G = GLASSES[g]
    x0, x1 = G["x"] - G["w"] / 2, G["x"] + G["w"] / 2
    yb, yt = G["yb"], G["yb"] - G["h"]
    # body tint
    c.rectangle(x0, yt, G["w"], G["h"])
    c.set_source_rgba(0.75, 0.9, 1.0, 0.25); c.fill()
    if level > 0:
        wy = yb - level * G["h"]
        grd = cairo.LinearGradient(0, wy, 0, yb)
        grd.add_color_stop_rgba(0, 0.30, 0.66, 0.98, 0.92)
        grd.add_color_stop_rgba(1, 0.12, 0.42, 0.85, 0.95)
        c.rectangle(x0 + 3, wy, G["w"] - 6, yb - wy - 3)
        c.set_source(grd); c.fill()
        c.set_source_rgba(0.75, 0.9, 1, 0.9)
        c.rectangle(x0 + 3, wy, G["w"] - 6, 5); c.fill()
    # outline (open top)
    c.set_line_width(6)
    c.set_source_rgb(*[v / 255 for v in NAVY])
    c.move_to(x0, yt - 4); c.line_to(x0, yb); c.line_to(x1, yb); c.line_to(x1, yt - 4)
    c.stroke()
    # rim lips
    c.set_line_width(6)
    c.move_to(x0 - 8, yt - 4); c.line_to(x0 + 2, yt - 4); c.stroke()
    c.move_to(x1 - 2, yt - 4); c.line_to(x1 + 8, yt - 4); c.stroke()
    # shine
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(5)
    c.move_to(x0 + 16, yt + 14); c.line_to(x0 + 16, yb - 16); c.stroke()


def draw_tap(c, pouring, t):
    G = GLASSES[1]
    sx = G["x"]
    top = 545
    c.set_source_rgb(0.30, 0.34, 0.40)
    c.set_line_width(34); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(W + 20, top); c.line_to(sx + 40, top); c.stroke()
    c.set_line_width(26)
    c.move_to(sx + 40, top); c.curve_to(sx, top, sx, top + 10, sx, top + 46); c.stroke()
    if pouring > 0:
        lvl_y = G["yb"] - pouring * G["h"]
        w = 14 + 2 * math.sin(t * 40)
        c.rectangle(sx - w / 2, top + 48, w, lvl_y - top - 48)
        c.set_source_rgba(0.30, 0.62, 0.98, 0.9); c.fill()


def main():
    full_t, _ = simulate()
    answer = min(full_t, key=full_t.get)
    rng = np.random.default_rng(1212)
    bg = bgimg(rng)
    d = ImageDraw.Draw(bg)
    d.text((W / 2, 250), "WHICH GLASS", font=font("poppins_b", 100), fill=NAVY, anchor="mm")
    d.text((W / 2, 360), "FILLS FIRST?", font=font("poppins_b", 112), fill=ORANGE, anchor="mm")
    d.text((W / 2, 455), "red valve = blocked pipe", font=font("poppins_m", 42), fill=(80, 90, 110), anchor="mm")
    s, c = surf()
    draw_pipes(c)
    pipes = s2pil(s)
    bg.alpha_composite(pipes)
    # labels
    for g, G in GLASSES.items():
        x = G["x"]
        y = G["yb"] + 58
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=NAVY)
        d.text((x, y + 2), str(g), font=font("poppins_b", 44), fill=(255, 255, 255), anchor="mm")

    T_CD0 = T_POUR1 + 0.3
    T_CD1 = T_CD0 + T_CD
    TOTAL = T_CD1 + 2.6
    enc = Encoder(OUT)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        lvl = POUR_LVL * ease((t - T_POUR0) / (T_POUR1 - T_POUR0)) if t > T_POUR0 else 0
        pouring = lvl if T_POUR0 < t < T_POUR1 else 0
        s, c = surf()
        for g in GLASSES:
            draw_glass(c, g, lvl if g == 1 else 0)
        draw_tap(c, pouring, t)
        img = bg.copy()
        img.alpha_composite(s2pil(s))
        dd = ImageDraw.Draw(img)
        if T_CD0 <= t < T_CD1:
            rem = T_CD1 - t
            x0, x1, y = 140, 940, 1600
            dd.rounded_rectangle((x0, y - 16, x1, y + 16), 16, fill=(225, 230, 236))
            col = (40, 170, 120) if rem > 5 else (235, 70, 70)
            dd.rounded_rectangle((x0, y - 16, x0 + max(32, (x1 - x0) * rem / T_CD), y + 16), 16, fill=col)
            dd.text((W / 2, 1670), f"{int(math.ceil(rem))}s  ·  pause if you need more time", font=font("poppins_m", 38),
                    fill=(80, 90, 110), anchor="mm")
        elif t >= T_CD1:
            k = t - T_CD1
            sc = ease_out_back(k / 0.3)
            if sc > 0.02:
                dd.rounded_rectangle((W / 2 - 430 * sc, 1600 - 62 * sc, W / 2 + 430 * sc, 1600 + 62 * sc), int(31 * sc), fill=NAVY)
                dd.text((W / 2, 1600), "comment the glass number", font=font("poppins_b", max(6, int(52 * sc))),
                        fill=(255, 255, 255), anchor="mm")
        enc.write(img)

    mix = Mix(TOTAL, seed=12)
    r = mix.rng
    dur = T_POUR1 - T_POUR0
    tq = tt(dur)
    n = bp(r.standard_normal(len(tq)), 400, 5000)
    mod = 0.7 + 0.3 * np.abs(lp(r.standard_normal(len(tq)), 12) * 6).clip(0, 1)
    pitch_rise = np.linspace(0, 1, len(tq))
    n2 = bp(r.standard_normal(len(tq)), 900, 2600) * (0.4 + 0.6 * pitch_rise)
    water = (n * 0.7 + n2 * 0.5) * mod * np.minimum(1, tq / 0.08) * np.minimum(1, (dur - tq) / 0.15)
    mix.add(water / np.abs(water).max() * 0.45, T_POUR0)
    for k in range(18):
        ts = T_POUR0 + r.uniform(0.1, dur - 0.1)
        tb = tt(0.06)
        f0 = r.uniform(350, 900)
        b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * tb / 0.06)) / SR) * adsr(len(tb), 0.002, 0.015)
        mix.add(b * 0.25, ts, pan=r.uniform(-0.3, 0.3))
    # soft lofi bed during countdown
    beat = 60 / 85
    chords = [(48, 52, 55, 59), (45, 48, 52, 55), (41, 45, 48, 52), (43, 47, 50, 53)]
    t = T_CD0
    i = 0
    while t < T_CD1:
        ch = chords[(i // 4) % 4]
        if i % 4 == 0:
            mix.add(pad_note([midi(x) for x in ch], beat * 4, 0.10, 1200), t)
        mix.add(sfx_kick(0.35) if i % 2 == 0 else sfx_snare(r, 0.12), t)
        mix.add(sfx_hat(r, 0.06), t + beat / 2)
        t += beat
        i += 1
    for s_ in range(int(T_CD)):
        if T_CD - s_ <= 5:
            mix.add(sfx_beep(988, 0.1, 0.25), T_CD0 + s_)
    mix.add(sfx_ding(1318.5, 0.5), T_CD1)
    mix.add(sfx_pop(r, 520, 0.3), T_CD1)
    mix.save(WAV)
    enc.finish(WAV)
    return answer, TOTAL


if __name__ == "__main__":
    print(main())
