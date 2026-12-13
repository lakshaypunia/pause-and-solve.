"""Shared hook-first layout: top band, sub line/hints, countdown, end card. Frame 0 shows everything."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *

INK = (22, 22, 28)
RED = (235, 50, 60)
PAPER = (250, 248, 242)
_emo = {}


def emoji_img(ch, size):
    key = (ch, size)
    if key not in _emo:
        im = Image.new("RGBA", (160, 140), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4, 4), ch, font=font("emoji", 109), embedded_color=True)
        im = im.crop(im.getbbox())
        _emo[key] = im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
    return _emo[key]


def header(img, band, pill, left, chip, band_h=470, txt=INK, chip_bg=INK, chip_fg=(255, 214, 0), pill_bg=INK,
           pill_fg=(255, 214, 0), size=76):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, band_h), fill=band)
    pw = text_w(d, pill, font("poppins_b", 32)) + 70
    d.rounded_rectangle((W / 2 - pw / 2, 140, W / 2 + pw / 2, 200), 30, fill=pill_bg)
    d.text((W / 2, 171), pill, font=font("poppins_b", 32), fill=pill_fg, anchor="mm")
    f1 = font("archivo", size)
    lw = text_w(d, left + " ", f1)
    cw = text_w(d, chip, f1) + 40
    x0 = W / 2 - (lw + cw) / 2
    d.text((x0, 290), left, font=f1, fill=txt, anchor="lm")
    d.rounded_rectangle((x0 + lw, 290 - 52, x0 + lw + cw, 290 + 50), 16, fill=chip_bg)
    d.text((x0 + lw + cw / 2, 294), chip, font=f1, fill=chip_fg, anchor="mm")


def sub_line(img, text, col=INK, bg=None, sc=1.0, y=402):
    d = ImageDraw.Draw(img)
    f = font("poppins_b", max(8, int(46 * sc)))
    if bg:
        w_ = text_w(d, text, f) + 60
        d.rounded_rectangle((W / 2 - w_ / 2, y - 2 - 36 * sc, W / 2 + w_ / 2, y - 2 + 36 * sc), int(36 * sc), fill=bg)
    d.text((W / 2, y), text, font=f, fill=col, anchor="mm")


def hints(img, t, intro, h1, h2, t1, t2, t_up, intro_col=INK):
    if t < t1:
        sub_line(img, intro, col=intro_col)
    elif t < t2:
        sub_line(img, h1, col=(255, 255, 255), bg=INK, sc=ease_out_back((t - t1) / 0.3))
    elif t < t_up:
        sub_line(img, h2, col=(255, 255, 255), bg=RED, sc=ease_out_back((t - t2) / 0.3))


def countdown(img, t, t_up, total_cd, y=1510):
    rem = t_up - t
    d = ImageDraw.Draw(img)
    x0, x1 = 150, 930
    d.rounded_rectangle((x0, y - 22, x1, y + 22), 22, fill=(232, 228, 216))
    col = (40, 180, 100) if rem > total_cd * 0.6 else ((255, 170, 0) if rem > 3 else RED)
    d.rounded_rectangle((x0, y - 22, x0 + max(44, (x1 - x0) * rem / total_cd), y + 22), 22, fill=col)
    clock = emoji_img("⏰", 78)
    wob = int(6 * math.sin(t * 40)) if rem <= 3 else 0
    img.alpha_composite(clock, (x0 - 100, y - clock.height // 2 + wob))
    d.text((x1 + 52, y), f"{int(math.ceil(rem))}", font=font("archivo", 54), fill=col, anchor="mm")


def end_card(img, k, line1, line2, brag, accent=(255, 214, 0)):
    ov = Image.new("RGBA", (W, H), (20, 20, 26, int(200 * min(1, k / 0.15))))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    sc = ease_out_back(k / 0.3)
    if sc > 0.02:
        d.text((W / 2, 760), "TIME'S UP!", font=font("archivo", max(8, int(120 * sc))), fill=accent, anchor="mm")
    s2 = ease_out_back((k - 0.25) / 0.3)
    if s2 > 0.02:
        d.text((W / 2, 900), line1, font=font("poppins_b", max(8, int(58 * s2))), fill=(255, 255, 255), anchor="mm")
        if line2:
            d.text((W / 2, 975), line2, font=font("poppins_b", max(8, int(44 * s2))), fill=(200, 200, 210), anchor="mm")
    s3 = ease_out_back((k - 0.55) / 0.3)
    if s3 > 0.9:
        brain = emoji_img("🧠", 74)
        point = emoji_img("👇", 66)
        d.text((W / 2 + 30, 1120), brag, font=font("poppins_b", 48), fill=accent, anchor="mm")
        tw_ = text_w(d, brag, font("poppins_b", 48))
        img.alpha_composite(brain, (int(W / 2 + 30 - tw_ / 2 - 90), 1120 - brain.height // 2))
        img.alpha_composite(point, (W // 2 - point.width // 2, 1200 + int(8 * math.sin(k * 8))))


def tense_audio(mix, t_up, t1, t2, root=45):
    r = mix.rng
    mix.add(sfx_boom(r, 0.9)[: int(0.9 * SR)], 0.0)
    mix.add(sfx_whoosh(r, 0.35, 2000, 9000, 0.4), 0.0)
    beat, t, i = 0.5, 0.0, 0
    seq = [0, 0, 3, 0, -2, -2, 2, -2]
    while t < t_up - 0.01:
        n = root + seq[i % 8]
        tb = tt(beat / 2 * 0.9)
        b = np.sin(2 * np.pi * midi(n) * tb) + 0.12 * np.sign(np.sin(2 * np.pi * midi(n) * tb))
        b *= np.exp(-tb / 0.12)
        mix.add(lp(b, 900) * 0.3, t)
        mix.add(lp(b, 900) * 0.18, t + beat / 2)
        if i % 2 == 0:
            mix.add(sfx_kick(0.35), t)
        mix.add(sfx_hat(r, 0.06), t + beat / 2)
        t += beat
        i += 1
    for s in range(int(t_up)):
        mix.add(sfx_tick(r) if s % 2 == 0 else sfx_tock(r), float(s), 0.9)
        if t_up - s <= 3:
            mix.add(sfx_beep(988, 0.12, 0.35), float(s))
            mix.add(sfx_kick(0.6), float(s) + 0.5)
    for th in (t1, t2):
        mix.add(sfx_whoosh(r, 0.3, 500, 6000, 0.35), th - 0.1)
        mix.add(sfx_ding(1318.5, 0.35, 0.8), th)
    t3 = tt(0.7)
    buzz = np.sign(np.sin(2 * np.pi * 130 * t3)) * np.minimum(1, (0.7 - t3) / 0.08)
    mix.add(lp(buzz, 1800) * 0.4, t_up)
