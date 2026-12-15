"""New characters, objects and sounds for the 'knock it off the table' pause reels."""
import math
import cairo
import numpy as np
from common import *
from pause_kit import soft_shadow

CREAM = (252, 236, 210)
DARK = (40, 28, 30)
PINK = (245, 150, 160)


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def _fo(c, col, outl, lw=5):
    rgb(c, col); c.fill_preserve(); rgb(c, outl); c.set_line_width(lw); c.stroke()


def _grad_fill(c, x0, x1, col_a, col_b, outl, lw=5):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgb(0, *[v / 255 for v in col_b]); g.add_color_stop_rgb(0.6, *[v / 255 for v in col_a])
    g.add_color_stop_rgb(1, *[v / 255 for v in col_b])
    c.set_source(g); c.fill_preserve(); rgb(c, outl); c.set_line_width(lw); c.stroke()


def _eyes(c, ex, mood, t, r=(14, 17), pupil=DARK, shine=(255, 255, 255), lw=7):
    blink = mood == "normal" and ((t + 1.0) % 2.4) < 0.11
    if mood == "happy" or blink:
        rgb(c, pupil); c.set_line_width(lw)
        for (px, py) in ex:
            if blink:
                c.move_to(px - 13, py); c.line_to(px + 13, py); c.stroke()
            else:
                c.move_to(px - 13, py + 6); c.line_to(px, py - 8); c.line_to(px + 13, py + 6); c.stroke()
    else:
        look = 7 if mood == "watch" else 3
        for (px, py) in ex:
            sc = 1.15 if mood == "watch" else 1.0
            ell(c, px, py, r[0] * sc, r[1] * sc); rgb(c, pupil); c.fill()
            ell(c, px + look - 4, py - 6 + (5 if mood == "watch" else 0), 5, 5); rgb(c, shine); c.fill()
            ell(c, px - 4, py + 7, 2.3, 2.3); rgb(c, shine, 0.8); c.fill()


def _arm(c, x, y, paw, arm_col, tip_col, outl):
    ax0, ay0 = x + 40, y - 70
    ax1 = ax0 + 40 + 150 * paw
    ay1 = y - 40 - 10 * paw
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, col in ((42, outl), (32, arm_col)):
        c.set_line_width(lw); rgb(c, col); c.move_to(ax0, ay0); c.line_to(ax1, ay1); c.stroke()
    ell(c, ax1 + 6, ay1, 23, 18); _fo(c, tip_col, outl, 4)


def _breathe(c, x, y, t, paw=0):
    soft_shadow(c, x, y + 4, 120, 14, 0.55)
    br = 1 + 0.018 * math.sin(t * 3.2)
    lean = paw["lean"] if paw else 0.0
    c.save(); c.translate(x, y); c.rotate(lean); c.scale(1, br); c.translate(-x, -y)


def lerp(a, b, p):
    return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)


def qbez(a, ctl, b, p):
    return lerp(lerp(a, ctl, p), lerp(ctl, b, p), p)


def paw_state(t, dr, cat_x, table_y, table_x1, W, H):
    """Keyframed swipe: wind-up -> arc strike -> push -> follow-through -> settle."""
    R = (cat_x + 58, table_y - 16)
    U = (cat_x + 96, table_y - 172)
    cy = table_y - min(H * 0.45, 58)
    mug_start = table_x1 - W / 2 - 8
    C0 = (mug_start - W / 2 - 2, cy)
    C1 = (table_x1 + 0.2 * W - W / 2 - 2, cy)
    F = (C1[0] + 24, C1[1] + 16)
    sw, lv = dr["swipe"], dr["leave"]
    t0 = max(dr["appear"] + 0.04, sw - 0.17)
    t1, t2, t3, t4, t5 = sw, sw + 0.06, lv, lv + 0.05, lv + 0.30

    def at(q):
        if q < t0 or q >= t5:
            return None
        if q < t1:
            p = ease((q - t0) / (t1 - t0))
            return qbez(R, (R[0] - 10, U[1] + 20), U, p), -0.06 * p
        if q < t2:
            p = ((q - t1) / (t2 - t1)) ** 1.6
            return qbez(U, (C0[0] - 6, U[1] + 10), C0, p), -0.06 + 0.14 * p
        if q < t3:
            p = ease((q - t2) / (t3 - t2))
            return lerp(C0, C1, p), 0.08
        if q < t4:
            p = ease((q - t3) / (t4 - t3))
            return lerp(C1, F, p), 0.08
        p = ease((q - t4) / (t5 - t4))
        return qbez(F, (F[0] - 30, R[1] - 70), R, p), 0.08 * (1 - p)

    cur = at(t)
    if cur is None:
        return 0
    trail = []
    if t1 <= t < t3 + 0.02:
        for k in (1, 2, 3):
            pr = at(t - k * 0.011)
            if pr is not None:
                trail.append(pr[0])
    return {"P": cur[0], "lean": cur[1], "trail": trail}


def _arm_ik(c, x, y, paw, arm_col, tip_col, outl, bean_col=(236, 120, 140)):
    lean = paw["lean"]
    ca, sa = math.cos(-lean), math.sin(-lean)

    def loc(P):
        dx, dy = P[0] - x, P[1] - y
        return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)

    S = (x + 40, y - 82)
    P = loc(paw["P"])
    dx, dy = P[0] - S[0], P[1] - S[1]
    d = max(math.hypot(dx, dy), 1.0)
    a = math.atan2(dy, dx)
    bend = 0.32 if d < 150 else 0.32 * max(0.25, (210 - d) / 60)
    L = d / 2 / math.cos(bend)
    E = (S[0] + L * math.cos(a - bend), S[1] + L * math.sin(a - bend))
    ang = math.atan2(P[1] - E[1], P[0] - E[0])
    for i, Tp in enumerate(paw["trail"]):
        q = loc(Tp)
        ell(c, q[0], q[1], 26, 20); rgb(c, arm_col, 0.22 - 0.06 * i); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, col in ((40, outl), (30, arm_col)):
        c.set_line_width(lw); rgb(c, col)
        c.move_to(*S); c.curve_to(S[0] + (E[0] - S[0]) * 0.9, S[1] + (E[1] - S[1]) * 0.9,
                                  P[0] + (E[0] - P[0]) * 0.9, P[1] + (E[1] - P[1]) * 0.9, *P); c.stroke()
    ux, uy = math.cos(ang), math.sin(ang)
    ell(c, P[0] + ux * 6, P[1] + uy * 6, 25, 20, ang); _fo(c, tip_col, outl, 4)
    for k in (-1, 0, 1):
        bx = P[0] + ux * 16 - uy * k * 9
        by = P[1] + uy * 16 + ux * k * 9
        c.new_sub_path(); c.arc(bx, by, 4.2, 0, 2 * math.pi); rgb(c, bean_col); c.fill()
    c.new_sub_path(); c.arc(P[0] + ux * 2, P[1] + uy * 2, 7, 0, 2 * math.pi); rgb(c, bean_col); c.fill()


# ---------------- characters ----------------
def draw_hamster(c, x, y, mood, paw, t=0.0):
    FUR, FUR_D, OUTL = (240, 180, 108), (205, 140, 74), (96, 56, 30)
    _breathe(c, x, y, t, paw)
    ell(c, x, y - 92, 98, 94); _grad_fill(c, x - 100, x + 100, FUR, FUR_D, OUTL)
    ell(c, x + 16, y - 70, 58, 62); rgb(c, CREAM); c.fill()
    for fx in (-36, 32):
        ell(c, x + fx, y - 6, 26, 12); _fo(c, PINK, OUTL, 4)
    if paw:
        _arm_ik(c, x, y, paw, FUR, PINK, OUTL, (214, 96, 118))
    else:
        ell(c, x + 44, y - 96, 17, 13); _fo(c, PINK, OUTL, 4)
    ell(c, x - 10, y - 96, 17, 13); _fo(c, PINK, OUTL, 4)
    hx, hy = x + 10, y - 192
    for s_ in (-1, 1):
        ell(c, hx + s_ * 56, hy - 54, 27, 25); _fo(c, FUR, OUTL)
        ell(c, hx + s_ * 56, hy - 52, 15, 14); rgb(c, PINK); c.fill()
    ell(c, hx, hy, 86, 72); _grad_fill(c, hx - 90, hx + 90, FUR, FUR_D, OUTL)
    for s_ in (-1, 1):  # puffy cheeks
        ell(c, hx + 6 + s_ * 52, hy + 26, 34, 28); rgb(c, CREAM); c.fill()
        ell(c, hx + 6 + s_ * 52, hy + 20, 13, 8); rgb(c, PINK, 0.6); c.fill()
    ell(c, hx + 6, hy + 22, 28, 22); rgb(c, CREAM); c.fill()
    rgb(c, FUR_D); c.set_line_width(7)
    c.move_to(hx + 6, hy - 70); c.line_to(hx + 6, hy - 44); c.stroke()
    _eyes(c, ((hx - 24, hy - 6), (hx + 36, hy - 6)), mood, t, r=(11, 13))
    ell(c, hx + 6, hy + 10, 8, 6); rgb(c, PINK); c.fill()
    rgb(c, DARK); c.set_line_width(3.5)
    if mood == "happy":
        c.move_to(hx - 8, hy + 22); c.curve_to(hx, hy + 38, hx + 12, hy + 38, hx + 20, hy + 22); c.stroke()
    elif mood == "watch":
        ell(c, hx + 6, hy + 28, 6, 8); rgb(c, DARK); c.fill()
    else:
        c.move_to(hx - 6, hy + 22); c.curve_to(hx - 2, hy + 28, hx + 4, hy + 28, hx + 6, hy + 18); c.stroke()
        c.move_to(hx + 6, hy + 18); c.curve_to(hx + 8, hy + 28, hx + 14, hy + 28, hx + 18, hy + 22); c.stroke()
    c.set_line_width(2); rgb(c, (255, 245, 230), 0.85)
    for s_, bx in ((-1, hx - 26), (1, hx + 38)):
        for dy in (-5, 5):
            c.move_to(bx, hy + 14); c.line_to(bx + s_ * 38, hy + 10 + dy * 2); c.stroke()
    c.restore()


def draw_puppy(c, x, y, mood, paw, t=0.0):
    FUR, FUR_D, EAR, OUTL = (226, 176, 116), (196, 140, 86), (128, 82, 52), (80, 48, 28)
    wag = math.sin(t * (14 if mood == "happy" else 6)) * 0.5
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, col in ((28, OUTL), (18, FUR_D)):
        c.set_line_width(lw); rgb(c, col)
        c.move_to(x - 72, y - 30); c.curve_to(x - 120, y - 40, x - 130 + 30 * wag, y - 90, x - 115 + 40 * wag, y - 120); c.stroke()
    _breathe(c, x, y, t, paw)
    ell(c, x, y - 85, 88, 92); _grad_fill(c, x - 90, x + 90, FUR, FUR_D, OUTL)
    ell(c, x + 18, y - 72, 48, 60); rgb(c, CREAM); c.fill()
    ell(c, x - 30, y - 6, 32, 15); _fo(c, CREAM, OUTL, 4)
    if paw:
        _arm_ik(c, x, y, paw, FUR, CREAM, OUTL)
    else:
        ell(c, x + 50, y - 10, 26, 16); _fo(c, CREAM, OUTL, 4)
    ell(c, x + 4, y - 10, 26, 16); _fo(c, CREAM, OUTL, 4)
    hx, hy = x + 10, y - 200
    ell(c, hx, hy, 84, 72); _grad_fill(c, hx - 90, hx + 90, FUR, FUR_D, OUTL)
    ell(c, hx + 40, hy - 10, 26, 24); rgb(c, EAR, 0.55); c.fill()   # eye patch
    for s_ in (-1, 1):  # floppy ears
        flop = 0.06 * math.sin(t * 5 + s_)
        ell(c, hx + s_ * 80, hy + 4, 26, 58, s_ * (0.28 + flop)); _fo(c, EAR, OUTL)
    ell(c, hx + 8, hy + 30, 42, 28); rgb(c, CREAM); c.fill()
    _eyes(c, ((hx - 28, hy - 8), (hx + 40, hy - 8)), mood, t, r=(13, 16))
    ell(c, hx + 8, hy + 16, 14, 10); rgb(c, DARK); c.fill()
    ell(c, hx + 4, hy + 12, 4, 3); rgb(c, (255, 255, 255), 0.7); c.fill()
    rgb(c, DARK); c.set_line_width(4)
    if mood == "happy":
        c.move_to(hx - 10, hy + 32); c.curve_to(hx, hy + 50, hx + 18, hy + 50, hx + 28, hy + 32); c.close_path()
        rgb(c, (120, 40, 50)); c.fill()
        ell(c, hx + 9, hy + 45, 10, 9); rgb(c, (240, 110, 130)); c.fill()
    elif mood == "watch":
        ell(c, hx + 8, hy + 38, 7, 9); rgb(c, DARK); c.fill()
    else:
        c.move_to(hx + 8, hy + 26); c.curve_to(hx + 4, hy + 36, hx - 4, hy + 36, hx - 8, hy + 32); c.stroke()
        c.move_to(hx + 8, hy + 26); c.curve_to(hx + 12, hy + 36, hx + 20, hy + 36, hx + 24, hy + 32); c.stroke()
    c.restore()


def draw_panda(c, x, y, mood, paw, t=0.0):
    WHITE, BLACK, OUTL = (246, 246, 242), (46, 46, 54), (30, 30, 36)
    _breathe(c, x, y, t, paw)
    ell(c, x, y - 85, 90, 92); _grad_fill(c, x - 90, x + 90, WHITE, (220, 222, 226), OUTL)
    # shoulder band
    c.save(); ell(c, x, y - 85, 90, 92); c.clip()
    c.rectangle(x - 100, y - 170, 200, 46); rgb(c, BLACK); c.fill(); c.restore()
    for fx in (-34, 30):
        ell(c, x + fx, y - 8, 30, 16); _fo(c, BLACK, OUTL, 4)
    if paw:
        _arm_ik(c, x, y, paw, BLACK, BLACK, OUTL, (96, 96, 108))
    else:
        ell(c, x + 50, y - 60, 24, 34, -0.3); _fo(c, BLACK, OUTL, 4)
    ell(c, x - 46, y - 60, 24, 34, 0.3); _fo(c, BLACK, OUTL, 4)
    hx, hy = x + 10, y - 200
    for s_ in (-1, 1):
        ell(c, hx + s_ * 60, hy - 52, 28, 27); _fo(c, BLACK, OUTL)
    ell(c, hx, hy, 88, 74); _grad_fill(c, hx - 90, hx + 90, WHITE, (226, 228, 232), OUTL)
    for s_, px in ((-1, hx - 28), (1, hx + 40)):
        ell(c, px, hy - 2, 24, 30, -s_ * 0.55); rgb(c, BLACK); c.fill()
    ell(c, hx - 50, hy + 26, 13, 8); rgb(c, PINK, 0.5); c.fill()
    ell(c, hx + 64, hy + 26, 13, 8); rgb(c, PINK, 0.5); c.fill()
    _eyes(c, ((hx - 26, hy - 2), (hx + 38, hy - 2)), mood, t, r=(8, 10), pupil=(250, 250, 250),
          shine=(46, 46, 54), lw=6)
    ell(c, hx + 6, hy + 22, 12, 8); rgb(c, BLACK); c.fill()
    rgb(c, BLACK); c.set_line_width(4)
    if mood == "happy":
        c.move_to(hx - 8, hy + 34); c.curve_to(hx, hy + 48, hx + 14, hy + 48, hx + 22, hy + 34); c.stroke()
    elif mood == "watch":
        ell(c, hx + 6, hy + 40, 6, 8); c.fill()
    else:
        c.move_to(hx + 6, hy + 30); c.curve_to(hx + 2, hy + 38, hx - 4, hy + 38, hx - 8, hy + 34); c.stroke()
        c.move_to(hx + 6, hy + 30); c.curve_to(hx + 10, hy + 38, hx + 16, hy + 38, hx + 20, hy + 34); c.stroke()
    c.restore()


# ---------------- objects (x,y = bottom centre) ----------------
def make_cupcake(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        bw, tw, ty = w * 0.36, w * 0.5, -h * 0.48
        c.move_to(-bw, 0); c.line_to(bw, 0); c.line_to(tw, ty); c.line_to(-tw, ty); c.close_path()
        c.set_source_rgba(1, 0.50, 0.65, alpha); c.fill_preserve()
        c.save(); c.clip()
        c.set_line_width(5); c.set_source_rgba(1, 1, 1, 0.45 * alpha)
        for i in range(-4, 5):
            c.move_to(i * bw / 4, 0); c.line_to(i * tw / 4, ty); c.stroke()
        c.restore(); c.new_path()
        for cy, rx, ry in ((-0.56, 0.56, 0.15), (-0.70, 0.45, 0.13), (-0.83, 0.30, 0.11)):
            ell(c, 0, cy * h, rx * w, ry * h)
            g = cairo.LinearGradient(0, (cy - ry) * h, 0, (cy + ry) * h)
            g.add_color_stop_rgba(0, 1, 0.97, 0.98, alpha); g.add_color_stop_rgba(1, 1, 0.80, 0.87, alpha)
            c.set_source(g); c.fill()
        r_ = np.random.default_rng(3)
        for _ in range(12):
            sx, sy = r_.uniform(-0.4, 0.4) * w, r_.uniform(-0.86, -0.5) * h
            c.save(); c.translate(sx, sy); c.rotate(r_.uniform(0, 3)); c.rectangle(-5, -1.6, 10, 3.2)
            col = [(0.3, 0.6, 1), (1, 0.8, 0.2), (0.4, 0.85, 0.5), (0.95, 0.3, 0.4)][_ % 4]
            c.set_source_rgba(*col, alpha); c.fill(); c.restore()
        c.new_sub_path(); c.arc(0, -0.97 * h, 0.1 * w, 0, 2 * math.pi); c.set_source_rgba(0.88, 0.10, 0.18, alpha); c.fill()
        c.new_sub_path(); c.arc(-0.03 * w, -1.0 * h, 0.03 * w, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.7 * alpha); c.fill()
        c.set_line_width(3); c.set_source_rgba(0.35, 0.55, 0.2, alpha)
        c.move_to(0, -1.04 * h); c.curve_to(0.02 * w, -1.1 * h, 0.08 * w, -1.13 * h, 0.12 * w, -1.14 * h); c.stroke()
        c.restore()
    return draw


def make_watermelon(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        ell(c, 0, -h * 0.5, w / 2, h / 2)
        g = cairo.RadialGradient(-w * 0.15, -h * 0.7, 4, 0, -h * 0.5, w * 0.6)
        g.add_color_stop_rgba(0, 0.50, 0.82, 0.40, alpha); g.add_color_stop_rgba(1, 0.16, 0.48, 0.18, alpha)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()
        c.set_source_rgba(0.08, 0.30, 0.10, 0.8 * alpha); c.set_line_width(w * 0.07)
        for i in range(-3, 4):
            x0 = i * w * 0.16
            c.move_to(x0, 0)
            for k in range(1, 9):
                c.line_to(x0 + (6 if k % 2 else -6) + i * k * 1.2, -h * k / 8)
            c.stroke()
        hl = cairo.RadialGradient(-w * 0.2, -h * 0.75, 1, -w * 0.2, -h * 0.75, w * 0.3)
        hl.add_color_stop_rgba(0, 1, 1, 1, 0.35 * alpha); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(hl); c.paint()
        c.restore(); c.new_path()
        c.restore()
    return draw


def make_boba(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        bw, tw, ty = w * 0.37, w * 0.5, -h * 0.80
        # straw
        c.save(); c.translate(w * 0.1, ty); c.rotate(0.18)
        c.rectangle(-w * 0.07, -h * 0.30, w * 0.14, h * 0.5); c.set_source_rgba(1, 0.42, 0.62, alpha); c.fill(); c.restore()
        c.move_to(-bw, 0); c.line_to(bw, 0); c.line_to(tw, ty); c.line_to(-tw, ty); c.close_path()
        c.set_source_rgba(0.86, 0.68, 0.50, alpha); c.fill_preserve()
        c.save(); c.clip()
        r_ = np.random.default_rng(5)
        for row in range(3):
            for k in range(6):
                px = (-bw + 10) + k * (2 * bw - 20) / 5 + r_.uniform(-4, 4)
                py = -10 - row * 17 + r_.uniform(-3, 3)
                c.new_sub_path(); c.arc(px, py, 9, 0, 2 * math.pi); c.set_source_rgba(0.16, 0.10, 0.08, alpha); c.fill()
                c.new_sub_path(); c.arc(px - 3, py - 3, 2.5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.5 * alpha); c.fill()
        c.rectangle(-tw, ty, w * 0.16, -ty); c.set_source_rgba(1, 1, 1, 0.22 * alpha); c.fill()
        c.restore(); c.new_path()
        c.move_to(-bw, 0); c.line_to(bw, 0); c.line_to(tw, ty); c.line_to(-tw, ty); c.close_path()
        c.set_line_width(4); c.set_source_rgba(1, 1, 1, 0.65 * alpha); c.stroke()
        ell(c, 0, ty, tw + 5, h * 0.06); c.set_source_rgba(0.97, 0.97, 1, 0.9 * alpha); c.fill()
        c.restore()
    return draw


# ---------------- sounds ----------------
def snd_splat(r):
    n = int(0.6 * SR)
    tq = np.arange(n) / SR
    am = (0.5 + 0.5 * np.sin(2 * np.pi * 34 * tq)) ** 2
    y = bp(r.standard_normal(n), 300, 3000) * np.exp(-tq / 0.09) * am * 1.1
    y += lp(r.standard_normal(n), 300) * np.exp(-tq / 0.05) * 1.0
    k = sfx_kick(0.8)
    y[:min(n, len(k))] += k[:min(n, len(k))]
    for _ in range(10):
        st = int(r.uniform(0.02, 0.35) * SR)
        ln = int(0.05 * SR)
        if st + ln < n:
            tt_ = np.arange(ln) / SR
            fq = r.uniform(500, 1400)
            y[st:st + ln] += np.sin(2 * np.pi * (fq + 4000 * tt_) * tt_) * np.exp(-tt_ / 0.015) * r.uniform(0.1, 0.3)
    return y / np.abs(y).max()


def snd_squeak():
    out = []
    for k, (f0, f1) in enumerate(((2300, 3200), (2600, 3500))):
        d = 0.09
        tq = tt(d)
        f = f0 + (f1 - f0) * tq / d
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d) ** 0.5
        out.append(y); out.append(np.zeros(int(0.04 * SR)))
    return np.concatenate(out) * 0.7


def snd_woof():
    d = 0.24
    tq = tt(d)
    f0 = 300 - 120 * tq / d
    ph = np.cumsum(f0) / SR
    saw = 2 * (ph % 1) - 1
    rr = np.random.default_rng(1)
    y = bp(saw, 400, 900) + bp(saw, 1100, 1700) * 0.6 + bp(rr.standard_normal(len(tq)), 500, 2000) * 0.25
    e = np.minimum(1, tq / 0.015) * np.exp(-tq / 0.09)
    return y / np.abs(y).max() * e


def draw_cat2(c, x, y, mood, paw, t=0.0, fur=((240, 150, 70), (196, 104, 40)), grad=((0.86, 0.52, 0.24), (0.96, 0.62, 0.30), (0.90, 0.55, 0.26)),
              head=((0.99, 0.70, 0.38), (0.90, 0.54, 0.25)), outl=(74, 40, 24)):
    ORANGE, ORANGE_D = fur
    OUTL = outl
    fo = lambda c_, col, lw=5: _fo(c_, col, OUTL, lw)
    sway = 14 * math.sin(t * 2.1)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    _breathe(c, x, y, t, paw)
    for lw, col in ((30, OUTL), (20, ORANGE_D)):
        c.set_line_width(lw); rgb(c, col)
        c.move_to(x - 70, y - 20); c.curve_to(x - 150, y - 30, x - 150 + sway, y - 120, x - 110 + sway * 1.4, y - 155); c.stroke()
    ell(c, x, y - 85, 88, 92)
    g = cairo.LinearGradient(x - 90, 0, x + 90, 0)
    g.add_color_stop_rgb(0, *grad[0]); g.add_color_stop_rgb(0.6, *grad[1]); g.add_color_stop_rgb(1, *grad[2])
    c.set_source(g); c.fill_preserve(); rgb(c, OUTL); c.set_line_width(5); c.stroke()
    ell(c, x + 18, y - 70, 50, 62); rgb(c, CREAM); c.fill()
    rgb(c, ORANGE_D); c.set_line_width(9)
    for yy in (y - 140, y - 115, y - 90):
        c.move_to(x - 82, yy); c.curve_to(x - 70, yy + 6, x - 55, yy + 4, x - 46, yy - 4); c.stroke()
    ell(c, x - 30, y - 6, 34, 16); fo(c, ORANGE, 4)
    if paw:
        _arm_ik(c, x, y, paw, ORANGE, CREAM, OUTL)
    else:
        ell(c, x + 50, y - 10, 26, 16); fo(c, CREAM, 4)
    ell(c, x + 4, y - 10, 26, 16); fo(c, CREAM, 4)
    hx, hy = x + 10, y - 200
    for s_ in (-1, 1):
        c.move_to(hx + s_ * 30, hy - 50); c.line_to(hx + s_ * 66, hy - 108); c.line_to(hx + s_ * 78, hy - 30); c.close_path()
        fo(c, ORANGE)
        c.move_to(hx + s_ * 42, hy - 54); c.line_to(hx + s_ * 63, hy - 90); c.line_to(hx + s_ * 69, hy - 46); c.close_path()
        rgb(c, PINK); c.fill()
    ell(c, hx, hy, 86, 72)
    hg = cairo.RadialGradient(hx - 30, hy - 30, 10, hx, hy, 95)
    hg.add_color_stop_rgb(0, *head[0]); hg.add_color_stop_rgb(1, *head[1])
    c.set_source(hg); c.fill_preserve(); rgb(c, OUTL); c.set_line_width(5); c.stroke()
    rgb(c, ORANGE_D); c.set_line_width(8)
    for dx in (-18, 0, 18):
        c.move_to(hx + dx, hy - 70); c.line_to(hx + dx * 0.8, hy - 46); c.stroke()
    ell(c, hx + 8, hy + 26, 46, 30); rgb(c, CREAM); c.fill()
    ell(c, hx - 48, hy + 18, 13, 8); rgb(c, PINK, 0.55); c.fill()
    ell(c, hx + 62, hy + 18, 13, 8); rgb(c, PINK, 0.55); c.fill()
    _eyes(c, ((hx - 28, hy - 4), (hx + 40, hy - 4)), mood, t, r=(15, 19))
    c.move_to(hx + 6, hy + 14); c.line_to(hx + 18, hy + 14); c.line_to(hx + 12, hy + 22); c.close_path()
    rgb(c, PINK); c.fill()
    rgb(c, DARK); c.set_line_width(4)
    if mood == "happy":
        c.move_to(hx - 6, hy + 30); c.curve_to(hx + 4, hy + 46, hx + 20, hy + 46, hx + 30, hy + 30); c.stroke()
    elif mood == "watch":
        ell(c, hx + 12, hy + 34, 7, 9); rgb(c, DARK); c.fill()
    else:
        c.move_to(hx + 12, hy + 22); c.curve_to(hx + 8, hy + 32, hx, hy + 32, hx - 4, hy + 28); c.stroke()
        c.move_to(hx + 12, hy + 22); c.curve_to(hx + 16, hy + 32, hx + 24, hy + 32, hx + 28, hy + 28); c.stroke()
    c.set_line_width(2.5); rgb(c, (255, 240, 220), 0.85)
    for s_, bx in ((-1, hx - 30), (1, hx + 52)):
        for dy in (-6, 6):
            c.move_to(bx, hy + 24); c.line_to(bx + s_ * 46, hy + 20 + dy * 2); c.stroke()
    c.restore()


def draw_bunny(c, x, y, mood, paw, t=0.0):
    FUR, FUR_D, OUTL = (246, 244, 248), (210, 206, 220), (96, 84, 104)
    _breathe(c, x, y, t, paw)
    ell(c, x - 78, y - 40, 24, 22); _fo(c, (255, 255, 255), OUTL, 4)   # tail
    ell(c, x, y - 85, 90, 92); _grad_fill(c, x - 90, x + 90, FUR, FUR_D, OUTL)
    ell(c, x + 16, y - 70, 48, 58); rgb(c, (255, 250, 252)); c.fill()
    for fx in (-34, 30):
        ell(c, x + fx, y - 6, 34, 14); _fo(c, FUR, OUTL, 4)
    if paw:
        _arm_ik(c, x, y, paw, FUR, FUR, OUTL, (240, 150, 170))
    else:
        ell(c, x + 50, y - 10, 24, 15); _fo(c, FUR, OUTL, 4)
    hx, hy = x + 10, y - 196
    for s_, tilt in ((-1, -0.16), (1, 0.22 + 0.05 * math.sin(t * 4))):
        c.save(); c.translate(hx + s_ * 34, hy - 50); c.rotate(tilt)
        ell(c, 0, -62, 24, 70); _fo(c, FUR, OUTL)
        ell(c, 0, -60, 12, 54); rgb(c, PINK, 0.85); c.fill()
        c.restore()
    ell(c, hx, hy, 84, 72); _grad_fill(c, hx - 90, hx + 90, FUR, FUR_D, OUTL)
    ell(c, hx - 46, hy + 22, 14, 9); rgb(c, PINK, 0.6); c.fill()
    ell(c, hx + 60, hy + 22, 14, 9); rgb(c, PINK, 0.6); c.fill()
    _eyes(c, ((hx - 26, hy - 6), (hx + 40, hy - 6)), mood, t, r=(13, 16))
    ell(c, hx + 7, hy + 14, 9, 7); rgb(c, (240, 120, 140)); c.fill()
    rgb(c, DARK); c.set_line_width(3.5)
    if mood == "happy":
        c.move_to(hx - 8, hy + 26); c.curve_to(hx, hy + 40, hx + 14, hy + 40, hx + 22, hy + 26); c.stroke()
        c.rectangle(hx + 1, hy + 28, 12, 10); rgb(c, (255, 255, 255)); c.fill()
    elif mood == "watch":
        ell(c, hx + 7, hy + 32, 6, 8); rgb(c, DARK); c.fill()
    else:
        c.move_to(hx + 7, hy + 20); c.line_to(hx + 7, hy + 26); c.stroke()
        c.move_to(hx + 7, hy + 26); c.curve_to(hx + 3, hy + 32, hx - 3, hy + 32, hx - 6, hy + 28); c.stroke()
        c.move_to(hx + 7, hy + 26); c.curve_to(hx + 11, hy + 32, hx + 17, hy + 32, hx + 20, hy + 28); c.stroke()
    c.set_line_width(2); rgb(c, (150, 140, 160), 0.7)
    for s_, bx in ((-1, hx - 22), (1, hx + 36)):
        for dy in (-5, 5):
            c.move_to(bx, hy + 18); c.line_to(bx + s_ * 36, hy + 14 + dy * 2); c.stroke()
    c.restore()


def make_egg(W_, H_, light=(1, 1, 0.98), dark=(0.93, 0.86, 0.74)):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        c.save(); c.translate(0, -h * 0.47); c.scale(w / 2, h / 2)
        c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        g = cairo.RadialGradient(-w * 0.15, -h * 0.65, 2, 0, -h * 0.47, h * 0.6)
        g.add_color_stop_rgba(0, *light, alpha); g.add_color_stop_rgba(1, *dark, alpha)
        c.set_source(g); c.fill()
        c.restore()
    return draw


def make_donut(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w = W_
        cx, cy, R_, r_ = 0, -w / 2, w / 2, w * 0.17
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.new_sub_path(); c.arc(cx, cy, R_, 0, 2 * math.pi); c.new_sub_path(); c.arc(cx, cy, r_, 0, 2 * math.pi)
        g = cairo.RadialGradient(cx - w * 0.15, cy - w * 0.15, 3, cx, cy, R_)
        g.add_color_stop_rgba(0, 0.96, 0.78, 0.52, alpha); g.add_color_stop_rgba(1, 0.80, 0.54, 0.28, alpha)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()
        c.move_to(-R_, cy + w * 0.05)
        for k in range(9):
            c.line_to(-R_ + (k + 0.5) * w / 8, cy + w * (0.12 if k % 2 == 0 else 0.03))
        c.line_to(R_, cy + w * 0.05); c.line_to(R_, cy - R_); c.line_to(-R_, cy - R_); c.close_path()
        c.set_source_rgba(1, 0.50, 0.72, alpha); c.fill()
        rr = np.random.default_rng(9)
        for i in range(16):
            ang = rr.uniform(math.pi * 1.05, math.pi * 1.95)
            rad = rr.uniform(r_ + 6, R_ - 6)
            c.save(); c.translate(cx + rad * math.cos(ang), cy + rad * math.sin(ang)); c.rotate(rr.uniform(0, 3))
            c.rectangle(-6, -1.8, 12, 3.6)
            col = [(0.3, 0.6, 1), (1, 0.9, 0.3), (0.4, 0.85, 0.5), (1, 1, 1)][i % 4]
            c.set_source_rgba(*col, alpha); c.fill(); c.restore()
        hl = cairo.RadialGradient(cx - w * 0.2, cy - w * 0.25, 1, cx - w * 0.2, cy - w * 0.25, w * 0.25)
        hl.add_color_stop_rgba(0, 1, 1, 1, 0.45 * alpha); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(hl); c.paint()
        c.restore()
        c.set_fill_rule(cairo.FILL_RULE_WINDING); c.new_path()
        c.restore()
    return draw


def _leaf(c, x, y, ang, ln, alpha, col=(0.30, 0.62, 0.22)):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.move_to(0, 0); c.curve_to(ln * 0.3, -ln * 0.35, ln * 0.75, -ln * 0.3, ln, 0)
    c.curve_to(ln * 0.75, ln * 0.25, ln * 0.3, ln * 0.3, 0, 0); c.close_path()
    c.set_source_rgba(*col, alpha); c.fill()
    c.restore()


def _shine(c, x, y, r, alpha, k=0.5):
    hl = cairo.RadialGradient(x, y, 1, x, y, r)
    hl.add_color_stop_rgba(0, 1, 1, 1, k * alpha); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(hl); c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def make_tomato(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        for dx, rx in ((-0.18, 0.34), (0.18, 0.34), (0, 0.42)):
            ell(c, dx * w, -h * 0.5, rx * w, h * 0.5)
            g = cairo.RadialGradient(-w * 0.15, -h * 0.65, 3, 0, -h * 0.5, w * 0.6)
            g.add_color_stop_rgba(0, 1.0, 0.42, 0.32, alpha); g.add_color_stop_rgba(1, 0.78, 0.08, 0.08, alpha)
            c.set_source(g); c.fill()
        c.set_source_rgba(0.6, 0.05, 0.05, 0.35 * alpha); c.set_line_width(3)
        for dx in (-0.16, 0.16):
            c.move_to(dx * w, -h * 0.95); c.curve_to(dx * w * 1.6, -h * 0.6, dx * w * 1.6, -h * 0.3, dx * w, -h * 0.05); c.stroke()
        _shine(c, -w * 0.2, -h * 0.68, w * 0.16, alpha, 0.7)
        for ang in (0.25, -0.55, -math.pi / 2, -math.pi + 0.55, math.pi - 0.25):
            _leaf(c, 0, -h * 0.96, ang, w * 0.24, alpha)
        c.set_source_rgba(0.24, 0.50, 0.18, alpha); c.set_line_width(5)
        c.move_to(0, -h * 0.97); c.line_to(w * 0.03, -h * 1.12); c.stroke()
        c.restore()
    return draw


def make_pumpkin(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        for dx, rx in ((-0.30, 0.22), (0.30, 0.22), (-0.15, 0.26), (0.15, 0.26), (0, 0.24)):
            ell(c, dx * w, -h * 0.48, rx * w, h * 0.48)
            g = cairo.RadialGradient(dx * w - w * 0.05, -h * 0.65, 2, dx * w, -h * 0.48, w * 0.32)
            g.add_color_stop_rgba(0, 1.0, 0.68, 0.22, alpha); g.add_color_stop_rgba(1, 0.86, 0.40, 0.06, alpha)
            c.set_source(g); c.fill_preserve()
            c.set_source_rgba(0.62, 0.26, 0.04, 0.5 * alpha); c.set_line_width(2.5); c.stroke()
        _shine(c, -w * 0.12, -h * 0.72, w * 0.12, alpha, 0.45)
        c.set_source_rgba(0.38, 0.26, 0.12, alpha); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(0, -h * 0.92); c.curve_to(0, -h * 1.05, w * 0.05, -h * 1.12, w * 0.1, -h * 1.15); c.stroke()
        _leaf(c, w * 0.02, -h * 0.98, -0.5, w * 0.28, alpha)
        c.set_source_rgba(0.30, 0.62, 0.22, alpha); c.set_line_width(3)
        c.move_to(-w * 0.02, -h * 0.98); c.curve_to(-w * 0.2, -h * 1.05, -w * 0.12, -h * 1.2, -w * 0.25, -h * 1.15); c.stroke()
        c.restore()
    return draw


def make_coconut(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        ell(c, 0, -h * 0.5, w / 2, h / 2)
        g = cairo.RadialGradient(-w * 0.15, -h * 0.68, 3, 0, -h * 0.5, w * 0.6)
        g.add_color_stop_rgba(0, 0.62, 0.42, 0.26, alpha); g.add_color_stop_rgba(1, 0.32, 0.20, 0.11, alpha)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()
        rr = np.random.default_rng(4)
        c.set_line_width(2)
        for _ in range(60):
            px, py = rr.uniform(-w / 2, w / 2), rr.uniform(-h, 0)
            a = rr.uniform(-0.6, 0.6) + math.pi / 2
            ln = rr.uniform(8, 18)
            c.move_to(px, py); c.line_to(px + ln * math.cos(a), py + ln * math.sin(a))
            c.set_source_rgba(0.20, 0.12, 0.06, 0.45 * alpha); c.stroke()
        c.restore(); c.new_path()
        for ex, ey in ((-0.12, -0.80), (0.10, -0.80), (0, -0.66)):
            ell(c, ex * w, ey * h, w * 0.05, h * 0.045); c.set_source_rgba(0.14, 0.08, 0.04, alpha); c.fill()
        _shine(c, -w * 0.2, -h * 0.72, w * 0.14, alpha, 0.25)
        c.restore()
    return draw


def make_mango(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        c.move_to(0, -h)
        c.curve_to(w * 0.55, -h * 1.0, w * 0.62, -h * 0.25, w * 0.15, 0)
        c.curve_to(-w * 0.2, h * 0.05, -w * 0.55, -h * 0.25, -w * 0.45, -h * 0.6)
        c.curve_to(-w * 0.4, -h * 0.85, -w * 0.25, -h * 1.0, 0, -h)
        c.close_path()
        g = cairo.LinearGradient(-w * 0.5, -h, w * 0.5, 0)
        g.add_color_stop_rgba(0, 0.96, 0.30, 0.18, alpha); g.add_color_stop_rgba(0.45, 1.0, 0.62, 0.12, alpha)
        g.add_color_stop_rgba(1, 1.0, 0.84, 0.20, alpha)
        c.set_source(g); c.fill()
        _shine(c, -w * 0.12, -h * 0.72, w * 0.16, alpha, 0.55)
        c.set_source_rgba(0.38, 0.26, 0.12, alpha); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(0, -h * 0.98); c.line_to(-w * 0.02, -h * 1.08); c.stroke()
        _leaf(c, -w * 0.02, -h * 1.06, -0.35, w * 0.42, alpha)
        c.restore()
    return draw


def draw_cat_plush(c, x, y, mood, paw, t=0.0):
    draw_cat2(c, x, y, mood, paw, t, outl=(232, 140, 64))


def make_laddoo(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        cy, R_ = -h * 0.5, w / 2
        ell(c, 0, cy, R_, h / 2)
        g = cairo.RadialGradient(-w * 0.18, cy - h * 0.2, 3, 0, cy, R_ * 1.1)
        g.add_color_stop_rgba(0, 1.0, 0.78, 0.30, alpha); g.add_color_stop_rgba(1, 0.86, 0.46, 0.06, alpha)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()
        rr = np.random.default_rng(11)
        for _ in range(230):          # boondi grains
            a_, r_ = rr.uniform(0, 2 * math.pi), R_ * math.sqrt(rr.uniform(0, 1))
            px, py = r_ * math.cos(a_), cy + r_ * math.sin(a_) * h / w
            k = rr.uniform(0, 1)
            c.new_sub_path(); c.arc(px, py, rr.uniform(3.0, 5.2), 0, 2 * math.pi)
            c.set_source_rgba(1.0, 0.86, 0.45, 0.55 * alpha) if k < 0.5 else c.set_source_rgba(0.72, 0.36, 0.04, 0.45 * alpha)
            c.fill()
        c.restore(); c.new_path()
        for k in range(5):            # a few pistachio bits on top
            a_ = -math.pi / 2 + (k - 2) * 0.32
            c.save(); c.translate(R_ * 0.55 * math.cos(a_), cy + R_ * 0.55 * math.sin(a_)); c.rotate(a_)
            ell(c, 0, 0, 6, 3.2); c.set_source_rgba(0.45, 0.72, 0.30, alpha); c.fill(); c.restore()
        hl = cairo.RadialGradient(-w * 0.2, cy - h * 0.22, 1, -w * 0.2, cy - h * 0.22, w * 0.26)
        hl.add_color_stop_rgba(0, 1, 1, 1, 0.45 * alpha); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.set_source(hl); c.new_sub_path(); c.arc(-w * 0.2, cy - h * 0.22, w * 0.26, 0, 2 * math.pi); c.fill()
        c.restore()
    return draw


def make_mug(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        # handle (right side)
        c.set_line_width(w * 0.13); c.set_source_rgba(0.95, 0.93, 0.90, alpha)
        c.new_sub_path(); c.arc(w * 0.5, -h * 0.52, h * 0.24, -math.pi / 2, math.pi / 2); c.stroke()
        # body
        r = w * 0.12
        c.move_to(-w / 2, -h); c.line_to(w / 2, -h); c.line_to(w / 2, -r)
        c.curve_to(w / 2, 0, w / 2, 0, w / 2 - r, 0); c.line_to(-w / 2 + r, 0)
        c.curve_to(-w / 2, 0, -w / 2, 0, -w / 2, -r); c.close_path()
        g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
        g.add_color_stop_rgba(0, 0.86, 0.84, 0.82, alpha); g.add_color_stop_rgba(0.35, 1, 1, 1, alpha)
        g.add_color_stop_rgba(1, 0.82, 0.80, 0.78, alpha)
        c.set_source(g); c.fill()
        # red band + heart
        c.rectangle(-w / 2, -h * 0.62, w, h * 0.12); c.set_source_rgba(0.90, 0.24, 0.28, alpha); c.fill()
        hx, hy, s_ = 0, -h * 0.33, w * 0.0042
        c.save(); c.translate(hx, hy); c.scale(w * 0.012, w * 0.012)
        c.move_to(0, 6); c.curve_to(-12, -2, -6, -12, 0, -5); c.curve_to(6, -12, 12, -2, 0, 6)
        c.set_source_rgba(0.90, 0.24, 0.28, alpha); c.fill(); c.restore()
        # coffee surface at the rim
        ell(c, 0, -h, w / 2, h * 0.07); c.set_source_rgba(0.98, 0.97, 0.95, alpha); c.fill()
        ell(c, 0, -h + 2, w / 2 - 6, h * 0.05); c.set_source_rgba(0.42, 0.25, 0.13, alpha); c.fill()
        # steam
        c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx in (-w * 0.18, w * 0.05, w * 0.25):
            c.move_to(dx, -h - 8); c.curve_to(dx - 10, -h - 30, dx + 10, -h - 45, dx - 4, -h - 70)
            c.set_source_rgba(1, 1, 1, 0.35 * alpha); c.stroke()
        _shine(c, -w * 0.25, -h * 0.75, w * 0.12, alpha, 0.35)
        c.restore()
    return draw


def make_snowglobe(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        bh = h * 0.22
        R_ = w * 0.46
        cy = -bh - R_ * 0.92
        # glass sphere with water
        c.new_sub_path(); c.arc(0, cy, R_, 0, 2 * math.pi)
        g = cairo.RadialGradient(-R_ * 0.3, cy - R_ * 0.3, 2, 0, cy, R_)
        g.add_color_stop_rgba(0, 0.86, 0.94, 1.0, 0.95 * alpha); g.add_color_stop_rgba(1, 0.52, 0.72, 0.92, 0.95 * alpha)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()
        # snowy ground + little tree + snowman
        ell(c, 0, cy + R_ * 0.75, R_ * 1.1, R_ * 0.35); c.set_source_rgba(1, 1, 1, alpha); c.fill()
        c.move_to(-R_ * 0.45, cy + R_ * 0.5); c.line_to(-R_ * 0.2, cy - R_ * 0.25); c.line_to(R_ * 0.05, cy + R_ * 0.5); c.close_path()
        c.set_source_rgba(0.20, 0.55, 0.30, alpha); c.fill()
        c.new_sub_path(); c.arc(-R_ * 0.2, cy - R_ * 0.28, 4, 0, 2 * math.pi); c.set_source_rgba(1, 0.85, 0.2, alpha); c.fill()
        for yy, rr_ in ((cy + R_ * 0.42, R_ * 0.17), (cy + R_ * 0.17, R_ * 0.12)):
            c.new_sub_path(); c.arc(R_ * 0.35, yy, rr_, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, alpha); c.fill()
        c.new_sub_path(); c.arc(R_ * 0.35, cy + R_ * 0.17, 2, 0, 2 * math.pi); c.set_source_rgba(0.9, 0.45, 0.1, alpha); c.fill()
        rs = np.random.default_rng(21)
        for _ in range(40):
            px, py = rs.uniform(-R_, R_), cy + rs.uniform(-R_, R_ * 0.6)
            c.new_sub_path(); c.arc(px, py, rs.uniform(1.5, 3.2), 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.9 * alpha); c.fill()
        c.restore(); c.new_path()
        c.new_sub_path(); c.arc(0, cy, R_, 0, 2 * math.pi); c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.6 * alpha); c.stroke()
        _shine(c, -R_ * 0.4, cy - R_ * 0.45, R_ * 0.35, alpha, 0.55)
        # wooden base
        c.move_to(-w * 0.42, -bh); c.line_to(w * 0.42, -bh); c.line_to(w * 0.5, 0); c.line_to(-w * 0.5, 0); c.close_path()
        gb = cairo.LinearGradient(0, -bh, 0, 0)
        gb.add_color_stop_rgba(0, 0.62, 0.38, 0.20, alpha); gb.add_color_stop_rgba(1, 0.40, 0.23, 0.12, alpha)
        c.set_source(gb); c.fill()
        c.rectangle(-w * 0.42, -bh * 0.62, w * 0.84, bh * 0.2); c.set_source_rgba(0.85, 0.20, 0.22, alpha); c.fill()
        c.restore()
    return draw


def make_honeyjar(W_, H_):
    def draw(c, x, y, rot, alpha=1.0, sc=1.0):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
        w, h = W_, H_
        lid_h = h * 0.14
        r = w * 0.16
        # jar body (rounded)
        top = -h + lid_h
        c.move_to(-w / 2 + r, top); c.line_to(w / 2 - r, top); c.curve_to(w / 2, top, w / 2, top, w / 2, top + r)
        c.line_to(w / 2, -r); c.curve_to(w / 2, 0, w / 2, 0, w / 2 - r, 0); c.line_to(-w / 2 + r, 0)
        c.curve_to(-w / 2, 0, -w / 2, 0, -w / 2, -r); c.line_to(-w / 2, top + r); c.curve_to(-w / 2, top, -w / 2, top, -w / 2 + r, top)
        c.close_path()
        g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
        g.add_color_stop_rgba(0, 0.88, 0.52, 0.04, alpha); g.add_color_stop_rgba(0.4, 1.0, 0.74, 0.16, alpha)
        g.add_color_stop_rgba(1, 0.80, 0.44, 0.02, alpha)
        c.set_source(g); c.fill_preserve()
        c.set_source_rgba(1, 0.9, 0.6, 0.5 * alpha); c.set_line_width(3); c.stroke()
        # label
        c.rectangle(-w * 0.4, -h * 0.58, w * 0.8, h * 0.28); c.set_source_rgba(0.99, 0.95, 0.84, alpha); c.fill()
        c.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(w * 0.2)
        te = c.text_extents("HONEY")
        c.move_to(-te.width / 2 - te.x_bearing, -h * 0.44 - te.height / 2 - te.y_bearing)
        c.set_source_rgba(0.62, 0.30, 0.04, alpha); c.show_text("HONEY")
        # lid with cloth
        c.rectangle(-w * 0.46, -h, w * 0.92, lid_h); c.set_source_rgba(0.86, 0.22, 0.20, alpha); c.fill()
        c.set_source_rgba(1, 1, 1, 0.7 * alpha)
        for i in range(6):
            c.rectangle(-w * 0.46 + i * w * 0.92 / 6, -h, w * 0.92 / 12, lid_h); c.fill()
        # honey drip from the lid
        c.move_to(w * 0.18, -h + lid_h); c.curve_to(w * 0.16, -h + lid_h + 18, w * 0.26, -h + lid_h + 22, w * 0.24, -h + lid_h)
        c.set_source_rgba(1.0, 0.70, 0.10, alpha); c.fill()
        _shine(c, -w * 0.28, -h * 0.75, w * 0.12, alpha, 0.55)
        c.restore()
    return draw
