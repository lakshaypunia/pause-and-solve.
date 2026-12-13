"""Pause challenge: defuse at exactly 0.00. The timer goes dark before zero, longer every round."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import meter, HQEncoder, soft_shadow, vignette, fr

OUT = ROOT + "/p3/out7/Pause 5 - defuse the bomb (one chance).mp4"
WAV = ROOT + "/p3/out7/pause5.wav"
CX, CY = 540, 930
# (seconds on the clock, blackout seconds before zero)
ROUNDS = [(3.4, 1.4)]
SEG7 = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
        "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g"}


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def plan():
    out = []
    t = 0.0
    for k, (clock, dark) in enumerate(ROUNDS):
        start = t
        boom = fr(start + 0.2 + clock)
        out.append(dict(start=start, boom=boom, clock=boom - start, dark=dark, end=boom + 0.9, seed=700 + k))
        t = boom + 0.9
    return out, t


def seg_digit(c, ch, x, y, w, h, col, dim):
    th = w * 0.18
    S = {"a": (x + th, y, w - 2 * th, th), "d": (x + th, y + h - th, w - 2 * th, th), "g": (x + th, y + h / 2 - th / 2, w - 2 * th, th),
         "f": (x, y + th, th, h / 2 - th), "b": (x + w - th, y + th, th, h / 2 - th),
         "e": (x, y + h / 2, th, h / 2 - th), "c": (x + w - th, y + h / 2, th, h / 2 - th)}
    on = SEG7.get(ch, "")
    for k, (sx, sy, sw, shh) in S.items():
        c.rectangle(sx + 1, sy + 1, sw - 2, shh - 2)
        rgb(c, col if k in on else dim, 1.0 if k in on else 0.18)
        c.fill()


def draw_bomb(c, t, display, dark, rng_flicker, led_on):
    # dynamite sticks
    for i in range(4):
        x = CX - 300 + i * 150
        g = cairo.LinearGradient(x, 0, x + 140, 0)
        g.add_color_stop_rgb(0, 0.55, 0.12, 0.10); g.add_color_stop_rgb(0.45, 0.85, 0.25, 0.20); g.add_color_stop_rgb(1, 0.45, 0.08, 0.07)
        c.rectangle(x, CY - 210, 140, 420); c.set_source(g); c.fill()
        c.new_sub_path(); c.save(); c.translate(x + 70, CY - 210); c.scale(70, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        rgb(c, (110, 30, 25)); c.fill()
    # tape bands
    for yy in (CY - 150, CY + 130):
        c.rectangle(CX - 316, yy, 632, 40); rgb(c, (60, 62, 70)); c.fill()
        c.rectangle(CX - 316, yy + 4, 632, 6); rgb(c, (110, 112, 120)); c.fill()
    # wires
    for k, (col, off) in enumerate((((230, 50, 50), -60), ((60, 130, 255), 0), ((250, 210, 40), 60))):
        c.set_line_width(12); rgb(c, col)
        c.move_to(CX - 200 + off, CY - 90); c.curve_to(CX - 260 + off, CY - 330, CX + 240 + off, CY - 320, CX + 180 + off, CY - 90)
        c.stroke()
    # timer box
    c.rectangle(CX - 270, CY - 110, 540, 220); rgb(c, (24, 26, 30)); c.fill()
    c.set_line_width(6); rgb(c, (70, 74, 84)); c.rectangle(CX - 270, CY - 110, 540, 220); c.stroke()
    c.rectangle(CX - 240, CY - 85, 480, 170); rgb(c, (12, 4, 4)); c.fill()
    red, dim = (255, 40, 40), (90, 20, 20)
    if dark:
        # signal lost: static + dashes
        for _ in range(140):
            x = CX - 240 + rng_flicker.uniform(0, 480); y = CY - 85 + rng_flicker.uniform(0, 170)
            rgb(c, (255, 80, 80), rng_flicker.uniform(0.05, 0.35)); c.rectangle(x, y, rng_flicker.uniform(4, 30), 2); c.fill()
        txt = "--.--"
    else:
        txt = display
    dw, dh, gap = 78, 130, 18
    xs = CX - (4 * dw + 3 * gap + 24) / 2
    x = xs
    for ch in txt:
        if ch == ".":
            c.new_sub_path(); c.arc(x + 6, CY + dh / 2 - 8, 8, 0, 2 * math.pi)
            rgb(c, red if not dark else dim, 1.0 if not dark else 0.4); c.fill()
            x += 24
            continue
        seg_digit(c, ch, x, CY - dh / 2, dw, dh, red if not dark else (160, 40, 40), dim)
        x += dw + gap
    # LED
    c.new_sub_path(); c.arc(CX + 230, CY - 150, 14, 0, 2 * math.pi)
    rgb(c, (255, 40, 40) if led_on else (80, 20, 20)); c.fill()
    if led_on:
        g = cairo.RadialGradient(CX + 230, CY - 150, 4, CX + 230, CY - 150, 60)
        g.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.6); g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0)
        c.new_sub_path(); c.arc(CX + 230, CY - 150, 60, 0, 2 * math.pi); c.set_source(g); c.fill()


def background(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - CX) / W, (yy - CY) / H)
    base = np.array([40, 42, 50], np.float32)
    img = base * np.clip(1.3 - r * 1.9, 0.25, 1.3)[..., None]
    from scipy.ndimage import gaussian_filter
    img += gaussian_filter(rng.standard_normal((H, W)), 0.7)[..., None] * 3
    # metal table edge
    img[1250:] = img[1250:] * 0.7
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def main():
    os.makedirs(ROOT + "/p3/out7", exist_ok=True)
    rng = np.random.default_rng(5555)
    rounds, TOTAL = plan()
    bg = background(rng)
    d = ImageDraw.Draw(bg)
    f = font("archivo", 70)
    d.text((W / 2, 225), "Pause at EXACTLY 0.00", font=f, fill=(255, 255, 255), anchor="mm")
    a, b = "to ", "DEFUSE IT!"
    wa, wb = text_w(d, a, f), text_w(d, b, f)
    x0 = W / 2 - (wa + wb) / 2
    d.text((x0, 315), a, font=f, fill=(255, 255, 255), anchor="lm")
    d.text((x0 + wa, 315), b, font=f, fill=(255, 70, 60), anchor="lm")
    d.text((W / 2, 405), "ONE chance. The screen goes dark…", font=font("poppins_b", 40), fill=(255, 190, 120), anchor="mm")
    d.text((W / 2, 1600), "0 ms challenge  ·  comment your best score", font=font("poppins_m", 32), fill=(170, 170, 185), anchor="mm")
    vig = vignette(0.55)

    debris = {}
    enc = HQEncoder(OUT)
    for fi in range(int(round(TOTAL * FPS))):
        t = fi / FPS
        k = max(i for i, rd in enumerate(rounds) if rd["start"] <= t + 1e-9)
        rd = rounds[k]
        ms = (t - rd["boom"]) * 1000
        if abs(ms) < 0.5:
            ms = 0.0
        k2 = t - rd["boom"]
        rem = rd["boom"] - t
        s, c = surf()
        if k2 <= 1e-6:
            slide = ease_out_back((t - rd["start"]) / 0.25) if k > 0 else 1.0
            c.save(); c.translate(0, (1 - slide) * 900)
            dark = rd["dark"] > 0 and rem < rd["dark"] - 1e-6 and rem > 1e-6
            display = f"{max(0, rem):05.2f}"
            interval = max(0.08, min(0.5, rem * 0.25))
            led = ((rd["boom"] - t) % interval) < interval * 0.4
            draw_bomb(c, t, display, dark, np.random.default_rng(fi), led)
            c.restore()
        else:
            r = debris.setdefault(k, np.random.default_rng(rd["seed"]))
            if (k, "p") not in debris:
                debris[(k, "p")] = [(r.uniform(0, 2 * math.pi), r.uniform(500, 1500), r.uniform(8, 26), r.uniform(-10, 10)) for _ in range(40)]
            if k2 < 0.08:
                c.rectangle(0, 0, W, H); rgb(c, (255, 250, 230), 1 - k2 / 0.08); c.fill()
            for (rad, col, a) in ((1.0, (255, 120, 20), 0.9), (0.7, (255, 200, 60), 0.95), (0.4, (255, 250, 220), 1.0)):
                R = (120 + 900 * k2) * rad * min(1, 0.3 + k2 * 6)
                c.new_sub_path(); c.arc(CX, CY, R, 0, 2 * math.pi); rgb(c, col, a * max(0, 1 - k2 / 0.6)); c.fill()
            for (ang, sp, sz, spin) in debris[(k, "p")]:
                x = CX + math.cos(ang) * sp * k2
                y = CY + math.sin(ang) * sp * k2 + 900 * k2 * k2
                c.save(); c.translate(x, y); c.rotate(spin * k2)
                c.rectangle(-sz / 2, -sz / 3, sz, sz * 0.66); rgb(c, (60, 50, 50), max(0, 1 - k2 / 0.8)); c.fill(); c.restore()
            for j in range(10):
                ang = j / 10 * 2 * math.pi
                c.new_sub_path(); c.arc(CX + math.cos(ang) * 260 * k2 ** 0.5, CY + math.sin(ang) * 200 * k2 ** 0.5 - 120 * k2,
                                        60 + 160 * k2, 0, 2 * math.pi)
                rgb(c, (90, 90, 95), max(0, 0.45 - k2 * 0.55)); c.fill()
        scene = bg.copy()
        scene.alpha_composite(s2pil(s))
        if 1e-6 < k2 < 0.5:
            sc = ease_out_back(k2 / 0.15)
            al = int(255 * min(1, (0.5 - k2) / 0.15))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((CX, CY), "BOOM!", font=font("archivo", max(8, int(170 * sc))), fill=(255, 255, 255, al),
                                     anchor="mm", stroke_width=12, stroke_fill=(200, 40, 20, al))
            scene.alpha_composite(lay)
        if 1e-6 < k2 < 0.3:
            amp = 22 * (1 - k2 / 0.3)
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            img.alpha_composite(scene, (int(amp * math.sin(k2 * 160)), int(amp * math.cos(k2 * 130))))
        else:
            img = scene
        img.alpha_composite(vig)
        img.alpha_composite(meter(k, len(rounds), ms, label="ONE CHANCE", y0=1340))
        enc.write(img)

    mix = Mix(TOTAL, seed=55)
    r = mix.rng
    n = int(TOTAL * SR)
    hum = np.sin(2 * np.pi * 50 * np.arange(n) / SR) * 0.3 + lp(r.standard_normal(n), 200) * 0.5
    mix.add(hum / np.abs(hum).max() * 0.06, 0)
    for rd in rounds:
        # beeps speed up as zero approaches, and keep going through the blackout
        tb = rd["start"] + 0.2
        while True:
            rem = rd["boom"] - tb
            if rem <= 0.06:
                break
            mix.add(sfx_beep(1760, 0.05, 0.3), tb)
            tb += max(0.08, min(0.5, rem * 0.25))
        if rd["dark"] > 0:
            tg = tt(0.12)
            mix.add(hp(r.standard_normal(len(tg)), 1500) * np.exp(-tg / 0.04) * 0.25, rd["boom"] - rd["dark"])
        mix.add(sfx_boom(r, 1.0), rd["boom"])
        tn = tt(0.8)
        mix.add(lp(r.standard_normal(len(tn)), 1200) * np.exp(-tn / 0.25) * 0.6, rd["boom"])
        mix.add(sfx_whoosh(r, 0.25, 300, 3000, 0.3), rd["end"] - 0.05)
    mix.save(WAV)
    enc.finish(WAV)
    return [(round(rd["boom"], 3), rd["dark"]) for rd in rounds], TOTAL


if __name__ == "__main__":
    print(main())
