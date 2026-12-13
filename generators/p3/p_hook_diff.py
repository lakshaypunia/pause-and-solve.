"""Hook 3: spot 3 differences between two emoji scenes."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from common import *
from pause_kit import HQEncoder
from hook_kit import *

OUT = ROOT + "/p3/out5/Hook 3 - spot 3 differences.mp4"
WAV = ROOT + "/p3/out5/hook3.wav"
T_H1, T_H2, T_UP = 6.0, 10.0, 15.0
TOTAL = 18.0
PINK = (255, 72, 130)
COLS, ROWS, CW, CH = 7, 3, 116, 124
PANEL_W, PANEL_H = COLS * CW + 40, ROWS * CH + 30
PX = (W - PANEL_W) // 2
PY = [500, 950]
POOL = ["🍎", "🐶", "🌻", "🚗", "⚽", "🎈", "🍩", "🐱", "🌵", "🎸", "🍕", "⭐", "🦋", "🍌", "🐸", "🍉", "🚀", "🎁", "🐧", "🍔", "🌈"]


def cell_center(p, r, c):
    return PX + 20 + (c + 0.5) * CW, PY[p] + 15 + (r + 0.5) * CH


def main():
    os.makedirs(ROOT + "/p3/out5", exist_ok=True)
    rng = np.random.default_rng(5353)
    scene = [[POOL[int(i)] for i in rng.choice(len(POOL), COLS)] for _ in range(ROWS)]
    # make sure the swap targets exist and are spread out
    scene[0][5] = "🍎"
    scene[2][1] = "🚗"
    scene[1][3] = "🐱"
    bottom = [row[:] for row in scene]
    diffs = {(0, 5): ("swap", "🍅"),      # looks like an apple, is a tomato
             (2, 1): ("flip", None),       # facing the other way
             (1, 3): ("swap", "😺")}       # cat face vs grinning cat
    for (r, c), (kind, em) in diffs.items():
        if kind == "swap":
            bottom[r][c] = em
    flips = {(2, 1)}
    # verify exactly 3 differences
    nd = sum(1 for r in range(ROWS) for c in range(COLS) if scene[r][c] != bottom[r][c]) + len(flips)
    assert nd == 3

    base = Image.new("RGBA", (W, H), PAPER + (255,))
    header(base, PINK, "EYE TEST  ·  15 SECONDS", "Spot", "3 DIFFERENCES", txt=(255, 255, 255), chip_bg=INK,
           chip_fg=(255, 255, 255), pill_bg=(255, 255, 255), pill_fg=PINK, size=72, band_h=455)
    d = ImageDraw.Draw(base)
    for p in range(2):
        d.rounded_rectangle((PX, PY[p], PX + PANEL_W, PY[p] + PANEL_H), 28, fill=(255, 255, 255),
                            outline=(230, 220, 225), width=3)
    d.text((W / 2, (PY[0] + PANEL_H + PY[1]) / 2), "vs", font=font("archivo", 40), fill=(200, 160, 175), anchor="mm")

    cache = {}

    def sprite(em, flip, s):
        k = (em, flip, s)
        if k not in cache:
            im = emoji_img(em, s)
            if flip:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            cache[k] = im
        return cache[k]

    enc = HQEncoder(OUT)
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        img = base.copy()
        for p, grid in enumerate((scene, bottom)):
            for r in range(ROWS):
                for c in range(COLS):
                    # identical motion in both panels so movement never gives a difference away
                    bob = 5 * math.sin(t * 2.6 + r * 1.1 + c * 0.7)
                    em = grid[r][c]
                    flip = (p == 1 and (r, c) in flips)
                    sp = sprite(em, flip, 88)
                    x, y = cell_center(p, r, c)
                    img.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2 + bob)))
        hints(img, t, "Only 1% find all 3", "HINT: one of them is not a fruit", "HINT 2: one is facing the wrong way",
              T_H1, T_H2, T_UP, intro_col=(255, 255, 255))
        if t < T_UP:
            countdown(img, t, T_UP, T_UP, y=1430)
        else:
            end_card(img, t - T_UP, "How many did you find?", "comment 1, 2 or 3", "found all 3? top 1%", accent=(255, 214, 0))
        enc.write(img)

    mix = Mix(TOTAL, seed=63)
    tense_audio(mix, T_UP, T_H1, T_H2, root=43)
    mix.save(WAV)
    enc.finish(WAV)
    return {f"{'top/bottom'} row{r + 1} col{c + 1}": v for (r, c), v in diffs.items()}


if __name__ == "__main__":
    print(main())
