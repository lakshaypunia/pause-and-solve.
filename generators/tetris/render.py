"""Render the jelly Tetris reel from the C simulation."""
from psroot import ROOT
import math
import os
import sys
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, ROOT + "/p3")
from common import *
from pause_kit import HQEncoder, lofi_bed
from hook_kit import emoji_img
import build as B

OUT = ROOT + "/tetris/out/Slime Tetris - will the last block fit.mp4"
WAV = ROOT + "/tetris/out/jelly.wav"
COLS = {"I": (60, 210, 255), "O": (255, 214, 50), "T": (176, 92, 255), "S": (80, 220, 120), "Z": (255, 76, 96),
        "J": (70, 120, 255), "L": (255, 146, 44)}
WELL_TOP = B.FLOOR - B.ROWS * B.CELL
KS = B.CELL / 100.0


def shade(col, k):
    return tuple(max(0, min(255, int(c * k))) for c in col)


def boundary_loop(cells, rows=B.ROWS):
    """Ordered boundary particle indices for a piece (particles laid out per cell, a-major, b-minor)."""
    n = B.SUBN
    occ = {}
    for ci, (cx, cy) in enumerate(cells):
        for a in range(n):
            for b in range(n):
                i, j = cx * n + a, (rows - 1 - cy) * n + b
                occ[(i, j)] = ci * n * n + a * n + b
    edges = {}
    for (i, j), pidx in occ.items():
        if (i, j - 1) not in occ:
            edges[(i, j)] = ((i + 1, j), pidx)
        if (i + 1, j) not in occ:
            edges[(i + 1, j)] = ((i + 1, j + 1), pidx)
        if (i, j + 1) not in occ:
            edges[(i + 1, j + 1)] = ((i, j + 1), pidx)
        if (i - 1, j) not in occ:
            edges[(i, j + 1)] = ((i, j), pidx)
    start = next(iter(edges))
    cur, loop = start, []
    while True:
        nxt, pidx = edges[cur]
        if not loop or loop[-1] != pidx:
            loop.append(pidx)
        cur = nxt
        if cur == start:
            break
    if loop[0] == loop[-1]:
        loop.pop()
    return loop


def smooth_path(c, pts):
    n = len(pts)
    c.move_to(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        c.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    c.close_path()


def background():
    s, c = surf()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.07, 0.05, 0.16); g.add_color_stop_rgb(1, 0.03, 0.03, 0.08)
    c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    c.set_line_width(1.5)
    for x in range(0, W, 60):
        c.move_to(x, 0); c.line_to(x, H)
    for y in range(0, H, 60):
        c.move_to(0, y); c.line_to(W, y)
    c.set_source_rgba(1, 1, 1, 0.035); c.stroke()
    # well
    c.rectangle(B.WX0, WELL_TOP, B.WX1 - B.WX0, B.FLOOR - WELL_TOP)
    c.set_source_rgba(1, 1, 1, 0.04); c.fill()
    c.set_line_width(1)
    for k in range(1, B.COLS):
        c.move_to(B.WX0 + k * B.CELL, WELL_TOP); c.line_to(B.WX0 + k * B.CELL, B.FLOOR)
    for k in range(1, B.ROWS):
        c.move_to(B.WX0, WELL_TOP + k * B.CELL); c.line_to(B.WX1, WELL_TOP + k * B.CELL)
    c.set_source_rgba(1, 1, 1, 0.06); c.stroke()
    lay = s2pil(s)
    s2, c2 = surf()
    c2.set_line_width(10); c2.set_line_cap(cairo.LINE_CAP_ROUND)
    c2.move_to(B.WX0 - 8, WELL_TOP - 40); c2.line_to(B.WX0 - 8, B.FLOOR + 8); c2.line_to(B.WX1 + 8, B.FLOOR + 8); c2.line_to(B.WX1 + 8, WELL_TOP - 40)
    c2.set_source_rgb(0.55, 0.45, 1.0); c2.stroke()
    glow_l = glow(s2pil(s2), 16, 1.4)
    lay.alpha_composite(glow_l)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((W / 2 - 170, 70, W / 2 + 170, 126), 28, fill=(140, 110, 255))
    d.text((W / 2, 99), "SLIME TETRIS", font=font("archivo", 36), fill=(255, 255, 255), anchor="mm")
    f = font("archivo", 76)
    t1, t2 = "Will the last block", "FIT?"
    d.text((W / 2, 180), t1, font=f, fill=(255, 255, 255), anchor="mm")
    em = emoji_img("😳", 80)
    w2 = text_w(d, t2, font("archivo", 92))
    x0 = W / 2 - (w2 + 20 + em.width) / 2
    d.text((x0, 268), t2, font=font("archivo", 92), fill=(255, 214, 50), anchor="lm")
    lay.alpha_composite(em, (int(x0 + w2 + 20), int(268 - em.height / 2)))
    d.text((W / 2, 1620), "watch till the end", font=font("poppins_b", 36), fill=(180, 170, 230), anchor="mm")
    return lay


def main():
    os.makedirs(ROOT + "/tetris/out", exist_ok=True)
    bodies, data, ev, frames = B.build()
    loops = [boundary_loop(b["cells"]) for b in bodies]
    offs = np.cumsum([0] + [len(b["rest"]) for b in bodies])
    rng = np.random.default_rng(31)
    blink_phase = rng.uniform(0, 3, len(bodies))
    bubbles = [rng.choice(len(b["rest"]), 4, replace=False) for b in bodies]
    land = {i: ev[i][0] if i in ev else b["land"] for i, b in enumerate(bodies)}
    t_last = max(land.values())
    bg = background()
    enc = HQEncoder(OUT)
    n9 = B.SUBN * B.SUBN
    for f in range(frames):
        t = f / FPS
        s, c = surf()
        for bi, b in enumerate(bodies):
            if t < b["t"]:
                continue
            P = data[f, offs[bi]:offs[bi + 1]]
            col = COLS[b["kind"]]
            pts = [tuple(P[k]) for k in loops[bi]]
            # dark rim
            smooth_path(c, pts)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.set_line_width(2 * B.R + 8)
            rgb = [v / 255 for v in shade(col, 0.45)]
            c.set_source_rgb(*rgb); c.stroke()
            # slime drips while it is moving
            if f > 0 and t < land[bi] + 0.4:
                V = (P - data[f - 1, offs[bi]:offs[bi + 1]]) * FPS
                spd = float(np.hypot(*V.mean(0)))
                low = np.argsort(P[:, 1])[-3:]
                for q, k_ in enumerate(low[::-1][:2]):
                    x_, y_ = P[k_]
                    ln = (10 + 0.05 * spd) * (1.0 if q == 0 else 0.6) * KS
                    if t > land[bi]:
                        ln *= max(0.0, 1 - (t - land[bi]) / 0.4)
                    if ln > 3:
                        c.move_to(x_ - 9, y_ + B.R - 4)
                        c.curve_to(x_ - 7, y_ + B.R + ln * 0.6, x_ - 4, y_ + B.R + ln, x_, y_ + B.R + ln)
                        c.curve_to(x_ + 4, y_ + B.R + ln, x_ + 7, y_ + B.R + ln * 0.6, x_ + 9, y_ + B.R - 4)
                        c.close_path(); c.set_source_rgb(*[v / 255 for v in shade(col, 0.95)]); c.fill()
            # translucent slime body
            ys = P[:, 1]
            gr = cairo.LinearGradient(0, ys.min() - B.R, 0, ys.max() + B.R)
            gr.add_color_stop_rgba(0, *[v / 255 for v in shade(col, 1.25)], 0.93)
            gr.add_color_stop_rgba(1, *[v / 255 for v in shade(col, 0.72)], 0.95)
            smooth_path(c, pts)
            c.set_source(gr); c.fill_preserve()
            c.set_line_width(2 * B.R); c.stroke()
            # bubbles suspended in the slime
            for k_ in bubbles[bi]:
                x_, y_ = P[k_]
                c.new_sub_path(); c.arc(x_, y_, 7 * KS, 0, 2 * math.pi)
                c.set_line_width(2.5); c.set_source_rgba(1, 1, 1, 0.45); c.stroke()
                c.new_sub_path(); c.arc(x_ - 2, y_ - 2, 2.2, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
            # inner jelly glow
            com = P.mean(0)
            inner = [(com[0] + (x - com[0]) * 0.72, com[1] + (y - com[1]) * 0.72 - 4) for (x, y) in pts]
            smooth_path(c, inner)
            c.set_line_width(10); c.set_source_rgba(1, 1, 1, 0.16); c.stroke()
            # glossy wet shine
            for ci in range(4):
                tl = P[ci * n9 + 0]
                c.save(); c.translate(tl[0] + 4, tl[1] + 2); c.rotate(-0.55); c.scale(20 * KS, 8 * KS)
                c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
                c.set_source_rgba(1, 1, 1, 0.6); c.fill()
                c.new_sub_path(); c.arc(tl[0] + 22 * KS, tl[1] - 2, 3.5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
            # face on the top-most cell
            top_ci = min(range(4), key=lambda ci: P[ci * n9 + 4][1])
            cc = P[top_ci * n9 + 4]
            sx = (P[top_ci * n9 + 7][0] - P[top_ci * n9 + 1][0]) / (2 * B.S)
            sy = (P[top_ci * n9 + 5][1] - P[top_ci * n9 + 3][1]) / (2 * B.S)
            since = t - land[bi]
            squish = 0 <= since < 0.28
            blink = ((t + blink_phase[bi]) % 3.1) < 0.12
            for ex in (-17 * KS, 17 * KS):
                x_, y_ = cc[0] + ex * sx, cc[1] - 6 * KS * sy
                if squish or blink:
                    c.set_line_width(4.5); c.set_source_rgb(0.12, 0.08, 0.14)
                    if squish:
                        c.move_to(x_ - 8, y_ - 5); c.line_to(x_ + (3 if ex < 0 else -3), y_); c.line_to(x_ - 8, y_ + 5)
                        if ex > 0:
                            c.new_path(); c.move_to(x_ + 8, y_ - 5); c.line_to(x_ - 3, y_); c.line_to(x_ + 8, y_ + 5)
                    else:
                        c.move_to(x_ - 7, y_); c.line_to(x_ + 7, y_)
                    c.stroke()
                else:
                    c.save(); c.translate(x_, y_); c.scale(8 * KS * sx, 10 * KS * sy)
                    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
                    c.set_source_rgb(0.12, 0.08, 0.14); c.fill()
                    c.new_sub_path(); c.arc(x_ - 2, y_ - 3, 2.4, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            c.set_line_width(3.5); c.set_source_rgb(0.12, 0.08, 0.14)
            if squish:
                c.new_sub_path(); c.arc(cc[0], cc[1] + 12 * sy, 6, 0, 2 * math.pi); c.fill()
            else:
                c.new_sub_path(); c.arc(cc[0], cc[1] + 6 * sy, 7, 0.3, math.pi - 0.3); c.stroke()
            for ex in (-30 * KS, 30 * KS):
                c.new_sub_path(); c.arc(cc[0] + ex * sx, cc[1] + 6 * sy, 6, 0, 2 * math.pi)
                c.set_source_rgba(1, 0.45, 0.55, 0.45); c.fill()
        img = bg.copy()
        img.alpha_composite(s2pil(s))
        # finale: full-row glow sweep + PERFECT FIT
        k = t - (t_last + 0.35)
        if k > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            for row in range(B.ROWS):
                tr = k - row * 0.06
                if 0 < tr < 0.5:
                    y0 = B.FLOOR - (row + 1) * B.CELL
                    a = int(150 * math.sin(math.pi * tr / 0.5))
                    ld.rectangle((B.WX0, y0, B.WX1, y0 + B.CELL), fill=(255, 255, 255, a))
            img.alpha_composite(lay)
            sc = ease_out_back((k - 0.3) / 0.35)
            if sc > 0.02:
                tl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(tl).text((W / 2, 980), "PERFECT FIT!", font=font("archivo", max(8, int(112 * sc))),
                                        fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(140, 80, 255))
                img.alpha_composite(glow(tl, 14, 1.2))
        enc.write(img)

    # ---------------- audio ----------------
    total = frames / FPS
    mix = Mix(total, seed=9)
    r = mix.rng
    lofi_bed(mix, total, bpm=100, root=50, gain=0.8)
    mix.add(sfx_whoosh(r, 0.3, 400, 5000, 0.35), 0.0)
    for bi, b in enumerate(bodies):
        mix.add(sfx_pop(r, 380, 0.25), b["t"])
        tl = land[bi]
        tq = tt(0.32)
        f0 = 320 * (1 + 0.15 * r.uniform(-1, 1))
        fr_ = f0 * np.exp(-tq / 0.08) + 90
        bloop = np.sin(2 * np.pi * np.cumsum(fr_) / SR) * np.exp(-tq / 0.09)
        am = (0.5 + 0.5 * np.sin(2 * np.pi * 38 * tq)) ** 2
        wet = bp(r.standard_normal(len(tq)), 400, 3200) * np.exp(-tq / 0.07) * am * 0.9
        mix.add((bloop + wet) * 0.55, tl, pan=(bodies[bi]["target"][0] - W / 2) / W)
        t2 = tt(0.25)
        wob = np.sin(2 * np.pi * (180 + 40 * np.sin(2 * np.pi * 14 * t2)) * t2) * np.exp(-t2 / 0.1)
        mix.add(wob * 0.18, tl + 0.05)
    tf = t_last + 0.35
    for k_, fq in enumerate((1046.5, 1318.5, 1568, 2093)):
        mix.add(sfx_ding(fq, 0.3, 1.0), tf + 0.3 + k_ * 0.07)
    mix.save(WAV)
    enc.finish(WAV)
    return frames / FPS


if __name__ == "__main__":
    print("duration", main())
