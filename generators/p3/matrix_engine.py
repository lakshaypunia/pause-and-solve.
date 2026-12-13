"""Shared renderer for the 'IQ TEST' matrix series (Swiss minimal style)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
from common import *

PAPER = (244, 241, 234)
INK = (20, 20, 22)
CELL, GX0, GY0 = 250, 165, 560
T_TILE0, TILE_DT = 0.5, 0.14
T_CD = 15.0
OPT_Y, OPT_S = 1470, 180


def render(no, accent, tiles, opts, answer_spec, draw_fn, out, seed, hook="only 2% solve it",
           key=60, title=("Which tile", "completes it?")):
    """tiles: 9 specs in row order (index 8 is the missing one, ignored).
    draw_fn(c, cx, cy, spec, size, scale) draws one tile's content."""
    assert sum(1 for o in opts if o == answer_spec) == 1
    answer = "ABCD"[opts.index(answer_spec)]
    rng = np.random.default_rng(seed)
    paper = np.array(PAPER, np.float32) + gaussian_filter(rng.standard_normal((H, W)), 0.7)[..., None] * 2.5
    bg = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(bg)
    d.rectangle((165, 200, 205, 240), fill=accent)
    d.text((225, 220), f"IQ TEST  ·  NO. {no}", font=font("poppins_b", 36), fill=INK, anchor="lm")
    d.text((165, 330), title[0], font=font("archivo", 92), fill=INK, anchor="lm")
    d.text((165, 440), title[1], font=font("archivo", 92), fill=INK, anchor="lm")
    d.text((W - 165, 220), hook, font=font("poppins_m", 36), fill=accent, anchor="rm")
    OPT_X = [W / 2 + (i - 1.5) * 200 for i in range(4)]
    T_OPT = T_TILE0 + 9 * TILE_DT + 0.2
    T_CD0 = T_OPT + 0.6
    T_CD1 = T_CD0 + T_CD
    TOTAL = T_CD1 + 2.6
    acc = [v / 255 for v in accent]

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
                c.set_source_rgb(*acc)
                c.rectangle(GX0 + 2 * CELL + 10, GY0 + 2 * CELL + 10, CELL - 20, CELL - 20); c.fill()
            else:
                c.save(); c.translate(cx, cy); c.scale(sc, sc); c.translate(-cx, -cy)
                draw_fn(c, cx, cy, tiles[k], CELL)
                c.restore()
        if t > T_OPT:
            p = ease_out_back((t - T_OPT) / 0.35)
            for i, o in enumerate(opts):
                x = OPT_X[i]
                y = OPT_Y + (1 - p) * 120
                c.set_source_rgb(*[v / 255 for v in INK]); c.set_line_width(3)
                c.rectangle(x - OPT_S / 2, y - OPT_S / 2, OPT_S, OPT_S); c.stroke()
                draw_fn(c, x, y, o, OPT_S)
        return s2pil(s)

    enc = Encoder(out)
    full = None
    for f in range(int(TOTAL * FPS)):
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
            dd.rectangle((GX0, GY0 - 40, GX0 + 3 * CELL * rem / T_CD, GY0 - 32), fill=accent if rem <= 5 else INK)
            dd.text((W / 2, 1710), f"{int(math.ceil(rem))}s · pause if you need more time", font=font("poppins_m", 36),
                    fill=(90, 90, 95), anchor="mm")
        elif t >= T_CD1:
            sc = ease_out_back((t - T_CD1) / 0.3)
            if sc > 0.02:
                dd.rectangle((W / 2 - 400 * sc, 1720 - 56 * sc, W / 2 + 400 * sc, 1720 + 56 * sc), fill=accent)
                dd.text((W / 2, 1720), "comment A, B, C or D", font=font("poppins_b", max(6, int(52 * sc))),
                        fill=(255, 255, 255), anchor="mm")
        enc.write(img)

    mix = Mix(TOTAL, seed=seed)
    r = mix.rng

    def marimba(fq, g=0.3):
        t2 = tt(0.6)
        y = (np.sin(2 * np.pi * fq * t2) * np.exp(-t2 / 0.18) + 0.35 * np.sin(2 * np.pi * fq * 4 * t2) * np.exp(-t2 / 0.03))
        return y * np.minimum(1, t2 / 0.002) * g

    sc_ = [0, 2, 4, 7, 9, 12, 14, 16, 19]
    for k in range(9):
        mix.add(marimba(midi(key + sc_[k]), 0.28), T_TILE0 + k * TILE_DT, pan=-0.4 + 0.1 * k)
    for i in range(4):
        mix.add(marimba(midi(key + [12, 16, 19, 24][i]), 0.22), T_OPT + i * 0.07)
    chords = [(0, 7, 11, 16), (-3, 4, 7, 12), (-7, 0, 4, 9), (-5, 2, 7, 11)]
    t = T_CD0
    i = 0
    while t < T_CD1 - 0.5:
        dur = min(3.0, T_CD1 - t)
        ch = [key - 12 + x for x in chords[i % 4]]
        mix.add(pad_note([midi(x) for x in ch], dur, 0.12, 1100), t)
        for k in range(6):
            ts = t + k * 0.5
            if ts < T_CD1:
                mix.add(marimba(midi(ch[[0, 2, 1, 3, 2, 1][k]] + 24), 0.07), ts, pan=0.3 if k % 2 else -0.3)
        t += 3.0
        i += 1
    for s_ in range(int(T_CD)):
        mix.add(sfx_tick(r, 2000, 0.25), T_CD0 + s_)
        if T_CD - s_ <= 5:
            mix.add(sfx_beep(880, 0.1, 0.25), T_CD0 + s_)
    mix.add(sfx_ding(midi(key + 24), 0.45), T_CD1)
    mix.add(sfx_ding(midi(key + 31), 0.3), T_CD1 + 0.15)
    wav = out.replace(".mp4", ".wav")
    mix.save(wav)
    enc.finish(wav)
    import os
    os.remove(wav)
    return answer, TOTAL
