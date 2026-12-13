from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from common import *

FONTS["mono_b"] = ROOT + "/fonts/gf/ofl/anonymouspro/AnonymousPro-Bold.ttf"
FONTS["mono"] = ROOT + "/fonts/gf/ofl/anonymouspro/AnonymousPro-Regular.ttf"
FONTS["dmono_b"] = ROOT + "/fonts/DejaVuSansMono-Bold.ttf"

OUT = ROOT + "/p3/out/Puzzle 11 - crack the code.mp4"
WAV = ROOT + "/p3/out/p11.wav"
SECRET = "249"
CLUES = [("860", "Nothing is correct"),
         ("413", "One number is correct\nbut wrongly placed"),
         ("798", "One number is correct\nbut wrongly placed"),
         ("236", "One number is correct\nand well placed"),
         ("928", "Two numbers are correct\nbut wrongly placed")]
ORDER = [3, 1, 4, 0, 2]  # display order (shuffled so it isn't solved top-down)
GREEN = (60, 255, 120)
DIM = (30, 140, 70)
T_TITLE, T_CL0, CL_T = 0.0, 1.0, 0.75
T_CD = 15.0
TOTAL_END = 2.8


def crt_bg(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
    base = np.array([4, 14, 8], np.float32)
    img = base * (1.4 - r)[..., None]
    img += gaussian_filter(rng.standard_normal((H, W)), 0.6)[..., None] * 3
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def scanlines():
    a = np.zeros((H, W, 4), np.uint8)
    a[::4, :, 3] = 60
    a[1::4, :, 3] = 25
    return Image.fromarray(a)


def tile(d, x, y, ch, f, on=1.0):
    s = 92
    col = tuple(int(c * on) for c in GREEN)
    d.rounded_rectangle((x, y, x + s, y + s), 14, outline=col + (255,), width=4)
    d.text((x + s / 2, y + s / 2 + 2), ch, font=f, fill=col + (255,), anchor="mm")


def main():
    rng = np.random.default_rng(1111)
    bg = crt_bg(rng)
    sl = scanlines()
    ft = font("mono_b", 92)
    fsub = font("mono", 40)
    fdig = font("dmono_b", 64)
    fcl = font("mono_b", 38)
    rows_y = [560 + i * 168 for i in range(5)]
    t_cl_end = T_CL0 + len(CLUES) * CL_T
    T_CD0 = t_cl_end + 0.6
    T_CD1 = T_CD0 + T_CD
    TOTAL = T_CD1 + TOTAL_END

    def frame_layer(t):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # terminal window
        d.rounded_rectangle((50, 170, 1030, 1560), 28, outline=DIM + (255,), width=3)
        d.line((50, 230, 1030, 230), fill=DIM + (255,), width=3)
        for k, cx in enumerate((90, 130, 170)):
            d.ellipse((cx - 11, 200 - 11, cx + 11, 200 + 11), outline=DIM + (255,), width=3)
        d.text((W / 2, 200), "vault.exe", font=fsub, fill=DIM + (255,), anchor="mm")
        # title typing
        title = "CRACK THE CODE"
        n = int(len(title) * min(1, t / 0.7))
        cur = "_" if (int(t * 3) % 2 == 0 and n < len(title)) or t < 0.75 else ""
        d.text((W / 2, 320), title[:n] + cur, font=ft, fill=GREEN + (255,), anchor="mm")
        if t > 0.75:
            d.text((W / 2, 420), "> enter the 3-digit code", font=fsub, fill=DIM + (255,), anchor="mm")
        # clue rows
        for row, ci in enumerate(ORDER):
            t0 = T_CL0 + row * CL_T
            if t < t0:
                continue
            k = t - t0
            guess, text = CLUES[ci]
            y = rows_y[row]
            for j, ch in enumerate(guess):
                if k > j * 0.06:
                    tile(d, 80 + j * 108, y, ch, fdig)
            chars = int(len(text) * min(1, max(0, (k - 0.15) / 0.5)))
            d.multiline_text((430, y + 46), text[:chars], font=fcl, fill=GREEN + (255,), anchor="lm", spacing=10)
        # answer slots
        if t > t_cl_end:
            y = 1420
            d.text((150, y + 46), "CODE:", font=font("mono_b", 54), fill=GREEN + (255,), anchor="lm")
            for j in range(3):
                x = 420 + j * 130
                blink = 0.55 + 0.45 * math.sin(t * 6 + j)
                d.rounded_rectangle((x, y, x + 100, y + 100), 14, outline=tuple(int(c * blink) for c in GREEN) + (255,), width=5)
                d.text((x + 50, y + 52), "?", font=fdig, fill=tuple(int(c * blink) for c in GREEN) + (255,), anchor="mm")
        return lay

    static_full = None
    enc = Encoder(OUT)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        if t < t_cl_end + 0.05 or t >= T_CD1 - 0.01:
            lay = frame_layer(t)
        else:
            lay = frame_layer(t)  # slots blink, cheap enough
        img = bg.copy()
        img.alpha_composite(glow(lay, 10, 1.1))
        d = ImageDraw.Draw(img)
        if T_CD0 <= t < T_CD1:
            rem = T_CD1 - t
            x0, x1, y = 120, 960, 1640
            d.rectangle((x0, y - 14, x1, y + 14), outline=DIM, width=3)
            col = GREEN if rem > 5 else (255, 80, 80)
            d.rectangle((x0 + 6, y - 8, x0 + 6 + (x1 - x0 - 12) * rem / T_CD, y + 8), fill=col)
            d.text((W / 2, 1720), f"time left: {int(math.ceil(rem)):02d}s", font=fsub, fill=col, anchor="mm")
            if int(t * 1.5) % 2 == 0:
                d.text((W / 2, 1790), "|| pause if you need more time", font=font("mono", 34), fill=DIM, anchor="mm")
        elif t >= T_CD1:
            k = t - T_CD1
            sc = ease_out_back(k / 0.3)
            if sc > 0.02:
                lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d2 = ImageDraw.Draw(lay2)
                d2.text((W / 2, 1680), "ACCESS DENIED?", font=font("mono_b", max(6, int(70 * sc))), fill=(255, 80, 80, 255), anchor="mm")
                d2.text((W / 2, 1770), "comment the code", font=font("mono_b", max(6, int(56 * sc))), fill=GREEN + (255,), anchor="mm")
                img.alpha_composite(glow(lay2, 10, 1.2))
        img.alpha_composite(sl)
        # subtle flicker
        if f % 47 == 0:
            img = Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), (0, 0, 0)), 0.15).convert("RGBA")
        enc.write(img)

    # ---- audio ----
    mix = Mix(TOTAL, seed=11)
    r = mix.rng
    tq = tt(TOTAL)
    hum = (np.sin(2 * np.pi * 55 * tq) * 0.5 + np.sin(2 * np.pi * 110 * tq) * 0.25 +
           lp(r.standard_normal(len(tq)), 300) * 0.6)
    mix.add(hum / np.abs(hum).max() * 0.08, 0)

    def key_click():
        t2 = tt(0.035)
        y = bp(r.standard_normal(len(t2)), 1500, 6000) * adsr(len(t2), 0.0005, 0.006)
        y += 0.4 * np.sin(2 * np.pi * r.uniform(180, 260) * t2) * adsr(len(t2), 0.001, 0.01)
        return y * r.uniform(0.35, 0.5)

    # title typing
    for k in range(14):
        mix.add(key_click(), k * 0.05)
    for row in range(len(CLUES)):
        t0 = T_CL0 + row * CL_T
        for j in range(3):
            mix.add(sfx_beep(660 + 110 * j, 0.05, 0.18), t0 + j * 0.06)
        for k in range(12):
            mix.add(key_click(), t0 + 0.15 + k * 0.04 + r.uniform(0, 0.01))
    mix.add(sfx_beep(1320, 0.15, 0.25), t_cl_end)
    for s in range(int(T_CD)):
        ts = T_CD0 + s
        rem = T_CD - s
        mix.add(sfx_tick(r, 2400, 0.4), ts)
        if rem <= 5:
            mix.add(sfx_beep(880, 0.1, 0.3), ts)
            mix.add(sfx_kick(0.5), ts)
    # denied buzz
    t3 = tt(0.5)
    buzz = np.sign(np.sin(2 * np.pi * 110 * t3)) * np.minimum(1, (0.5 - t3) / 0.05)
    mix.add(lp(buzz, 2000) * 0.3, T_CD1)
    mix.add(lp(buzz, 2000) * 0.3, T_CD1 + 0.6)
    mix.save(WAV)
    enc.finish(WAV)
    return SECRET, TOTAL


if __name__ == "__main__":
    print(main())
