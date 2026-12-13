from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from common import *

OUT = ROOT + "/p3/out/Puzzle 13 - IQ matrix.mp4"
WAV = ROOT + "/p3/out/p13.wav"
PAPER = (244, 241, 234)
INK = (20, 20, 22)
RED = (226, 44, 40)
CELL, GX0, GY0 = 250, 165, 560
SHAPES = ["circle", "square", "triangle"]
FILLS = ["solid", "outline", "striped"]
T_TILE0, TILE_DT = 0.5, 0.14
T_CD = 15.0


def attrs(r, c, perm):
    s = perm[0][(c + r) % 3]
    n = perm[1][(c + 2 * r) % 3]
    fl = perm[2][(2 * c + r) % 3]
    return s, n, fl


def shape_path(c, kind, x, y, rad):
    if kind == "circle":
        c.new_sub_path(); c.arc(x, y, rad, 0, 2 * math.pi)
    elif kind == "square":
        c.rectangle(x - rad * 0.88, y - rad * 0.88, rad * 1.76, rad * 1.76)
    else:
        c.move_to(x, y - rad * 1.02); c.line_to(x + rad * 1.0, y + rad * 0.78); c.line_to(x - rad * 1.0, y + rad * 0.78)
        c.close_path()


def draw_item(c, kind, fill, x, y, rad):
    ink = tuple(v / 255 for v in INK)
    if fill == "solid":
        shape_path(c, kind, x, y, rad); c.set_source_rgb(*ink); c.fill()
    else:
        if fill == "striped":
            c.save(); shape_path(c, kind, x, y, rad); c.clip()
            c.set_source_rgb(*ink); c.set_line_width(4)
            for k in range(-6, 7):
                o = k * 11
                c.move_to(x + o - rad * 1.5, y + rad * 1.5); c.line_to(x + o + rad * 1.5, y - rad * 1.5)
            c.stroke(); c.restore()
        shape_path(c, kind, x, y, rad); c.set_source_rgb(*ink); c.set_line_width(5); c.stroke()


def draw_tile(c, cx, cy, s, n, fl, scale=1.0, size=CELL):
    rad = 30 * scale * size / CELL
    sp = 74 * scale * size / CELL
    pos = {1: [(0, 0)], 2: [(-0.5, 0), (0.5, 0)], 3: [(0, -0.48), (-0.55, 0.45), (0.55, 0.45)]}[n]
    for (dx, dy) in pos:
        draw_item(c, SHAPES[s], FILLS[fl], cx + dx * sp * 1.25, cy + dy * sp * 1.25, rad)


def main():
    rng = np.random.default_rng(1313)
    perm = [list(rng.permutation(3)) for _ in range(3)]
    perm[1] = [p + 1 for p in perm[1]]  # counts 1..3
    ans = attrs(2, 2, perm)
    # distractors: each breaks exactly one rule
    d1 = ((ans[0] + 1) % 3, ans[1], ans[2])
    d2 = (ans[0], ans[1] % 3 + 1, ans[2])
    d3 = (ans[0], ans[1], (ans[2] + 1) % 3)
    opts = [ans, d1, d2, d3]
    order = list(rng.permutation(4))
    opts = [opts[i] for i in order]
    answer = "ABCD"[opts.index(ans)]
    # sanity: the answer is the only option that keeps every row & column latin
    def valid(o):
        grid = {(r, c): attrs(r, c, perm) for r in range(3) for c in range(3)}
        grid[(2, 2)] = o
        for k in range(3):
            for line in ([grid[(k, j)] for j in range(3)], [grid[(j, k)] for j in range(3)]):
                for a in range(3):
                    if len({x[a] for x in line}) != 3:
                        return False
        return True
    assert [valid(o) for o in opts].count(True) == 1 and valid(ans)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paper = np.array(PAPER, np.float32) + gaussian_filter(rng.standard_normal((H, W)), 0.7)[..., None] * 2.5
    bg = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.rectangle((165, 200, 205, 240), fill=RED)
    d.text((225, 220), "IQ TEST  ·  NO. 13", font=font("poppins_b", 36), fill=INK, anchor="lm")
    d.text((165, 330), "Which tile", font=font("archivo", 92), fill=INK, anchor="lm")
    d.text((165, 440), "completes it?", font=font("archivo", 92), fill=INK, anchor="lm")
    d.text((W - 165, 220), "only 2% solve it", font=font("poppins_m", 36), fill=RED, anchor="rm")

    OPT_Y, OPT_S = 1470, 180
    OPT_X = [165 + i * (OPT_S + 10 + 10) + OPT_S / 2 for i in range(4)]
    OPT_X = [W / 2 + (i - 1.5) * 200 for i in range(4)]
    T_OPT = T_TILE0 + 9 * TILE_DT + 0.2
    T_CD0 = T_OPT + 0.6
    T_CD1 = T_CD0 + T_CD
    TOTAL = T_CD1 + 2.6

    def layer(t):
        s, c = surf()
        c.set_source_rgb(*[v / 255 for v in INK]); c.set_line_width(3)
        for i in range(4):
            c.move_to(GX0 + i * CELL, GY0); c.line_to(GX0 + i * CELL, GY0 + 3 * CELL); c.stroke()
            c.move_to(GX0, GY0 + i * CELL); c.line_to(GX0 + 3 * CELL, GY0 + i * CELL); c.stroke()
        for k in range(9):
            r_, c_ = divmod(k, 3)
            p = (t - (T_TILE0 + k * TILE_DT)) / 0.25
            if p <= 0:
                continue
            sc = ease_out_back(p)
            cx, cy = GX0 + (c_ + 0.5) * CELL, GY0 + (r_ + 0.5) * CELL
            if k == 8:
                c.set_source_rgb(*[v / 255 for v in RED])
                c.rectangle(GX0 + 2 * CELL + 10, GY0 + 2 * CELL + 10, CELL - 20, CELL - 20); c.fill()
            else:
                draw_tile(c, cx, cy, *attrs(r_, c_, perm), scale=sc)
        if t > T_OPT:
            p = ease_out_back((t - T_OPT) / 0.35)
            for i, o in enumerate(opts):
                x = OPT_X[i]
                y = OPT_Y + (1 - p) * 120
                c.set_source_rgb(*[v / 255 for v in INK]); c.set_line_width(3)
                c.rectangle(x - OPT_S / 2, y - OPT_S / 2, OPT_S, OPT_S); c.stroke()
                draw_tile(c, x, y, *o, size=OPT_S)
        return s2pil(s)

    enc = Encoder(OUT)
    full = None
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        img = bg.copy()
        if t < T_OPT + 0.4:
            img.alpha_composite(layer(t))
        else:
            if full is None:
                full = layer(99)
            img.alpha_composite(full)
        dd = ImageDraw.Draw(img)
        if T_TILE0 + 8 * TILE_DT < t:
            dd.text((GX0 + 2.5 * CELL, GY0 + 2.5 * CELL), "?", font=font("archivo", 130), fill=PAPER, anchor="mm")
        if t > T_OPT + 0.2:
            for i in range(4):
                dd.text((OPT_X[i], OPT_Y + OPT_S / 2 + 44), "ABCD"[i], font=font("poppins_b", 46), fill=INK, anchor="mm")
        if T_CD0 <= t < T_CD1:
            rem = T_CD1 - t
            dd.rectangle((GX0, GY0 - 40, GX0 + 3 * CELL, GY0 - 32), fill=(215, 210, 200))
            dd.rectangle((GX0, GY0 - 40, GX0 + 3 * CELL * rem / T_CD, GY0 - 32), fill=RED if rem <= 5 else INK)
            dd.text((W / 2, 1710), f"{int(math.ceil(rem))}s · pause if you need more time", font=font("poppins_m", 36),
                    fill=(90, 90, 95), anchor="mm")
        elif t >= T_CD1:
            sc = ease_out_back((t - T_CD1) / 0.3)
            if sc > 0.02:
                dd.rectangle((W / 2 - 400 * sc, 1720 - 56 * sc, W / 2 + 400 * sc, 1720 + 56 * sc), fill=RED)
                dd.text((W / 2, 1720), "comment A, B, C or D", font=font("poppins_b", max(6, int(52 * sc))),
                        fill=(255, 255, 255), anchor="mm")
        enc.write(img)

    mix = Mix(TOTAL, seed=13)
    r = mix.rng

    def marimba(fq, g=0.3):
        t2 = tt(0.6)
        y = (np.sin(2 * np.pi * fq * t2) * np.exp(-t2 / 0.18) + 0.35 * np.sin(2 * np.pi * fq * 4 * t2) * np.exp(-t2 / 0.03))
        return y * np.minimum(1, t2 / 0.002) * g

    scale = [60, 62, 64, 67, 69, 72, 74, 76, 79]
    for k in range(9):
        mix.add(marimba(midi(scale[k]), 0.28), T_TILE0 + k * TILE_DT, pan=-0.4 + 0.1 * k)
    for i in range(4):
        mix.add(marimba(midi([72, 76, 79, 84][i]), 0.22), T_OPT + i * 0.07)
    chords = [(48, 55, 59, 64), (45, 52, 55, 60), (41, 48, 52, 57), (43, 50, 55, 59)]
    t = T_CD0
    i = 0
    while t < T_CD1 - 0.5:
        dur = min(3.0, T_CD1 - t)
        mix.add(pad_note([midi(x) for x in chords[i % 4]], dur, 0.12, 1100), t)
        for k in range(6):
            ts = t + k * 0.5
            if ts < T_CD1:
                mix.add(marimba(midi(chords[i % 4][[0, 2, 1, 3, 2, 1][k]] + 24), 0.07), ts, pan=0.3 if k % 2 else -0.3)
        t += 3.0
        i += 1
    for s_ in range(int(T_CD)):
        mix.add(sfx_tick(r, 2000, 0.25), T_CD0 + s_)
        if T_CD - s_ <= 5:
            mix.add(sfx_beep(880, 0.1, 0.25), T_CD0 + s_)
    mix.add(sfx_ding(1046.5, 0.45), T_CD1)
    mix.add(sfx_ding(1568, 0.3), T_CD1 + 0.15)
    mix.save(WAV)
    enc.finish(WAV)
    return answer, opts, ans, TOTAL


if __name__ == "__main__":
    print(main())
