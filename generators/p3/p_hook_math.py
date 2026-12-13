"""Hook 2: emoji fruit math with a count trap and an order-of-operations trap."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from common import *
from pause_kit import HQEncoder
from hook_kit import *

OUT = ROOT + "/p3/out5/Hook 2 - fruit math.mp4"
WAV = ROOT + "/p3/out5/hook2.wav"
T_H1, T_H2, T_UP, TOTAL = 4.5, 7.5, 10.0, 13.0
BLUE = (46, 107, 255)
VAL = {"🍎": 10, "🍌": 1, "🥥": 1}
# each term: (emoji, count). Row = terms + ops + result
ROWS = [
    ([("🍎", 1), "+", ("🍎", 1), "+", ("🍎", 1)], "30"),
    ([("🍎", 1), "+", ("🍌", 4), "+", ("🍌", 4)], "18"),
    ([("🍌", 4), "−", ("🥥", 2)], "2"),
    ([("🥥", 1), "+", ("🍎", 1), "×", ("🍌", 3)], "?"),
]


def check():
    def ev(terms):
        expr = ""
        for x in terms:
            if isinstance(x, tuple):
                expr += str(VAL[x[0]] * x[1])
            else:
                expr += {"+": "+", "−": "-", "×": "*"}[x]
        return eval(expr)
    for terms, res in ROWS[:3]:
        assert ev(terms) == int(res), (terms, res)
    return ev(ROWS[3][0])


TILE_W, TILE_H, OP_W, EQ_W, RES_W = 176, 150, 64, 64, 140


def term_tile(em, n, s=1.0):
    im = Image.new("RGBA", (TILE_W, TILE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, TILE_W - 1, TILE_H - 1), 26, fill=(255, 255, 255), outline=(220, 224, 236), width=3)
    if n == 1:
        e = emoji_img(em, int(104 * s))
        im.alpha_composite(e, ((TILE_W - e.width) // 2, (TILE_H - e.height) // 2))
    else:
        sz = 62
        e = emoji_img(em, sz)
        pos = {2: [(-0.5, 0), (0.5, 0)], 3: [(-0.5, -0.5), (0.5, -0.5), (0, 0.5)],
               4: [(-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)]}[n]
        for (px, py) in pos:
            x = TILE_W / 2 + px * 66 - e.width / 2
            y = TILE_H / 2 + py * 62 - e.height / 2
            im.alpha_composite(e, (int(x), int(y)))
    return im


def main():
    os.makedirs(ROOT + "/p3/out5", exist_ok=True)
    answer = check()
    base = Image.new("RGBA", (W, H), PAPER + (255,))
    header(base, BLUE, "IQ CHECK  ·  10 SECONDS", "Solve the", "LAST LINE", txt=(255, 255, 255),
           chip_bg=(255, 214, 0), chip_fg=INK, pill_bg=(255, 255, 255), pill_fg=BLUE)
    tiles = {}
    row_y = [600, 790, 980, 1235]
    layout = []
    for ri, (terms, res) in enumerate(ROWS):
        widths = [TILE_W if isinstance(x, tuple) else OP_W for x in terms] + [EQ_W, RES_W]
        total = sum(widths) + 14 * (len(widths) - 1)
        x = W / 2 - total / 2
        items = []
        for x_ in terms + ["=", res]:
            w_ = TILE_W if isinstance(x_, tuple) else (RES_W if x_ is res else OP_W)
            items.append((x_, x, w_))
            x += w_ + 14
        layout.append(items)
    d = ImageDraw.Draw(base)
    # divider before the question line
    d.line((120, 1108, 960, 1108), fill=(200, 205, 220), width=4)
    fo = font("archivo", 76)
    for ri, items in enumerate(layout):
        y = row_y[ri]
        for (x_, x, w_) in items:
            if isinstance(x_, tuple):
                continue
            if x_ == "?":
                continue
            d.text((x + w_ / 2, y + 4), x_, font=fo, fill=INK if ri < 3 else BLUE, anchor="mm")

    enc = HQEncoder(OUT)
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        img = base.copy()
        for ri, items in enumerate(layout):
            y = row_y[ri]
            for ti, (x_, x, w_) in enumerate(items):
                if isinstance(x_, tuple):
                    bob = 4 * math.sin(t * 3 + ri * 0.9 + ti * 0.5)
                    if (x_, ri) not in tiles:
                        tiles[(x_, ri)] = term_tile(*x_)
                    tl = tiles[(x_, ri)]
                    img.alpha_composite(tl, (int(x), int(y - TILE_H / 2 + bob)))
                elif x_ == "?":
                    pulse = 1 + 0.08 * math.sin(t * 6)
                    s_ = int(RES_W * pulse)
                    dd = ImageDraw.Draw(img)
                    dd.rounded_rectangle((x + w_ / 2 - s_ / 2, y - s_ / 2 * 0.95, x + w_ / 2 + s_ / 2, y + s_ / 2 * 0.95), 24, fill=BLUE)
                    dd.text((x + w_ / 2, y + 4), "?", font=font("archivo", int(84 * pulse)), fill=(255, 255, 255), anchor="mm")
        hints(img, t, "95% get this WRONG", "HINT: look closer at the last line", "HINT 2: count every fruit",
              T_H1, T_H2, T_UP, intro_col=(255, 255, 255))
        if t < T_UP:
            countdown(img, t, T_UP, T_UP)
        else:
            end_card(img, t - T_UP, "Comment your answer", "(just the number)", "got it? you're top 5%")
        enc.write(img)

    mix = Mix(TOTAL, seed=52)
    tense_audio(mix, T_UP, T_H1, T_H2, root=47)
    mix.save(WAV)
    enc.finish(WAV)
    return answer


if __name__ == "__main__":
    print("answer", main())
