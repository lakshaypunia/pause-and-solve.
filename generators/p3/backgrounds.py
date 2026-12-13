"""Alternative scenes for the 'knock it off the table' pause reels.

Every scene keeps the same geometry: a surface from x=-10 to TABLE_X1 at TABLE_Y (34 px thick),
and a floor starting at FLOOR_Y, so the drop physics stay identical.
"""
import math
import cairo
import numpy as np
from critters import ell, rgb
from pause_kit import soft_shadow

W, H = 1080, 1920


def _lin(c, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for p, col in stops:
        g.add_color_stop_rgb(p, *[v / 255 for v in col])
    return g


def _cloud(c, x, y, s, a=0.9, col=(255, 255, 255)):
    for dx, dy, r in ((-60, 10, 42), (-20, -18, 55), (30, -8, 48), (70, 12, 38), (0, 18, 50)):
        c.new_sub_path(); c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi)
    rgb(c, col, a); c.fill()


def sky(c, rng, TY, TX1, FY):
    c.rectangle(0, 0, W, H); c.set_source(_lin(c, 0, FY, [(0, (92, 176, 246)), (0.55, (166, 214, 252)), (1, (236, 244, 255))])); c.fill()
    for x, y, s, a in ((170, 520, 1.3, 0.85), (840, 430, 1.0, 0.8), (620, 700, 0.8, 0.7), (980, 860, 1.1, 0.75), (300, 760, 0.7, 0.6)):
        _cloud(c, x, y, s, a)
    for _ in range(18):
        x, y = rng.uniform(40, W - 40), rng.uniform(380, FY - 80)
        r = rng.uniform(4, 9)
        c.set_line_width(2.5); rgb(c, (255, 255, 255), 0.8)
        c.move_to(x - r, y); c.line_to(x + r, y); c.move_to(x, y - r); c.line_to(x, y + r); c.stroke()
    c.rectangle(0, FY, W, H - FY); c.set_source(_lin(c, FY, H, [(0, (214, 200, 240)), (1, (170, 150, 214))])); c.fill()
    soft_shadow(c, 230, FY + 6, 320, 26, 0.35)
    # pastel pedestal block
    c.rectangle(-10, TY, TX1 + 10, FY - TY)
    c.set_source(_lin(c, TY, FY, [(0, (255, 170, 196)), (1, (232, 120, 160))])); c.fill()
    c.rectangle(-10, TY, TX1 + 10, 16); rgb(c, (255, 206, 222)); c.fill()
    c.rectangle(TX1 - 18, TY, 18, FY - TY); rgb(c, (214, 104, 146), 0.6); c.fill()


def kitchen(c, rng, TY, TX1, FY):
    c.rectangle(0, 0, W, H); c.set_source(_lin(c, 0, FY, [(0, (250, 244, 232)), (1, (236, 226, 210))])); c.fill()
    # subway tiles
    c.set_line_width(2); rgb(c, (210, 200, 186), 0.8)
    for row, yy in enumerate(range(560, FY, 44)):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
        for xx in range(-60 + (row % 2) * 45, W, 90):
            c.move_to(xx, yy); c.line_to(xx, yy + 44); c.stroke()
    # upper cabinets
    for x0 in (0, 270):
        c.rectangle(x0 + 10, 400, 240, 140); rgb(c, (120, 170, 160)); c.fill()
        c.rectangle(x0 + 125, 455, 10, 40); rgb(c, (230, 200, 120)); c.fill()
    # window with daylight
    c.rectangle(640, 420, 330, 340); c.set_source(_lin(c, 420, 760, [(0, (130, 200, 250)), (1, (210, 236, 255))])); c.fill()
    _cloud(c, 760, 540, 0.6, 0.9); _cloud(c, 900, 640, 0.45, 0.8)
    c.set_line_width(12); rgb(c, (255, 255, 255))
    c.rectangle(640, 420, 330, 340); c.stroke()
    c.move_to(805, 420); c.line_to(805, 760); c.stroke()
    ell(c, 805, 770, 190, 14); rgb(c, (255, 255, 255)); c.fill()
    beam = cairo.LinearGradient(640, 0, 300, 0)
    beam.add_color_stop_rgba(0, 1, 1, 0.9, 0.18); beam.add_color_stop_rgba(1, 1, 1, 0.9, 0)
    c.move_to(640, 430); c.line_to(640, 760); c.line_to(300, FY); c.line_to(420, FY); c.close_path(); c.set_source(beam); c.fill()
    # hanging utensils + plant on sill
    for i, xx in enumerate((700, 740, 780)):
        rgb(c, (150, 150, 160)); c.set_line_width(5); c.move_to(xx, 320); c.line_to(xx, 390); c.stroke()
    c.rectangle(890, 712, 50, 46); rgb(c, (220, 120, 90)); c.fill()
    for a_ in (-0.6, -0.2, 0.2, 0.6):
        c.save(); c.translate(915, 712); c.rotate(a_); ell(c, 0, -26, 9, 26); rgb(c, (90, 160, 90)); c.fill(); c.restore()
    # checkered floor
    c.rectangle(0, FY, W, H - FY); rgb(c, (238, 232, 222)); c.fill()
    for j in range(8):
        for i in range(-6, 14):
            if (i + j) % 2:
                y0, y1 = FY + j * 70, FY + (j + 1) * 70
                c.move_to(W / 2 + (i - 4) * 80 * (1 + j * 0.25), y0); c.line_to(W / 2 + (i - 3) * 80 * (1 + j * 0.25), y0)
                c.line_to(W / 2 + (i - 3) * 80 * (1 + (j + 1) * 0.25), y1); c.line_to(W / 2 + (i - 4) * 80 * (1 + (j + 1) * 0.25), y1)
                c.close_path(); rgb(c, (60, 70, 90), 0.85); c.fill()
    soft_shadow(c, 230, FY + 6, 320, 26, 0.45)
    # counter with cabinets below
    c.rectangle(-10, TY + 34, TX1 - 10, FY - TY - 34); rgb(c, (120, 170, 160)); c.fill()
    for x0 in (10, 240):
        c.rectangle(x0, TY + 60, 190, FY - TY - 90); rgb(c, (104, 152, 142)); c.fill()
        c.rectangle(x0 + 150, TY + 90, 10, 60); rgb(c, (230, 200, 120)); c.fill()
    c.rectangle(-10, TY, TX1 + 10, 34); c.set_source(_lin(c, TY, TY + 34, [(0, (250, 250, 250)), (1, (214, 214, 222))])); c.fill()
    c.set_line_width(2); rgb(c, (190, 190, 200), 0.7)
    for k in range(5):
        c.move_to(20 + k * 95, TY + 4); c.curve_to(60 + k * 95, TY + 20, 80 + k * 95, TY + 8, 120 + k * 95, TY + 28); c.stroke()


def garden(c, rng, TY, TX1, FY):
    c.rectangle(0, 0, W, H); c.set_source(_lin(c, 0, FY, [(0, (90, 180, 250)), (1, (200, 236, 255))])); c.fill()
    c.new_sub_path(); c.arc(880, 470, 60, 0, 2 * math.pi); rgb(c, (255, 232, 120)); c.fill()
    rg = cairo.RadialGradient(880, 470, 40, 880, 470, 300)
    rg.add_color_stop_rgba(0, 1, 0.95, 0.6, 0.45); rg.add_color_stop_rgba(1, 1, 0.95, 0.6, 0)
    c.rectangle(0, 0, W, H); c.set_source(rg); c.fill()
    _cloud(c, 220, 470, 1.0, 0.9); _cloud(c, 640, 600, 0.7, 0.85)
    # hills
    for col, y0, amp, ph in (((130, 200, 110), FY - 260, 70, 0.3), ((96, 176, 86), FY - 150, 60, 1.7)):
        c.move_to(0, H)
        for xx in range(0, W + 20, 20):
            c.line_to(xx, y0 - amp * math.sin(xx / 260 + ph))
        c.line_to(W, H); c.close_path(); rgb(c, col); c.fill()
    # tree
    c.rectangle(880, FY - 330, 46, 330); rgb(c, (120, 82, 50)); c.fill()
    for dx, dy, r in ((0, -400, 110), (-80, -340, 80), (80, -350, 85), (0, -300, 90)):
        c.new_sub_path(); c.arc(903 + dx, FY + dy, r, 0, 2 * math.pi)
    rgb(c, (70, 150, 70)); c.fill()
    for _ in range(8):
        c.new_sub_path(); c.arc(903 + rng.uniform(-120, 120), FY - 360 + rng.uniform(-80, 60), 9, 0, 2 * math.pi); rgb(c, (230, 70, 70)); c.fill()
    # grass
    c.rectangle(0, FY, W, H - FY); c.set_source(_lin(c, FY, H, [(0, (110, 190, 90)), (1, (60, 130, 60))])); c.fill()
    c.set_line_width(3)
    for _ in range(260):
        x, y = rng.uniform(0, W), rng.uniform(FY, H)
        rgb(c, (50, 120, 50), 0.6); c.move_to(x, y); c.line_to(x + rng.uniform(-6, 6), y - rng.uniform(8, 20)); c.stroke()
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(FY + 20, H - 20)
        col = [(255, 255, 255), (255, 220, 80), (255, 140, 180)][int(rng.integers(3))]
        for k in range(5):
            a_ = k * 2 * math.pi / 5
            ell(c, x + 6 * math.cos(a_), y + 6 * math.sin(a_), 5, 5); rgb(c, col); c.fill()
        ell(c, x, y, 4, 4); rgb(c, (250, 190, 40)); c.fill()
    soft_shadow(c, 230, FY + 6, 320, 26, 0.45)
    # picnic table with checked cloth
    rgb(c, (140, 90, 50))
    c.rectangle(TX1 - 70, TY + 34, 30, FY - TY - 34); c.fill(); c.rectangle(40, TY + 34, 30, FY - TY - 34); c.fill()
    c.rectangle(-10, TY, TX1 + 10, 34); rgb(c, (255, 255, 255)); c.fill()
    c.rectangle(-10, TY + 34, TX1 + 10, 36); rgb(c, (255, 255, 255)); c.fill()
    for i in range(0, TX1 + 20, 40):
        c.rectangle(i - 10, TY, 20, 70); rgb(c, (230, 70, 70), 0.75); c.fill()
    for yy in (TY + 10, TY + 45):
        c.rectangle(-10, yy, TX1 + 10, 14); rgb(c, (230, 70, 70), 0.45); c.fill()


def neon(c, rng, TY, TX1, FY):
    c.rectangle(0, 0, W, H); c.set_source(_lin(c, 0, FY, [(0, (18, 12, 40)), (1, (36, 20, 64))])); c.fill()
    # neon strips and sign
    for (x0, y0, x1, y1, col) in ((60, 420, 1020, 420, (180, 90, 255)), (60, FY - 40, 1020, FY - 40, (40, 220, 255))):
        for lw, a in ((26, 0.15), (12, 0.35), (4, 1.0)):
            c.set_line_width(lw); rgb(c, col, a); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # neon lightning bolt sign
    pts = [(820, 500), (760, 620), (820, 620), (770, 740)]
    for lw, a in ((30, 0.15), (14, 0.35), (6, 1.0)):
        c.set_line_width(lw); rgb(c, (255, 80, 200), a)
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.stroke()
    # shelf with glowing cubes
    c.rectangle(120, 620, 340, 14); rgb(c, (60, 40, 90)); c.fill()
    for i, col in enumerate(((40, 220, 255), (255, 80, 200), (180, 90, 255))):
        c.rectangle(150 + i * 100, 560, 60, 60); rgb(c, col, 0.85); c.fill()
    # glossy floor
    c.rectangle(0, FY, W, H - FY); c.set_source(_lin(c, FY, H, [(0, (30, 18, 54)), (1, (10, 6, 20))])); c.fill()
    c.set_line_width(2); rgb(c, (180, 90, 255), 0.25)
    for k in range(-10, 11):
        c.move_to(W / 2 + k * 50, FY); c.line_to(W / 2 + k * 260, H); c.stroke()
    for yy in (FY + 50, FY + 130, FY + 250, FY + 420):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    soft_shadow(c, 230, FY + 6, 320, 26, 0.6)
    # desk with RGB edge
    rgb(c, (34, 26, 52))
    c.rectangle(TX1 - 60, TY + 34, 30, FY - TY - 34); c.fill(); c.rectangle(40, TY + 34, 30, FY - TY - 34); c.fill()
    c.rectangle(-10, TY, TX1 + 10, 34); rgb(c, (44, 34, 66)); c.fill()
    g = cairo.LinearGradient(0, 0, TX1, 0)
    for p, col in ((0, (40, 220, 255)), (0.5, (180, 90, 255)), (1, (255, 80, 200))):
        g.add_color_stop_rgb(p, *[v / 255 for v in col])
    for lw, a in ((18, 0.25), (5, 1.0)):
        c.set_line_width(lw); c.set_source(g); c.move_to(-10, TY + 30); c.line_to(TX1, TY + 30); c.stroke()


def bedroom(c, rng, TY, TX1, FY):
    c.rectangle(0, 0, W, H); c.set_source(_lin(c, 0, FY, [(0, (255, 214, 226)), (1, (250, 190, 210))])); c.fill()
    for yy in range(420, FY - 60, 110):
        for xx in range(50 + (yy // 110 % 2) * 55, W, 110):
            c.save(); c.translate(xx, yy); c.scale(0.5, 0.5)
            c.move_to(0, 10); c.curve_to(-30, -15, -12, -38, 0, -20); c.curve_to(12, -38, 30, -15, 0, 10)
            rgb(c, (255, 255, 255), 0.45); c.fill(); c.restore()
    # fairy lights
    c.set_line_width(2); rgb(c, (120, 90, 90), 0.6)
    c.move_to(0, 400); c.curve_to(300, 470, 700, 470, W, 400); c.stroke()
    for i in range(13):
        tq = i / 12
        x = (1 - tq) ** 3 * 0 + 3 * (1 - tq) ** 2 * tq * 300 + 3 * (1 - tq) * tq ** 2 * 700 + tq ** 3 * W
        y = (1 - tq) ** 3 * 400 + 3 * (1 - tq) ** 2 * tq * 470 + 3 * (1 - tq) * tq ** 2 * 470 + tq ** 3 * 400
        rg = cairo.RadialGradient(x, y + 10, 1, x, y + 10, 26)
        rg.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.9); rg.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        c.set_source(rg); c.new_sub_path(); c.arc(x, y + 10, 26, 0, 2 * math.pi); c.fill()
    # bed corner
    c.rectangle(620, 900, 460, 290); rgb(c, (255, 255, 255)); c.fill()
    c.rectangle(620, 900, 460, 40); rgb(c, (250, 160, 190)); c.fill()
    ell(c, 840, 880, 120, 50); rgb(c, (255, 246, 250)); c.fill()
    c.rectangle(600, 700, 30, 490); rgb(c, (230, 170, 190)); c.fill()
    # rug + floor
    c.rectangle(0, FY, W, H - FY); c.set_source(_lin(c, FY, H, [(0, (230, 196, 170)), (1, (200, 160, 136))])); c.fill()
    ell(c, 620, FY + 220, 420, 120); rgb(c, (255, 255, 255), 0.85); c.fill()
    ell(c, 620, FY + 220, 360, 96); rgb(c, (250, 200, 220), 0.8); c.fill()
    soft_shadow(c, 230, FY + 6, 320, 26, 0.35)
    # white nightstand
    c.rectangle(-10, TY + 34, TX1 - 20, FY - TY - 34); rgb(c, (250, 246, 248)); c.fill()
    for yy in (TY + 70, TY + 190):
        c.rectangle(20, yy, TX1 - 80, 100); rgb(c, (236, 228, 234)); c.fill()
        ell(c, (TX1 - 40) / 2 + 10, yy + 50, 12, 12); rgb(c, (240, 190, 120)); c.fill()
    c.rectangle(-10, TY, TX1 + 10, 34); rgb(c, (255, 255, 255)); c.fill()
    c.rectangle(-10, TY + 26, TX1 + 10, 8); rgb(c, (226, 214, 222)); c.fill()


SCENES = {"sky": sky, "kitchen": kitchen, "garden": garden, "neon": neon, "bedroom": bedroom}


def render(kind, rng, surf, s2pil, TY, TX1, FY):
    s, c = surf()
    SCENES[kind](c, rng, TY, TX1, FY)
    return s2pil(s)
