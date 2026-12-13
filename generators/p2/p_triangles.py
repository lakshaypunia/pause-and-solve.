from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from common import *
from tri_count import count_triangles

OUT = ROOT + "/p2/out/Puzzle 9 - count the triangles.mp4"
WAV = ROOT + "/p2/out/p9.wav"
T_D0, SEG_T, T_CD, TOTAL = 0.45, 0.32, 8.0, 13.0
A, L, R = (540, 650), (150, 1330), (930, 1330)


def on(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


SEGS = [(A, L), (A, R), (L, R)] + [(A, (x, 1330)) for x in (345, 540, 735)] + \
       [(on(A, L, 0.5), on(A, R, 0.5)), (L, on(A, R, 0.5))]


def blueprint(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([18, 62, 128], np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    shade = 1.0 - 0.55 * r ** 2
    noise = gaussian_filter(rng.standard_normal((H, W)), 1.0) * 0.03
    img = base * (shade + noise)[..., None]
    minor = ((xx % 30) < 1.2) | ((yy % 30) < 1.2)
    major = ((xx % 150) < 2.0) | ((yy % 150) < 2.0)
    img = np.where(minor[..., None], img * 0.75 + np.array([120, 170, 230]) * 0.25 * 0.6, img)
    img = np.where(major[..., None], img * 0.6 + np.array([140, 190, 245]) * 0.4 * 0.7, img)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def main():
    n_tri, _ = count_triangles(SEGS)
    rng = np.random.default_rng(909)
    bg = blueprint(rng)
    d = ImageDraw.Draw(bg)
    white = (240, 248, 255)
    cyan = (120, 220, 255)
    d.text((W / 2, 300), "HOW MANY", font=font("oswald", 120, 700), fill=white, anchor="mm")
    d.text((W / 2, 430), "TRIANGLES?", font=font("oswald", 132, 700), fill=cyan, anchor="mm")
    d.text((W / 2, 545), "most people say 20", font=font("poppins_m", 46), fill=(200, 225, 250), anchor="mm")
    # title block decoration
    fm = font("oswald", 26, 400)
    d.rectangle((640, 1400, 960, 1470), outline=(170, 210, 245), width=2)
    d.line((640, 1435, 960, 1435), fill=(170, 210, 245), width=2)
    d.line((800, 1400, 800, 1470), fill=(170, 210, 245), width=2)
    d.text((650, 1418), "SHEET 09", font=fm, fill=(190, 220, 250), anchor="lm")
    d.text((810, 1418), "SCALE 1:1", font=fm, fill=(190, 220, 250), anchor="lm")
    d.text((650, 1453), "IQ PUZZLE", font=fm, fill=(190, 220, 250), anchor="lm")
    d.text((810, 1453), "REV. A", font=fm, fill=(190, 220, 250), anchor="lm")

    def fig_layer(t):
        s, c = surf()
        c.set_source_rgb(0.95, 0.98, 1.0)
        c.set_line_width(7)
        for i, (p, q) in enumerate(SEGS):
            p0 = T_D0 + i * SEG_T
            pr = ease((t - p0) / (SEG_T * 0.9))
            if pr <= 0:
                continue
            e = on(p, q, pr)
            c.move_to(*p); c.line_to(*e); c.stroke()
            # pen tip
            if pr < 1:
                c.arc(e[0], e[1], 11, 0, 2 * math.pi); c.fill()
        lay = s2pil(s)
        return glow(lay, 10, 0.9)

    t_draw_end = T_D0 + len(SEGS) * SEG_T + 0.1
    T_CD0, T_CD1 = t_draw_end, t_draw_end + T_CD
    full = None
    enc = Encoder(OUT)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        img = bg.copy()
        if t < t_draw_end:
            img.alpha_composite(fig_layer(t))
        else:
            if full is None:
                full = fig_layer(99)
            img.alpha_composite(full)
        dd = ImageDraw.Draw(img)
        if T_CD0 <= t < T_CD1:
            rem = T_CD1 - t
            cx, cy, rr = 270, 1440, 62
            dd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(170, 210, 245), width=4)
            col = cyan if rem > 3 else (255, 120, 120)
            dd.arc((cx - rr + 10, cy - rr + 10, cx + rr - 10, cy + rr - 10), -90,
                   -90 + 360 * rem / T_CD, fill=col, width=12)
            dd.text((cx, cy), str(int(math.ceil(rem))), font=font("oswald", 64, 700), fill=white, anchor="mm")
            dd.text((cx + 100, cy), "SECONDS", font=font("oswald", 34, 500), fill=(190, 220, 250), anchor="lm")
        elif t >= T_CD1:
            k = t - T_CD1
            sc = ease_out_back(k / 0.3)
            if sc > 0.02:
                dd.rounded_rectangle((110, 1560 - 70 * sc, 970, 1560 + 70 * sc), int(24 * sc), fill=(240, 248, 255))
                dd.text((W / 2, 1560), "COMMENT YOUR NUMBER", font=font("oswald", max(6, int(70 * sc)), 700),
                        fill=(18, 62, 128), anchor="mm")
        enc.write(img)

    mix = Mix(TOTAL, seed=9)
    r = mix.rng
    # drone pad
    chord = [midi(n) for n in (38, 45, 50, 53)]
    mix.add(pad_note(chord, TOTAL - 0.3, 0.16, 900), 0.0)
    # pen strokes
    for i in range(len(SEGS)):
        tq = tt(SEG_T * 0.9)
        y = bp(r.standard_normal(len(tq)), 2500, 7500)
        y *= np.sin(np.pi * tq / tq[-1]) * (0.7 + 0.3 * np.sin(2 * np.pi * 30 * tq))
        mix.add(y / np.abs(y).max() * 0.22, T_D0 + i * SEG_T)
        mix.add(sfx_tick(r, 3000, 0.25), T_D0 + i * SEG_T + SEG_T * 0.88)
    for s in range(int(T_CD)):
        ts = T_CD0 + s
        mix.add(sfx_tick(r) if s % 2 == 0 else sfx_tock(r), ts, 0.8)
        if T_CD - s <= 3:
            mix.add(sfx_beep(880, 0.12, 0.3), ts)
    mix.add(sfx_boom(r, 0.7), T_CD1)
    mix.add(sfx_ding(1174.7, 0.4), T_CD1 + 0.05)
    mix.save(WAV)
    enc.finish(WAV)
    return n_tri


if __name__ == "__main__":
    print("answer", main())
