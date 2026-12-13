from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from common import *

OUT = ROOT + "/p2/out/Puzzle 7 - cup shuffle.mp4"
WAV = ROOT + "/p2/out/p7.wav"
XS = [250, 540, 830]
TABLE_Y = 1140
CUP_H, CUP_BW, CUP_TW = 250, 210, 140
T_LIFT, T_DROP, T_SWAP0, T_SWAP1 = 0.9, 1.35, 1.7, 9.2
TOTAL = 13.0


def felt(rng):
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / W, (yy - 1050) / H * 1.1)
    g = np.clip(1.0 - r * 1.25, 0.18, 1.0)
    grain = gaussian_filter(rng.standard_normal((H, W)), 0.6) * 0.05
    base = np.array([18, 110, 62], np.float32)
    img = base * (g + grain)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def emoji_img(ch, size):
    f = font("emoji", 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def draw_cup(c, x, y, s):
    """Upside-down cup; (x, y) = centre of the mouth (table contact)."""
    bw, tw, h = CUP_BW * s, CUP_TW * s, CUP_H * s
    c.save()
    # body
    c.move_to(x - bw / 2, y)
    c.line_to(x - tw / 2, y - h)
    c.line_to(x + tw / 2, y - h)
    c.line_to(x + bw / 2, y)
    c.curve_to(x + bw / 2, y + 22 * s, x - bw / 2, y + 22 * s, x - bw / 2, y)
    g = cairo.LinearGradient(x - bw / 2, 0, x + bw / 2, 0)
    g.add_color_stop_rgb(0.0, 0.50, 0.04, 0.06)
    g.add_color_stop_rgb(0.28, 0.93, 0.18, 0.18)
    g.add_color_stop_rgb(0.40, 1.00, 0.55, 0.50)
    g.add_color_stop_rgb(0.55, 0.88, 0.14, 0.15)
    g.add_color_stop_rgb(1.0, 0.42, 0.03, 0.05)
    c.set_source(g)
    c.fill()
    # ribs
    c.set_source_rgba(0, 0, 0, 0.18)
    c.set_line_width(4 * s)
    for k in (0.3, 0.55):
        yy = y - h * k
        ww = bw + (tw - bw) * k
        c.move_to(x - ww / 2, yy)
        c.curve_to(x - ww / 4, yy + 10 * s, x + ww / 4, yy + 10 * s, x + ww / 2, yy)
        c.stroke()
    # top
    c.save(); c.translate(x, y - h); c.scale(tw / 2, 12 * s)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.62, 0.07, 0.09); c.fill()
    # rim
    c.set_line_width(9 * s)
    c.move_to(x - bw / 2, y)
    c.curve_to(x - bw / 2, y + 22 * s, x + bw / 2, y + 22 * s, x + bw / 2, y)
    c.set_source_rgb(0.98, 0.92, 0.9); c.stroke()
    c.restore()


def draw_shadow(c, x, y, s, lift):
    a = 0.45 * max(0.25, 1 - lift / 300)
    c.save(); c.translate(x, y + 14); c.scale(CUP_BW * s * 0.62 * (1 + lift / 600), 22 * s)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, a); c.fill()


def draw_ball(c, x, y):
    r = 40
    c.save(); c.translate(x, y + 6); c.scale(r * 1.1, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.4); c.fill()
    g = cairo.RadialGradient(x - 14, y - r - 14, 4, x, y - r, r)
    g.add_color_stop_rgb(0, 1, 1, 0.85)
    g.add_color_stop_rgb(0.35, 1, 0.86, 0.2)
    g.add_color_stop_rgb(1, 0.85, 0.5, 0.0)
    c.arc(x, y - r, r, 0, 2 * math.pi)
    c.set_source(g); c.fill()


def build_swaps(rng):
    swaps = []
    t = T_SWAP0
    k = 0
    while True:
        p = (t - T_SWAP0) / (T_SWAP1 - T_SWAP0)
        dur = 0.62 - 0.36 * min(1, p * 1.2)
        if t + dur > T_SWAP1:
            break
        pair = [(0, 1), (1, 2), (0, 2)][rng.choice(3, p=[0.4, 0.4, 0.2])]
        if swaps and set(pair) == set(swaps[-1][2]) and rng.random() < 0.7:
            pair = (0, 2) if pair != (0, 2) else (0, 1)
        swaps.append((t, dur, pair))
        t += dur + 0.03
        k += 1
    return swaps


def main():
    rng = np.random.default_rng(714)
    swaps = build_swaps(rng)
    # cup identities: slot -> cup id, ball under cup 1 initially
    bg = felt(rng)
    d = ImageDraw.Draw(bg)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for (txt, y, sz) in [("KEEP YOUR EYE", 300, 118), ("ON THE BALL", 425, 118)]:
        sd.text((W / 2 + 6, y + 8), txt, font=font("anton", sz), fill=(0, 0, 0, 160), anchor="mm")
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((W / 2, 300), "KEEP YOUR EYE", font=font("anton", 118), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 425), "ON THE BALL", font=font("anton", 118), fill=(255, 214, 64), anchor="mm")
    eyes = emoji_img("👀", 96)
    sub = "it's harder than it looks"
    fsub = font("poppins_m", 44)
    tw = text_w(d, sub, fsub)
    d.text((W / 2 + 60, 545), sub, font=fsub, fill=(225, 245, 230), anchor="mm")
    bg.alpha_composite(eyes, (int(W / 2 - tw / 2 + 60 - 120), 545 - eyes.height // 2))

    pos = {0: 0, 1: 1, 2: 2}  # cup id -> slot
    ball_cup = 1
    enc = Encoder(OUT)
    nf = int(TOTAL * FPS)
    si = 0
    for f in range(nf):
        t = f / FPS
        while si < len(swaps) and t >= swaps[si][0] + swaps[si][1]:
            a, b = swaps[si][2]
            ca = [k for k, v in pos.items() if v == a][0]
            cb = [k for k, v in pos.items() if v == b][0]
            pos[ca], pos[cb] = b, a
            si += 1
        draw = []  # (z, x, y, s, lift)
        moving = None
        if si < len(swaps) and swaps[si][0] <= t:
            moving = swaps[si]
        for cid in range(3):
            slot = pos[cid]
            x, y, s, lift, z = XS[slot], TABLE_Y, 1.0, 0.0, 0
            if t < T_DROP and cid == 1:
                if t < T_LIFT:
                    lift = 190 * ease_out_back(min(1, t / 0.45))
                else:
                    lift = 190 * (1 - ease((t - T_LIFT) / (T_DROP - T_LIFT)) ** 2)
            if moving:
                t0, dur, (a, b) = moving
                p = ease((t - t0) / dur)
                if slot in (a, b):
                    other = b if slot == a else a
                    x = XS[slot] + (XS[other] - XS[slot]) * p
                    front = (slot == a)
                    amp = 70 if abs(a - b) == 2 else 48
                    arc = math.sin(math.pi * p)
                    y = TABLE_Y + (amp if front else -amp) * arc
                    s = 1 + (0.07 if front else -0.07) * arc
                    z = 1 if front else -1
            draw.append((z, cid, x, y - lift, s, lift))
        s_, c = surf()
        # ball (only visible when its cup is lifted)
        for (z, cid, x, y, s, lift) in draw:
            draw_shadow(c, x, y + lift, s, lift)
        if t < T_DROP:
            draw_ball(c, XS[1], TABLE_Y)
        for (z, cid, x, y, s, lift) in sorted(draw, key=lambda e: e[0]):
            draw_cup(c, x, y, s)
        img = bg.copy()
        img.alpha_composite(s2pil(s_))
        dd = ImageDraw.Draw(img)
        if t >= T_SWAP1:
            k = t - T_SWAP1
            for i, x in enumerate(XS):
                sc = ease_out_back((k - i * 0.08) / 0.3)
                if sc > 0.01:
                    r = 52 * sc
                    dd.ellipse((x - r, TABLE_Y + 110 - r, x + r, TABLE_Y + 110 + r), fill=(255, 214, 64))
                    dd.text((x, TABLE_Y + 113), str(i + 1), font=font("anton", max(8, int(66 * sc))),
                            fill=(30, 30, 30), anchor="mm")
            sc = ease_out_back((k - 0.3) / 0.35)
            if sc > 0.01:
                dd.text((W / 2, 1420), "WHERE'S THE BALL?", font=font("anton", max(8, int(96 * sc))),
                        fill=(255, 255, 255), anchor="mm")
                dd.text((W / 2, 1515), "comment 1, 2 or 3", font=font("poppins_b", max(8, int(52 * sc))),
                        fill=(255, 214, 64), anchor="mm")
        enc.write(img)
    final_slot = pos[ball_cup] + 1

    mix = Mix(TOTAL, seed=7)
    r = mix.rng
    mix.add(sfx_whoosh(r, 0.35, 300, 2500, 0.35), 0.0)
    th = lp(sfx_kick(0.9), 900)
    mix.add(th, T_DROP, 0.8)
    mix.add(sfx_snare(r, 0.25), T_DROP)
    for (t0, dur, pair) in swaps:
        mix.add(sfx_whoosh(r, dur, 350, 4500, 0.4), t0, pan=r.uniform(-0.4, 0.4))
    # accelerating beat under the shuffle
    t = T_SWAP0
    beat = 0.5
    i = 0
    while t < T_SWAP1:
        mix.add(sfx_kick(0.55), t)
        mix.add(sfx_hat(r, 0.12), t + beat / 2)
        if i % 2 == 1:
            mix.add(sfx_snare(r, 0.18), t)
        t += beat
        beat = max(0.26, beat * 0.965)
        i += 1
    for k in range(3):
        mix.add(sfx_beep(784, 0.1, 0.32), T_SWAP1 + 0.6 + k)
    mix.add(sfx_ding(1046.5, 0.5), T_SWAP1 + 3.6)
    mix.add(sfx_pop(r, 520, 0.4), T_SWAP1)
    mix.save(WAV)
    enc.finish(WAV)
    return final_slot, len(swaps)


if __name__ == "__main__":
    print("answer cup", main())
