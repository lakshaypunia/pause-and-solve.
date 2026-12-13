"""Pause challenge 2: pause the exact frame the balloon pops."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import meter, HQEncoder, lofi_bed, soft_shadow, vignette, fr, LIGHT_THEME

OUT = ROOT + "/p3/out4/Pause 2 - balloon pop.mp4"
WAV = ROOT + "/p3/out4/pause2.wav"
N = 6
NECK_X, NECK_Y = 540, 1060
R0 = 55
COLORS = [(235, 60, 80), (60, 130, 240), (150, 80, 220), (40, 190, 120), (250, 170, 40), (240, 90, 180)]
PLUM = (58, 28, 74)


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def plan(rng):
    rounds = []
    t = 0.0
    for k in range(N):
        start = t
        dur = rng.uniform(1.15, 2.05)
        pop = fr(start + 0.25 + dur)
        rp = rng.uniform(185, 285)
        r = np.random.default_rng(int(rng.integers(1e6)))
        conf = [dict(a=r.uniform(0, 2 * math.pi), sp=r.uniform(300, 1100), col=COLORS[int(r.integers(6))] if r.random() < 0.7 else (255, 255, 255),
                     w=r.uniform(10, 20), h=r.uniform(6, 12), spin=r.uniform(-14, 14), drag=r.uniform(1.2, 2.4)) for _ in range(90)]
        shreds = [dict(a=r.uniform(0, 2 * math.pi), sp=r.uniform(250, 600), spin=r.uniform(-10, 10), L=r.uniform(30, 70)) for _ in range(9)]
        rounds.append(dict(start=start, inflate0=start + 0.25, pop=pop, rp=rp, col=COLORS[k % 6], conf=conf, shreds=shreds))
        t = pop + 0.6
    return rounds, t


def radius(rd, t):
    p = min(1.0, max(0.0, (t - rd["inflate0"]) / (rd["pop"] - rd["inflate0"])))
    return (R0 ** 3 + (rd["rp"] ** 3 - R0 ** 3) * p) ** (1 / 3), p


def draw_balloon(c, R, col, t, p):
    wob = 1 + 0.012 * math.sin(t * 9) * (0.3 + p)
    rx, ry = R * wob, R * 1.13 / wob
    cy = NECK_Y - ry - 14
    # body
    c.save(); c.translate(NECK_X, cy); c.scale(rx, ry)
    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    g = cairo.RadialGradient(NECK_X - rx * 0.35, cy - ry * 0.4, rx * 0.05, NECK_X, cy, rx * 1.15)
    lc = [min(1, v / 255 * 1.35 + 0.1) for v in col]
    dc = [v / 255 * 0.6 for v in col]
    g.add_color_stop_rgba(0, *lc, 0.97 - 0.12 * p)
    g.add_color_stop_rgba(0.55, *[v / 255 for v in col], 0.97 - 0.1 * p)
    g.add_color_stop_rgba(1, *dc, 0.98)
    c.set_source(g); c.fill()
    # highlight
    c.save(); c.translate(NECK_X - rx * 0.4, cy - ry * 0.45); c.rotate(-0.6); c.scale(rx * 0.16, ry * 0.26)
    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    rgb(c, (255, 255, 255), 0.55 + 0.25 * p); c.fill()
    # stretch lines near the end
    if p > 0.75:
        rgb(c, (255, 255, 255), (p - 0.75) * 1.2)
        c.set_line_width(3)
        for k in range(3):
            c.new_sub_path(); c.arc(NECK_X, cy, R * (0.55 + 0.12 * k), -2.6, -2.2); c.stroke()
    # knot
    c.move_to(NECK_X - 12, NECK_Y - 6); c.line_to(NECK_X + 12, NECK_Y - 6); c.line_to(NECK_X, NECK_Y - 22); c.close_path()
    rgb(c, [int(v * 0.7) for v in col]); c.fill()


def draw_tank(c, p, t):
    x, y = NECK_X, NECK_Y
    soft_shadow(c, x, 1300, 170, 22, 0.35)
    # nozzle
    c.rectangle(x - 16, y - 4, 32, 40); rgb(c, (150, 155, 170)); c.fill()
    c.rectangle(x - 34, y + 30, 68, 22); rgb(c, (120, 125, 140)); c.fill()
    # tank body
    c.new_sub_path()
    c.arc(x - 70, y + 110, 40, math.pi, 1.5 * math.pi); c.arc(x + 70, y + 110, 40, 1.5 * math.pi, 0)
    c.line_to(x + 110, y + 240); c.line_to(x - 110, y + 240); c.close_path()
    g = cairo.LinearGradient(x - 110, 0, x + 110, 0)
    g.add_color_stop_rgb(0, 0.62, 0.66, 0.78); g.add_color_stop_rgb(0.35, 0.92, 0.94, 0.98); g.add_color_stop_rgb(1, 0.55, 0.58, 0.70)
    c.set_source(g); c.fill_preserve(); rgb(c, PLUM); c.set_line_width(5); c.stroke()
    # gauge
    gx, gy, gr = x, y + 158, 52
    c.new_sub_path(); c.arc(gx, gy, gr, 0, 2 * math.pi); rgb(c, (255, 255, 255)); c.fill_preserve()
    rgb(c, PLUM); c.set_line_width(5); c.stroke()
    a0, a1 = math.radians(150), math.radians(390)
    c.set_line_width(9)
    for i in range(24):
        u0, u1 = i / 24, (i + 1) / 24
        col = (60, 200, 110) if u0 < 0.55 else ((250, 190, 50) if u0 < 0.8 else (240, 70, 70))
        rgb(c, col); c.new_sub_path(); c.arc(gx, gy, gr - 13, a0 + (a1 - a0) * u0, a0 + (a1 - a0) * u1 + 0.01); c.stroke()
    jitter = 0.012 * math.sin(t * 60) if p > 0 else 0
    an = a0 + (a1 - a0) * min(1, p + jitter)
    c.set_line_width(5); rgb(c, PLUM)
    c.move_to(gx, gy); c.line_to(gx + math.cos(an) * (gr - 16), gy + math.sin(an) * (gr - 16)); c.stroke()
    c.new_sub_path(); c.arc(gx, gy, 7, 0, 2 * math.pi); c.fill()


def background(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = (yy / H)[..., None]
    img = np.array([255, 214, 232], np.float32) * (1 - p) + np.array([255, 236, 205], np.float32) * p
    bg = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    s, c = surf()
    for _ in range(22):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 120)
        rgb(c, (255, 255, 255), rng.uniform(0.08, 0.2)); c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        c.save(); c.translate(x, y); c.rotate(rng.uniform(0, 6))
        rgb(c, COLORS[int(rng.integers(6))], 0.25); c.rectangle(-6, -3, 12, 6); c.fill(); c.restore()
    # floor shelf
    c.rectangle(0, 1300, W, H - 1300); rgb(c, (255, 255, 255), 0.35); c.fill()
    bg.alpha_composite(s2pil(s))
    d = ImageDraw.Draw(bg)
    d.text((W / 2, 250), "Pause the moment it POPS!", font=font("poppins_b", 64), fill=PLUM, anchor="mm")
    d.text((W / 2, 330), "Watch the gauge · can you hit 0 ms?", font=font("poppins_b", 42), fill=(230, 60, 140), anchor="mm")
    d.text((W / 2, 1590), "0 ms challenge  ·  comment your best score", font=font("poppins_m", 32), fill=(140, 110, 140), anchor="mm")
    return bg


def main():
    os.makedirs(ROOT + "/p3/out4", exist_ok=True)
    rng = np.random.default_rng(2222)
    rounds, TOTAL = plan(rng)
    bg = background(rng)
    enc = HQEncoder(OUT)
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        k = max(i for i, rd in enumerate(rounds) if rd["start"] <= t + 1e-9)
        rd = rounds[k]
        ms = (t - rd["pop"]) * 1000
        if abs(ms) < 0.5:
            ms = 0.0
        s, c = surf()
        k2 = t - rd["pop"]
        if k2 <= 1e-6:
            R, p = radius(rd, t)
            if t < rd["inflate0"]:
                R = R0 * ease_out_back((t - rd["start"]) / 0.22)
            if R > 1:
                draw_balloon(c, R, rd["col"], t, p)
            draw_tank(c, p if t >= rd["inflate0"] else 0, t)
        else:
            draw_tank(c, max(0, 1 - k2 * 3), t)
            ry = rd["rp"] * 1.13
            cx, cy = NECK_X, NECK_Y - ry - 14
            # flash
            if k2 < 0.12:
                rgb(c, (255, 255, 255), 0.85 * (1 - k2 / 0.12))
                c.new_sub_path(); c.arc(cx, cy, rd["rp"] * (1 + k2 * 3), 0, 2 * math.pi); c.fill()
            if k2 < 0.3:
                c.set_line_width(8); rgb(c, rd["col"], 1 - k2 / 0.3)
                c.new_sub_path(); c.arc(cx, cy, rd["rp"] * (1.05 + k2 * 4), 0, 2 * math.pi); c.stroke()
            for sh in rd["shreds"]:
                d_ = sh["sp"] * k2
                x = cx + math.cos(sh["a"]) * (rd["rp"] * 0.8 + d_)
                y = cy + math.sin(sh["a"]) * (rd["rp"] * 0.8 + d_) + 900 * k2 * k2
                c.save(); c.translate(x, y); c.rotate(sh["spin"] * k2)
                c.move_to(-sh["L"] / 2, 0); c.curve_to(-sh["L"] / 4, -18, sh["L"] / 4, 18, sh["L"] / 2, 0)
                c.set_line_width(12); rgb(c, rd["col"]); c.stroke(); c.restore()
            for cf in rd["conf"]:
                dist = cf["sp"] / cf["drag"] * (1 - math.exp(-cf["drag"] * k2 * 2.2))
                x = cx + math.cos(cf["a"]) * (dist + rd["rp"] * 0.3)
                y = cy + math.sin(cf["a"]) * (dist + rd["rp"] * 0.3) + 500 * k2 * k2
                c.save(); c.translate(x, y); c.rotate(cf["spin"] * k2)
                c.scale(1, abs(math.cos(cf["spin"] * k2 * 1.5)) + 0.15)
                rgb(c, cf["col"]); c.rectangle(-cf["w"] / 2, -cf["h"] / 2, cf["w"], cf["h"]); c.fill(); c.restore()
        img = bg.copy()
        layer = s2pil(s)
        if 0 < k2 < 0.18:
            amp = 12 * (1 - k2 / 0.18)
            img.alpha_composite(layer, (int(amp * math.sin(k2 * 150)), int(amp * math.cos(k2 * 120))))
        else:
            img.alpha_composite(layer)
        if 0 < k2 < 0.4:
            sc = ease_out_back(k2 / 0.15)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            dd.text((NECK_X, NECK_Y - rd["rp"] * 1.13 - 14), "POP!", font=font("archivo", max(8, int(150 * sc))),
                    fill=(255, 255, 255, int(255 * min(1, (0.4 - k2) / 0.15))), anchor="mm", stroke_width=10,
                    stroke_fill=PLUM + (int(255 * min(1, (0.4 - k2) / 0.15)),))
            img.alpha_composite(lay)
        img.alpha_composite(meter(k, N, ms, theme=LIGHT_THEME, label="BALLOON"))
        enc.write(img)

    mix = Mix(TOTAL, seed=22)
    r = mix.rng
    lofi_bed(mix, TOTAL, bpm=108, root=50, gain=0.9)
    for rd in rounds:
        mix.add(sfx_tick(r, 1800, 0.4), rd["inflate0"] - 0.02)
        dur = rd["pop"] - rd["inflate0"]
        tq = tt(dur)
        hiss = bp(r.standard_normal(len(tq)), 2500, 9000) * np.minimum(1, tq / 0.05) * (0.7 + 0.3 * tq / dur)
        mix.add(hiss * 0.12, rd["inflate0"])
        for _ in range(int(dur * 3)):
            ts = rd["inflate0"] + r.uniform(0.2, dur - 0.15)
            t2 = tt(0.12)
            f0 = r.uniform(300, 600)
            sq = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.8 * t2 / 0.12)) / SR) * np.sin(np.pi * t2 / 0.12)
            mix.add(sq * 0.08, ts)
        t3 = tt(0.5)
        pop = r.standard_normal(len(t3)) * np.exp(-t3 / 0.018) + 0.8 * np.sin(2 * np.pi * 90 * t3) * np.exp(-t3 / 0.06)
        mix.add(pop * 0.9, rd["pop"])
        t4 = tt(0.6)
        mix.add(hp(r.standard_normal(len(t4)), 4000) * np.exp(-t4 / 0.2) * 0.12, rd["pop"] + 0.02)
        mix.add(sfx_ding(midi(84), 0.12), rd["pop"] + 0.05)
    mix.save(WAV)
    enc.finish(WAV)
    return [round(rd["pop"], 3) for rd in rounds], TOTAL


if __name__ == "__main__":
    print(main())
