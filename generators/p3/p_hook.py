"""Hook-first word search: 'Find the word SMART'. Built to cut the 3-second skip rate."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import HQEncoder

OUT = ROOT + "/p3/out5/Hook 1 - find the word SMART.mp4"
WAV = ROOT + "/p3/out5/hook1.wav"
COLS, ROWS, CELL = 11, 12, 76
GX0, GY0 = 172, 528
WORD = "SMART"
ANS = (9, 7)          # row, col (0-based) of S
DIRV = (-1, -1)       # reads up-left
T_H1, T_H2, T_UP, T_REVEAL, TOTAL = 4.5, 7.5, 10.0, 99.0, 13.0
INK = (22, 22, 28)
YEL = (255, 214, 0)
RED = (235, 50, 60)
PAPER = (250, 248, 242)
LET = "ABCDEFGHIJK"
DIRS = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]


def count_word(g, w):
    n = 0
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in DIRS:
                ok = True
                for i, ch in enumerate(w):
                    rr, cc = r + dr * i, c + dc * i
                    if not (0 <= rr < ROWS and 0 <= cc < COLS) or g[rr][cc] != ch:
                        ok = False
                        break
                n += ok
    return n


def build_grid(rng):
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    wts = np.ones(26)
    for ch in "SMART":
        wts[alpha.index(ch)] = 4.0
    wts /= wts.sum()
    decoys = ["SMAR", "MART", "SMRAT", "SMAT", "SNART", "STAR", "SMAPT", "SWART", "TRAMP", "SMARI"]
    for _ in range(5000):
        g = [[None] * COLS for _ in range(ROWS)]
        for i, ch in enumerate(WORD):
            g[ANS[0] + DIRV[0] * i][ANS[1] + DIRV[1] * i] = ch
        for d in decoys * 2:
            for _try in range(40):
                r, c = int(rng.integers(ROWS)), int(rng.integers(COLS))
                dr, dc = DIRS[int(rng.integers(8))]
                cells = [(r + dr * i, c + dc * i) for i in range(len(d))]
                if all(0 <= a < ROWS and 0 <= b < COLS and (g[a][b] in (None, d[k])) for k, (a, b) in enumerate(cells)):
                    for k, (a, b) in enumerate(cells):
                        g[a][b] = d[k]
                    break
        for r in range(ROWS):
            for c in range(COLS):
                if g[r][c] is None:
                    g[r][c] = alpha[int(rng.choice(26, p=wts))]
        if count_word(g, WORD) == 1:
            return g
    raise RuntimeError("no grid")


def emoji_img(ch, size):
    im = Image.new("RGBA", (140, 130), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=font("emoji", 109), embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def cell_xy(r, c):
    return GX0 + (c + 0.5) * CELL, GY0 + (r + 0.5) * CELL


def main():
    os.makedirs(ROOT + "/p3/out5", exist_ok=True)
    rng = np.random.default_rng(4242)
    g = build_grid(rng)
    answer = f"{LET[ANS[1]]}{ANS[0] + 1}"

    # ---- static base (frame 0 shows EVERYTHING) ----
    base = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(base)
    # top band
    d.rectangle((0, 0, W, 470), fill=YEL)
    d.rounded_rectangle((W / 2 - 230, 140, W / 2 + 230, 200), 30, fill=INK)
    d.text((W / 2, 171), "IQ CHECK  ·  10 SECONDS", font=font("poppins_b", 32), fill=YEL, anchor="mm")
    f1 = font("archivo", 76)
    left = "Find the word"
    lw = text_w(d, left + " ", f1)
    chip_w = text_w(d, WORD, f1) + 40
    x0 = W / 2 - (lw + chip_w) / 2
    d.text((x0, 290), left, font=f1, fill=INK, anchor="lm")
    d.rounded_rectangle((x0 + lw, 290 - 52, x0 + lw + chip_w, 290 + 50), 16, fill=INK)
    d.text((x0 + lw + chip_w / 2, 294), WORD, font=f1, fill=YEL, anchor="mm")
    # grid card
    d.rounded_rectangle((GX0 - 70, GY0 - 62, GX0 + COLS * CELL + 22, GY0 + ROWS * CELL + 22), 28, fill=(255, 255, 255),
                        outline=(225, 220, 205), width=3)
    fl = font("poppins_b", 26)
    for c in range(COLS):
        d.text((GX0 + (c + 0.5) * CELL, GY0 - 28), LET[c], font=fl, fill=(160, 155, 140), anchor="mm")
    for r in range(ROWS):
        d.text((GX0 - 38, GY0 + (r + 0.5) * CELL), str(r + 1), font=fl, fill=(160, 155, 140), anchor="mm")
    fg = font("archivo", 50)
    for r in range(ROWS):
        for c in range(COLS):
            x, y = cell_xy(r, c)
            d.text((x, y + 2), g[r][c], font=fg, fill=INK, anchor="mm")
    grid_box = (GX0, GY0, GX0 + COLS * CELL, GY0 + ROWS * CELL)
    brain = emoji_img("🧠", 74)
    clock = emoji_img("⏰", 78)
    point = emoji_img("👇", 66)

    def sub_line(img, text, col=INK, bg=None, sc=1.0):
        dd = ImageDraw.Draw(img)
        f = font("poppins_b", max(8, int(46 * sc)))
        if bg:
            w_ = text_w(dd, text, f) + 60
            dd.rounded_rectangle((W / 2 - w_ / 2, 400 - 36 * sc, W / 2 + w_ / 2, 400 + 36 * sc), int(36 * sc), fill=bg)
        dd.text((W / 2, 402), text, font=f, fill=col, anchor="mm")

    # magnifier path (Lissajous over the grid)
    def lens_pos(t):
        cx = (grid_box[0] + grid_box[2]) / 2 + 280 * math.sin(t * 0.9 + 1.2)
        cy = grid_box[1] + 175 + 95 * math.sin(t * 1.3 + 0.3)
        return cx, cy

    enc = HQEncoder(OUT)
    nf = int(round(TOTAL * FPS))
    for f in range(nf):
        t = f / FPS
        img = base.copy()
        # ---- sub line / hints ----
        if t < T_H1:
            sub_line(img, "Only 3% find it in 10 seconds")
        elif t < T_H2:
            sc = ease_out_back((t - T_H1) / 0.3)
            sub_line(img, "HINT: it's diagonal", col=(255, 255, 255), bg=INK, sc=sc)
        elif t < T_UP:
            sc = ease_out_back((t - T_H2) / 0.3)
            sub_line(img, "HINT 2: the S is in the bottom half", col=(255, 255, 255), bg=RED, sc=sc)
        # ---- magnifier ----
        if t < T_UP:
            cx, cy = lens_pos(t)
            R, z = 104, 1.6
            src = img.crop((int(cx - R / z), int(cy - R / z), int(cx + R / z), int(cy + R / z))).resize((2 * R, 2 * R), Image.BICUBIC)
            mask = Image.new("L", (2 * R, 2 * R), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse((cx - R + 8, cy - R + 14, cx + R + 8, cy + R + 14), fill=(0, 0, 0, 70))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
            img.paste(src, (int(cx - R), int(cy - R)), mask)
            dd = ImageDraw.Draw(img)
            ang = math.radians(45)
            hx0, hy0 = cx + math.cos(ang) * (R + 4), cy + math.sin(ang) * (R + 4)
            dd.line((hx0, hy0, hx0 + 95 * math.cos(ang), hy0 + 95 * math.sin(ang)), fill=INK, width=30)
            dd.ellipse((cx - R - 8, cy - R - 8, cx + R + 8, cy + R + 8), outline=INK, width=16)
            dd.arc((cx - R + 18, cy - R + 18, cx + R - 18, cy + R - 18), 200, 250, fill=(255, 255, 255), width=8)
        # ---- countdown bar (starts at frame 0) ----
        dd = ImageDraw.Draw(img)
        if t < T_UP:
            rem = T_UP - t
            x0b, x1b, yb = 150, 930, 1510
            dd.rounded_rectangle((x0b, yb - 22, x1b, yb + 22), 22, fill=(232, 228, 216))
            col = (40, 180, 100) if rem > 6 else ((255, 170, 0) if rem > 3 else RED)
            dd.rounded_rectangle((x0b, yb - 22, x0b + max(44, (x1b - x0b) * rem / T_UP), yb + 22), 22, fill=col)
            wob = int(6 * math.sin(t * 40)) if rem <= 3 else 0
            img.alpha_composite(clock, (x0b - 100, yb - clock.height // 2 + wob))
            dd.text((x1b + 52, yb), f"{int(math.ceil(rem))}", font=font("archivo", 54), fill=col, anchor="mm")
        # ---- time's up ----
        elif t < T_REVEAL:
            k = t - T_UP
            ov = Image.new("RGBA", (W, H), (20, 20, 26, int(200 * min(1, k / 0.15))))
            img.alpha_composite(ov)
            dd = ImageDraw.Draw(img)
            sc = ease_out_back(k / 0.3)
            if sc > 0.02:
                dd.text((W / 2, 760), "TIME'S UP!", font=font("archivo", max(8, int(120 * sc))), fill=YEL, anchor="mm")
            s2 = ease_out_back((k - 0.25) / 0.3)
            if s2 > 0.02:
                dd.text((W / 2, 900), "Comment where the S is", font=font("poppins_b", max(8, int(58 * s2))), fill=(255, 255, 255), anchor="mm")
                dd.text((W / 2, 975), "(like  C7)", font=font("poppins_b", max(8, int(44 * s2))), fill=(200, 200, 210), anchor="mm")
            s3 = ease_out_back((k - 0.55) / 0.3)
            if s3 > 0.9:
                dd.text((W / 2 + 30, 1120), "found it? you're top 3%", font=font("poppins_b", 48), fill=YEL, anchor="mm")
                img.alpha_composite(brain, (W // 2 - 330, 1120 - brain.height // 2))
                img.alpha_composite(point, (W // 2 - point.width // 2, 1200 + int(8 * math.sin(k * 8))))
        # ---- blink-and-you-miss-it reveal ----
        else:
            s_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(s_)
            (x1, y1) = cell_xy(*ANS)
            (x2, y2) = cell_xy(ANS[0] + DIRV[0] * 4, ANS[1] + DIRV[1] * 4)
            sd.line((x1, y1, x2, y2), fill=RED + (110,), width=70)
            for (xx, yy) in ((x1, y1), (x2, y2)):
                sd.ellipse((xx - 35, yy - 35, xx + 35, yy + 35), fill=RED + (110,))
            img.alpha_composite(s_)
            dd = ImageDraw.Draw(img)
            dd.rounded_rectangle((W / 2 - 300, 1480, W / 2 + 300, 1550), 35, fill=INK)
            dd.text((W / 2, 1515), "did you get it?", font=font("poppins_b", 42), fill=YEL, anchor="mm")
        enc.write(img)

    # ---------------- audio ----------------
    mix = Mix(TOTAL, seed=42)
    r = mix.rng
    # instant attention hit at frame 0
    mix.add(sfx_boom(r, 0.9)[: int(0.9 * SR)], 0.0)
    mix.add(sfx_whoosh(r, 0.35, 2000, 9000, 0.4), 0.0)
    # tense pulse bed (120 bpm 8ths) until time's up
    beat = 0.5
    t = 0.0
    i = 0
    while t < T_UP - 0.01:
        n = [45, 45, 48, 45, 43, 43, 47, 43][i % 8]
        tb = tt(beat / 2 * 0.9)
        b = (np.sin(2 * np.pi * midi(n) * tb) + 0.4 * np.sign(np.sin(2 * np.pi * midi(n) * tb)) * 0.3)
        b *= np.exp(-tb / 0.12)
        mix.add(lp(b, 900) * 0.3, t)
        mix.add(lp(b, 900) * 0.18, t + beat / 2)
        if i % 2 == 0:
            mix.add(sfx_kick(0.35), t)
        mix.add(sfx_hat(r, 0.06), t + beat / 2)
        t += beat
        i += 1
    for s in range(int(T_UP)):
        mix.add(sfx_tick(r) if s % 2 == 0 else sfx_tock(r), float(s), 0.9)
        if T_UP - s <= 3:
            mix.add(sfx_beep(988, 0.12, 0.35), float(s))
            mix.add(sfx_kick(0.6), float(s) + 0.5)
    for th in (T_H1, T_H2):
        mix.add(sfx_whoosh(r, 0.3, 500, 6000, 0.35), th - 0.1)
        mix.add(sfx_ding(1318.5, 0.35, 0.8), th)
    t3 = tt(0.7)
    buzz = np.sign(np.sin(2 * np.pi * 130 * t3)) * np.minimum(1, (0.7 - t3) / 0.08)
    mix.add(lp(buzz, 1800) * 0.4, T_UP)
    for k_, fq in enumerate((1568, 1976, 2349)):
        mix.add(sfx_ding(fq, 0.25, 0.6), T_REVEAL + k_ * 0.05)
    mix.save(WAV)
    enc.finish(WAV)
    return answer, ["".join(row) for row in g]


if __name__ == "__main__":
    a, rows = main()
    print("answer", a)
    for i, row in enumerate(rows):
        print(f"{i + 1:2d} {row}")
