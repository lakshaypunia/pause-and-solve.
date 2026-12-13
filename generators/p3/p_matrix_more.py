from psroot import ROOT
import math
import sys
import numpy as np
from common import *
from matrix_engine import render, INK

ink = tuple(v / 255 for v in INK)
OUTDIR = ROOT + "/p3/out2/"


# ---------- No. 14: rotation + counting ----------
def draw_arrow_tile(c, cx, cy, spec, size):
    ang, dots = spec
    k = size / 250
    R = 62 * k
    oy = cy - 22 * k
    c.set_source_rgb(*ink)
    c.set_line_width(4 * k)
    c.new_sub_path(); c.arc(cx, oy, R, 0, 2 * math.pi); c.stroke()
    a = math.radians(ang - 90)  # 0 = up, clockwise
    ex, ey = cx + math.cos(a) * R * 0.78, oy + math.sin(a) * R * 0.78
    c.set_line_width(7 * k)
    c.move_to(cx, oy); c.line_to(ex, ey); c.stroke()
    hl = 20 * k
    for s in (-1, 1):
        b = a + math.pi + s * 0.5
        c.move_to(ex, ey); c.line_to(ex + math.cos(b) * hl, ey + math.sin(b) * hl)
    c.stroke()
    c.new_sub_path(); c.arc(cx, oy, 6 * k, 0, 2 * math.pi); c.fill()
    sp = 24 * k
    x0 = cx - (dots - 1) * sp / 2
    for i in range(dots):
        c.new_sub_path(); c.arc(x0 + i * sp, cy + 82 * k, 7.5 * k, 0, 2 * math.pi); c.fill()


def puzzle14():
    tiles = [((90 * c_ + 45 * r_) % 360, r_ + c_ + 1) for r_ in range(3) for c_ in range(3)]
    ans = tiles[8]
    opts = [(225, 5), ans, (90, 5), (270, 4)]
    return render(14, (43, 89, 195), tiles, opts, ans, draw_arrow_tile, OUTDIR + "Puzzle 14 - IQ rotation.mp4",
                  seed=1414, key=57)


# ---------- No. 15: overlay, lines that appear twice cancel ----------
SEGS = ["top", "bottom", "left", "right", "d1", "d2", "h", "v"]


def seg_pts(name, cx, cy, h):
    return {
        "top": ((cx - h, cy - h), (cx + h, cy - h)), "bottom": ((cx - h, cy + h), (cx + h, cy + h)),
        "left": ((cx - h, cy - h), (cx - h, cy + h)), "right": ((cx + h, cy - h), (cx + h, cy + h)),
        "d1": ((cx - h, cy - h), (cx + h, cy + h)), "d2": ((cx + h, cy - h), (cx - h, cy + h)),
        "h": ((cx - h, cy), (cx + h, cy)), "v": ((cx, cy - h), (cx, cy + h)),
    }[name]


def draw_lines_tile(c, cx, cy, spec, size):
    k = size / 250
    h = 70 * k
    # faint guide dots at the 9 anchor points
    c.set_source_rgba(*ink, 0.25)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            c.new_sub_path(); c.arc(cx + dx * h, cy + dy * h, 4 * k, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*ink)
    c.set_line_width(8 * k)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sname in SEGS:
        if sname in spec:
            (a, b) = seg_pts(sname, cx, cy, h)
            c.move_to(*a); c.line_to(*b); c.stroke()


def puzzle15():
    rng = np.random.default_rng(1515)
    while True:
        rows = []
        ok = True
        for _ in range(3):
            A = frozenset(rng.choice(SEGS, int(rng.integers(3, 5)), replace=False))
            B = frozenset(rng.choice(SEGS, int(rng.integers(3, 5)), replace=False))
            C = A ^ B
            if len(A & B) < 1 or len(C) < 2:
                ok = False
            rows.append((A, B, C))
        if not ok:
            continue
        A, B, C = rows[2]
        union, inter = A | B, A & B
        extra = set(C)
        flip = [s for s in SEGS if s not in C][0]
        extra ^= {flip}
        opts = [frozenset(union), frozenset(C), frozenset(inter), frozenset(extra)]
        if len(set(opts)) == 4 and len(inter) >= 1:
            break
    tiles = [x for row in rows for x in row]
    order = [2, 0, 3, 1]
    opts = [opts[i] for i in order]
    return render(15, (240, 120, 30), tiles, opts, frozenset(C), draw_lines_tile,
                  OUTDIR + "Puzzle 15 - IQ overlay.mp4", seed=1515, key=62)


# ---------- No. 16: add the dots ----------
SHAPES = ["circle", "square", "triangle"]
LAYOUT = {
    1: [(0, 0)], 2: [(-1, 0), (1, 0)], 3: [(-1, 0), (0, 0), (1, 0)],
    4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
    6: [(-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)],
    7: [(-1, -1), (0, -1), (1, -1), (0, 0), (-1, 1), (0, 1), (1, 1)],
    8: [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],
}


def draw_dots_tile(c, cx, cy, spec, size):
    shape, n = spec
    k = size / 250
    R = 84 * k
    c.set_source_rgb(*ink)
    c.set_line_width(5 * k)
    if shape == "circle":
        c.new_sub_path(); c.arc(cx, cy, R, 0, 2 * math.pi); c.stroke()
        sp, oy = 28 * k, 0
    elif shape == "square":
        c.rectangle(cx - R * 0.86, cy - R * 0.86, R * 1.72, R * 1.72); c.stroke()
        sp, oy = 30 * k, 0
    else:
        c.move_to(cx, cy - R * 1.02); c.line_to(cx + R * 1.05, cy + R * 0.8); c.line_to(cx - R * 1.05, cy + R * 0.8)
        c.close_path(); c.stroke()
        sp, oy = 20 * k, 26 * k
    for (dx, dy) in LAYOUT[n]:
        c.new_sub_path(); c.arc(cx + dx * sp, cy + oy + dy * sp, 8 * k, 0, 2 * math.pi); c.fill()


def puzzle16():
    shapes = [["circle", "square", "triangle"], ["triangle", "circle", "square"], ["square", "triangle", "circle"]]
    counts = [[1, 4, 5], [3, 2, 5], [2, 4, 6]]
    tiles = [(shapes[r_][c_], counts[r_][c_]) for r_ in range(3) for c_ in range(3)]
    ans = tiles[8]
    # traps: column-looker (5), wrong shape, multiply (2x4=8)
    opts = [("circle", 5), ("triangle", 6), ans, ("circle", 8)]
    return render(16, (30, 150, 90), tiles, opts, ans, draw_dots_tile,
                  OUTDIR + "Puzzle 16 - IQ add the dots.mp4", seed=1616, key=55)


if __name__ == "__main__":
    import os
    os.makedirs(OUTDIR, exist_ok=True)
    which = sys.argv[1:] or ["14", "15", "16"]
    for w in which:
        print(w, {"14": puzzle14, "15": puzzle15, "16": puzzle16}[w]())
