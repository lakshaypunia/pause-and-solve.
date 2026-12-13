"""Pause challenge 3: pause the exact frame the juice reaches the rim."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import meter, HQEncoder, lofi_bed, soft_shadow, vignette, fr, LIGHT_THEME

OUT = ROOT + "/p3/out4/Pause 3 - perfect pour.mp4"
WAV = ROOT + "/p3/out4/pause3.wav"
CX, COUNTER_Y = 540, 1200
SPOUT = (566, 570)
JUICE = (255, 150, 30)
NAVY = (24, 52, 70)

# glass types: half-width as a function of u in [0,1] (bottom..rim), bowl height, stem height
GLASSES = {
    "tumbler": dict(w=lambda u: 78 + 18 * u, h=230, stem=0),
    "highball": dict(w=lambda u: 56 + 6 * u, h=330, stem=0),
    "wine": dict(w=lambda u: 18 + 82 * math.sin(math.pi * (0.08 + 0.62 * u)) ** 0.8, h=210, stem=130),
    "martini": dict(w=lambda u: 8 + 150 * u, h=150, stem=150),
    "mug": dict(w=lambda u: 86, h=250, stem=0),
    "shot": dict(w=lambda u: 40 + 9 * u, h=115, stem=0),
}
ORDER = ["tumbler", "martini", "highball", "shot", "wine", "mug"]


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def vol_table(g, n=400):
    us = np.linspace(0, 1, n)
    w = np.array([g["w"](u) for u in us])
    v = np.concatenate([[0], np.cumsum((w[1:] ** 2 + w[:-1] ** 2) / 2 * np.diff(us))])
    return us, v / v[-1]


def plan(rng):
    rounds = []
    t = 0.0
    for k, name in enumerate(ORDER):
        slide_in = t
        pour0 = t + 0.35
        T = rng.uniform(1.1, 2.0) if name != "shot" else rng.uniform(0.7, 0.9)
        full = fr(pour0 + T)
        us, v = vol_table(GLASSES[name])
        rounds.append(dict(name=name, slide_in=slide_in, pour0=pour0, full=full, stop=full + 0.3,
                           slide_out=full + 0.55, end=full + 0.8, us=us, v=v,
                           bub=[(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(3, 7)) for _ in range(18)]))
        t = full + 0.8
    return rounds, t


def level(rd, t):
    if t <= rd["pour0"]:
        return 0.0
    p = min(1.0, (t - rd["pour0"]) / (rd["full"] - rd["pour0"]))
    return float(np.interp(p, rd["v"], rd["us"]))


def glass_poly(g, x, base):
    """interior outline, bottom of bowl at base - stem."""
    y0 = base - g["stem"] - (12 if g["stem"] == 0 else 0)
    us = np.linspace(0, 1, 40)
    left = [(x - g["w"](u), y0 - u * g["h"]) for u in us]
    right = [(x + g["w"](u), y0 - u * g["h"]) for u in us[::-1]]
    return left, right, y0


def draw_glass(c, rd, x, lvl, t, overflow):
    g = GLASSES[rd["name"]]
    base = COUNTER_Y
    left, right, y0 = glass_poly(g, x, base)
    soft_shadow(c, x, base + 4, g["w"](0) * 1.6 + 30, 12, 0.35)
    # stem + foot
    if g["stem"]:
        c.rectangle(x - 7, y0, 14, g["stem"]); rgb(c, (255, 255, 255), 0.55); c.fill()
        c.save(); c.translate(x, base - 4); c.scale(70, 10); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        rgb(c, (255, 255, 255), 0.55); c.fill()
    # glass body tint
    c.move_to(*left[0])
    for p in left[1:] + right:
        c.line_to(*p)
    c.close_path()
    rgb(c, (255, 255, 255), 0.18); c.fill()
    # liquid
    if lvl > 0:
        ly = y0 - lvl * g["h"]
        c.save()
        c.move_to(*left[0])
        for p in left[1:] + right:
            c.line_to(*p)
        c.close_path(); c.clip()
        grd = cairo.LinearGradient(0, ly, 0, y0)
        grd.add_color_stop_rgb(0, 1.0, 0.72, 0.25)
        grd.add_color_stop_rgb(1, 0.96, 0.48, 0.05)
        c.rectangle(x - 200, ly, 400, y0 - ly + 2); c.set_source(grd); c.fill()
        for (bx, by, br) in rd["bub"]:
            yy = y0 - ((by + t * 0.6) % 1) * (y0 - ly)
            ww = g["w"](max(0, min(1, (y0 - yy) / g["h"])))
            c.new_sub_path(); c.arc(x + bx * ww * 0.75, yy, br, 0, 2 * math.pi); rgb(c, (255, 230, 170), 0.55); c.fill()
        c.restore()
        wl = g["w"](lvl)
        c.save(); c.translate(x, ly); c.scale(wl, 7); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        rgb(c, (255, 205, 120)); c.fill()
    # overflow running down the outside
    if overflow > 0:
        wr = g["w"](1)
        for s in (-1, 1):
            rx = x + s * (wr + 4)
            run = min(1, overflow * 2.5)
            yb = (y0 - g["h"]) + run * (base - (y0 - g["h"]))
            c.set_line_width(12); rgb(c, JUICE, 0.95)
            c.move_to(x + s * (wr - 6), y0 - g["h"] - 2); c.line_to(rx, y0 - g["h"] + 10)
            pts = [(x + s * (g["w"](1 - v) + 5), y0 - (1 - v) * g["h"]) for v in np.linspace(0, 1, 20)]
            for (px, py) in pts:
                if py <= yb:
                    c.line_to(px, py)
            c.stroke()
        pr = min(1, overflow * 1.5)
        c.save(); c.translate(x, base + 2); c.scale(80 + 120 * pr, 8 + 6 * pr); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        rgb(c, JUICE, 0.9); c.fill()
    # outline + shine
    c.set_line_width(5); rgb(c, NAVY, 0.55)
    c.move_to(*left[-1]); [c.line_to(*p) for p in left[::-1][1:]]
    c.line_to(*right[-1]); [c.line_to(*p) for p in right[::-1][1:]]
    c.stroke()
    c.set_line_width(3); rgb(c, (255, 255, 255), 0.9)
    c.move_to(*left[-1]); [c.line_to(*p) for p in left[::-1][1:]]
    c.line_to(*right[-1]); [c.line_to(*p) for p in right[::-1][1:]]
    c.stroke()
    c.set_line_width(7); rgb(c, (255, 255, 255), 0.5)
    sl = [p for p in left[6:30]]
    c.move_to(sl[0][0] + 16, sl[0][1])
    for p in sl[1:]:
        c.line_to(p[0] + 16, p[1])
    c.stroke()
    # rim
    wr = g["w"](1)
    c.save(); c.translate(x, y0 - g["h"]); c.scale(wr, 8); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_line_width(3); rgb(c, (255, 255, 255), 0.95); c.stroke()
    if rd["name"] == "mug":
        c.set_line_width(16); rgb(c, (255, 255, 255), 0.5)
        c.new_sub_path(); c.arc(x + 100, y0 - g["h"] * 0.55, 46, -1.4, 1.4); c.stroke()


def draw_jug(c, pouring, tilt):
    c.save(); c.translate(720, 615); c.rotate(-0.55 * tilt)
    c.move_to(-60, -150); c.line_to(80, -150); c.line_to(95, 120); c.line_to(-90, 120); c.line_to(-110, -120); c.close_path()
    g = cairo.LinearGradient(-110, 0, 95, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.75); g.add_color_stop_rgba(0.5, 0.9, 0.97, 1, 0.5); g.add_color_stop_rgba(1, 1, 1, 1, 0.75)
    c.set_source(g); c.fill_preserve(); rgb(c, NAVY, 0.6); c.set_line_width(5); c.stroke()
    c.rectangle(-86, -40, 176, 156); rgb(c, JUICE, 0.92); c.fill()
    c.set_line_width(18); rgb(c, (255, 255, 255), 0.7)
    c.new_sub_path(); c.arc(110, -20, 55, -1.3, 1.3); c.stroke()
    c.restore()


def background(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = (yy / H)[..., None]
    img = np.array([170, 228, 220], np.float32) * (1 - p) + np.array([120, 196, 196], np.float32) * p
    bg = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    s, c = surf()
    c.set_line_width(3); rgb(c, (255, 255, 255), 0.35)
    for x in range(0, W, 120):
        c.move_to(x, 0); c.line_to(x, COUNTER_Y); c.stroke()
    for y in range(0, COUNTER_Y, 120):
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    # window light
    lg = cairo.RadialGradient(200, 650, 20, 200, 650, 700)
    lg.add_color_stop_rgba(0, 1, 1, 0.9, 0.35); lg.add_color_stop_rgba(1, 1, 1, 0.9, 0)
    c.rectangle(0, 0, W, H); c.set_source(lg); c.fill()
    # counter
    c.rectangle(0, COUNTER_Y, W, 40); rgb(c, (205, 160, 110)); c.fill()
    c.rectangle(0, COUNTER_Y + 40, W, H); rgb(c, (150, 105, 70)); c.fill()
    c.set_line_width(4); rgb(c, (110, 70, 45), 0.6)
    for x in range(0, W, 270):
        c.move_to(x, COUNTER_Y + 40); c.line_to(x, H); c.stroke()
    bg.alpha_composite(s2pil(s))
    d = ImageDraw.Draw(bg)
    d.text((W / 2, 250), "Stop the pour at EXACTLY full!", font=font("poppins_b", 60), fill=NAVY, anchor="mm")
    d.text((W / 2, 330), "pause when the juice hits the rim", font=font("poppins_b", 42), fill=(225, 95, 20), anchor="mm")
    d.text((W / 2, 1590), "0 ms challenge  ·  comment your best score", font=font("poppins_m", 32), fill=(255, 245, 230), anchor="mm")
    return bg


def main():
    os.makedirs(ROOT + "/p3/out4", exist_ok=True)
    rng = np.random.default_rng(3333)
    rounds, TOTAL = plan(rng)
    bg = background(rng)
    enc = HQEncoder(OUT)
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        k = max(i for i, rd in enumerate(rounds) if rd["slide_in"] <= t + 1e-9)
        rd = rounds[k]
        ms = (t - rd["full"]) * 1000
        if abs(ms) < 0.5:
            ms = 0.0
        s, c = surf()
        if t < rd["pour0"]:
            x = CX - 700 * (1 - ease((t - rd["slide_in"]) / 0.3))
        elif t > rd["slide_out"]:
            x = CX + 750 * ease((t - rd["slide_out"]) / 0.25)
        else:
            x = CX
        lvl = level(rd, t)
        overflow = max(0.0, t - rd["full"])
        pouring = rd["pour0"] - 0.12 <= t < rd["stop"]
        tilt = 1.0 if pouring else (ease((t - rd["slide_in"]) / 0.25) if t < rd["pour0"] else max(0, 1 - (t - rd["stop"]) / 0.2))
        g = GLASSES[rd["name"]]
        y_rim = COUNTER_Y - g["stem"] - (12 if g["stem"] == 0 else 0) - g["h"]
        if pouring and t >= rd["pour0"] - 0.05:
            _, _, y0 = glass_poly(g, x, COUNTER_Y)
            surface = y0 - lvl * g["h"]
            wob = 2.5 * math.sin(t * 50)
            c.set_line_width(14 + wob); rgb(c, JUICE, 0.95)
            c.move_to(*SPOUT); c.curve_to(SPOUT[0] - 25, SPOUT[1] + 40, x + 5, SPOUT[1] + 120, x + 3, surface); c.stroke()
        draw_glass(c, rd, x, lvl, t, overflow if t > rd["full"] + 1e-6 else 0)
        draw_jug(c, pouring, tilt)
        img = bg.copy()
        img.alpha_composite(s2pil(s))
        img.alpha_composite(meter(k, len(rounds), ms, theme=LIGHT_THEME, label="GLASS"))
        enc.write(img)

    # ---- audio: pouring with rising pitch (a fair hint), overflow splash ----
    mix = Mix(TOTAL, seed=33)
    r = mix.rng
    lofi_bed(mix, TOTAL, bpm=96, root=48, gain=0.85)
    for rd in rounds:
        mix.add(sfx_ding(midi(91), 0.12, 0.4), rd["slide_in"] + 0.28)
        a, b = rd["pour0"], rd["stop"]
        n = int((b - a) * SR)
        noise = r.standard_normal(n)
        out = np.zeros(n)
        hop = int(0.02 * SR)
        win = np.hanning(2 * hop)
        for st in range(0, n - 2 * hop, hop):
            tc = a + (st + hop) / SR
            fill = min(1.0, (tc - a) / (rd["full"] - a))
            fc = 380 + 1500 * fill ** 1.3
            seg = bp(noise[st:st + 2 * hop + 2000], fc * 0.8, fc * 1.25)[-2 * hop:]
            out[st:st + 2 * hop] += seg * win
        gl = 0.75 + 0.25 * np.abs(lp(r.standard_normal(n), 20) * 5).clip(0, 1)
        e = np.minimum(1, np.arange(n) / (0.05 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.08 * SR))
        mix.add(out / (np.abs(out).max() + 1e-9) * gl * e * 0.4, a)
        t5 = tt(0.5)
        spl = bp(r.standard_normal(len(t5)), 300, 2500) * np.exp(-t5 / 0.15)
        mix.add(spl * 0.35, rd["full"] + 0.03)
        for j in range(5):
            mix.add(sfx_pop(r, r.uniform(600, 1100), 0.12), rd["full"] + 0.1 + j * 0.08)
    mix.save(WAV)
    enc.finish(WAV)
    return [(rd["name"], round(rd["full"], 3)) for rd in rounds], TOTAL


if __name__ == "__main__":
    print(main())
