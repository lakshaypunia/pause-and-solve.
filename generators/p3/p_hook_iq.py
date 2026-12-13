"""Hook 8: IQ matrix, count the sides and the dots. Hook-first layout."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from common import *
from pause_kit import HQEncoder
from hook_kit import *

OUT = ROOT + "/p3/out6/Hook 8 - IQ which shape is missing.mp4"
WAV = ROOT + "/p3/out6/hook8.wav"
T_H1, T_H2, T_UP = 5.0, 10.0, 15.0
TOTAL = 18.0
SW = (20, 20, 22)
RED = (226, 44, 40)
PAPER2 = (244, 241, 234)
CELL = 220
GX0, GY0 = (W - 3 * CELL) // 2, 520
OPT_Y, OPT_S = 1290, 150


def sides(r, c):
    return 3 + r + c


def dots(r, c):
    return (c + 2 * r) % 3 + 1


ANS = (sides(2, 2), dots(2, 2))
OPTS = [(8, 1), (7, 3), ANS, (6, 1)]


def check():
    def valid(o):
        g = {(r, c): (sides(r, c), dots(r, c)) for r in range(3) for c in range(3)}
        g[(2, 2)] = o
        for k in range(3):
            row = [g[(k, j)] for j in range(3)]
            col = [g[(j, k)] for j in range(3)]
            for line in (row, col):
                if [x[0] for x in line] != [line[0][0], line[0][0] + 1, line[0][0] + 2]:
                    return False
                if sorted(x[1] for x in line) != [1, 2, 3]:
                    return False
        return True
    ok = [valid(o) for o in OPTS]
    assert ok.count(True) == 1 and valid(ANS)
    return "ABCD"[OPTS.index(ANS)]


def poly(c, n, cx, cy, R, lw):
    c.set_source_rgb(*[v / 255 for v in SW])
    c.set_line_width(lw)
    c.set_line_join(cairo.LINE_JOIN_MITER)
    a0 = -math.pi / 2
    for i in range(n + 1):
        a = a0 + 2 * math.pi * i / n
        (c.move_to if i == 0 else c.line_to)(cx + R * math.cos(a), cy + R * math.sin(a))
    c.close_path()
    c.stroke()


def tile(c, cx, cy, spec, R, lw, dr):
    n, k = spec
    poly(c, n, cx, cy, R, lw)
    sp = dr * 2.8
    for i in range(k):
        x = cx + (i - (k - 1) / 2) * sp
        c.new_sub_path(); c.arc(x, cy + R * 0.08, dr, 0, 2 * math.pi)
        c.set_source_rgb(*[v / 255 for v in RED]); c.fill()


def main():
    os.makedirs(ROOT + "/p3/out6", exist_ok=True)
    answer = check()
    base = Image.new("RGBA", (W, H), PAPER2 + (255,))
    header(base, SW, "IQ TEST  ·  NO. 2  ·  15 SECONDS", "Which shape is", "MISSING?", txt=(255, 255, 255),
           chip_bg=RED, chip_fg=(255, 255, 255), pill_bg=(255, 255, 255), pill_fg=SW, size=66)
    s, c = surf()
    c.set_source_rgb(*[v / 255 for v in SW]); c.set_line_width(3)
    for i in range(4):
        c.move_to(GX0 + i * CELL, GY0); c.line_to(GX0 + i * CELL, GY0 + 3 * CELL); c.stroke()
        c.move_to(GX0, GY0 + i * CELL); c.line_to(GX0 + 3 * CELL, GY0 + i * CELL); c.stroke()
    for r in range(3):
        for col in range(3):
            if (r, col) == (2, 2):
                continue
            tile(c, GX0 + (col + 0.5) * CELL, GY0 + (r + 0.5) * CELL, (sides(r, col), dots(r, col)), 74, 6, 10)
    OX = [W / 2 + (i - 1.5) * 200 for i in range(4)]
    for i, o in enumerate(OPTS):
        c.set_source_rgb(*[v / 255 for v in SW]); c.set_line_width(3)
        c.rectangle(OX[i] - OPT_S / 2, OPT_Y - OPT_S / 2, OPT_S, OPT_S); c.stroke()
        tile(c, OX[i], OPT_Y, o, 52, 5, 7)
    base.alpha_composite(s2pil(s))
    d = ImageDraw.Draw(base)
    for i in range(4):
        d.text((OX[i], OPT_Y + OPT_S / 2 + 38), "ABCD"[i], font=font("poppins_b", 44), fill=SW, anchor="mm")

    enc = HQEncoder(OUT)
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        img = base.copy()
        dd = ImageDraw.Draw(img)
        pulse = 0.5 + 0.5 * math.sin(t * 5)
        x0, y0 = GX0 + 2 * CELL + 10, GY0 + 2 * CELL + 10
        col = tuple(int(RED[k] * (0.85 + 0.15 * pulse)) for k in range(3))
        dd.rectangle((x0, y0, x0 + CELL - 20, y0 + CELL - 20), fill=col)
        dd.text((x0 + (CELL - 20) / 2, y0 + (CELL - 20) / 2 + 4), "?", font=font("archivo", int(120 + 8 * pulse)),
                fill=PAPER2, anchor="mm")
        hints(img, t, "Only 2% get this right", "HINT: count the sides", "HINT 2: count the dots too",
              T_H1, T_H2, T_UP, intro_col=(255, 255, 255))
        if t < T_UP:
            countdown(img, t, T_UP, T_UP, y=1500)
        else:
            end_card(img, t - T_UP, "Comment A, B, C or D", None, "got it? IQ 130+ vibes", accent=(255, 214, 0))
        enc.write(img)

    mix = Mix(TOTAL, seed=88)
    tense_audio(mix, T_UP, T_H1, T_H2, root=46)
    mix.save(WAV)
    enc.finish(WAV)
    return answer


if __name__ == "__main__":
    print("answer", main())
