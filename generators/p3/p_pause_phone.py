"""Pause challenge: a cat knocks a mug off the table; pause at the moment it hits (0 ms)."""
from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import meter, HQEncoder, lofi_bed, soft_shadow, vignette

OUT = ROOT + "/p3/out6/Hook 9 - pause before the phone cracks.mp4"
WAV = ROOT + "/p3/out6/hook9.wav"
TABLE_Y, TABLE_X1, FLOOR_Y = 860, 470, 1190
G = 3000.0
N_DROPS = 8
CAT_X = 215
MUG_W, MUG_H = 58, 116


def fr(t):
    return round(t * FPS) / FPS


def plan(rng):
    drops = []
    t = 0.0
    fall = math.sqrt(2 * (FLOOR_Y - TABLE_Y) / G)
    for k in range(N_DROPS):
        appear = t
        wait = rng.uniform(0.12, 0.55) if k else 0.35
        swipe = appear + 0.18 + wait
        leave = swipe + 0.14                    # mug leaves table edge
        vx = rng.uniform(260, 420)
        impact = fr(leave + fall)
        leave = impact - fall
        swipe = leave - 0.14
        end = impact + 0.42
        drops.append(dict(appear=appear, swipe=swipe, leave=leave, impact=impact, end=end, vx=vx,
                          spin=rng.uniform(-6, 6), seed=int(rng.integers(1e6)), meow=(k in (0, 3, 6))))
        t = end
    return drops


# ---------------- drawing ----------------
def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


ORANGE = (240, 150, 70)
ORANGE_D = (196, 104, 40)
CREAM = (252, 236, 210)
DARK = (40, 28, 30)
PINK = (245, 150, 160)


OUTL = (74, 40, 24)


def fo(c, col, lw=5):
    rgb(c, col); c.fill_preserve(); rgb(c, OUTL); c.set_line_width(lw); c.stroke()


def draw_cat(c, x, y, mood, paw, t=0.0):
    """x,y = bottom centre of the cat sitting on the table. paw 0..1 = swipe extension."""
    soft_shadow(c, x, y + 4, 120, 14, 0.55)
    br = 1 + 0.018 * math.sin(t * 3.2)
    c.save(); c.translate(x, y); c.scale(1, br); c.translate(-x, -y)
    sway = 14 * math.sin(t * 2.1)
    # tail
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, col in ((30, OUTL), (20, ORANGE_D)):
        c.set_line_width(lw); rgb(c, col)
        c.move_to(x - 70, y - 20); c.curve_to(x - 150, y - 30, x - 150 + sway, y - 120, x - 110 + sway * 1.4, y - 155); c.stroke()
    # body
    ell(c, x, y - 85, 88, 92)
    g = cairo.LinearGradient(x - 90, 0, x + 90, 0)
    g.add_color_stop_rgb(0, 0.86, 0.52, 0.24); g.add_color_stop_rgb(0.6, 0.96, 0.62, 0.30); g.add_color_stop_rgb(1, 0.90, 0.55, 0.26)
    c.set_source(g); c.fill_preserve(); rgb(c, OUTL); c.set_line_width(5); c.stroke()
    ell(c, x + 18, y - 70, 50, 62); rgb(c, CREAM); c.fill()
    rgb(c, ORANGE_D); c.set_line_width(9)
    for yy in (y - 140, y - 115, y - 90):
        c.move_to(x - 82, yy); c.curve_to(x - 70, yy + 6, x - 55, yy + 4, x - 46, yy - 4); c.stroke()
    ell(c, x - 30, y - 6, 34, 16); fo(c, ORANGE, 4)
    if paw > 0:
        ax0, ay0 = x + 40, y - 70
        ax1 = ax0 + 40 + 150 * paw
        ay1 = y - 40 - 10 * paw
        for lw, col in ((42, OUTL), (32, ORANGE)):
            c.set_line_width(lw); rgb(c, col); c.move_to(ax0, ay0); c.line_to(ax1, ay1); c.stroke()
        ell(c, ax1 + 6, ay1, 24, 19); fo(c, CREAM, 4)
    else:
        ell(c, x + 50, y - 10, 26, 16); fo(c, CREAM, 4)
    ell(c, x + 4, y - 10, 26, 16); fo(c, CREAM, 4)
    # head
    hx, hy = x + 10, y - 200
    for s_ in (-1, 1):
        c.move_to(hx + s_ * 30, hy - 50); c.line_to(hx + s_ * 66, hy - 108); c.line_to(hx + s_ * 78, hy - 30); c.close_path()
        fo(c, ORANGE)
        c.move_to(hx + s_ * 42, hy - 54); c.line_to(hx + s_ * 63, hy - 90); c.line_to(hx + s_ * 69, hy - 46); c.close_path()
        rgb(c, PINK); c.fill()
    ell(c, hx, hy, 86, 72)
    hg = cairo.RadialGradient(hx - 30, hy - 30, 10, hx, hy, 95)
    hg.add_color_stop_rgb(0, 0.99, 0.70, 0.38); hg.add_color_stop_rgb(1, 0.90, 0.54, 0.25)
    c.set_source(hg); c.fill_preserve(); rgb(c, OUTL); c.set_line_width(5); c.stroke()
    rgb(c, ORANGE_D); c.set_line_width(8)
    for dx in (-18, 0, 18):
        c.move_to(hx + dx, hy - 70); c.line_to(hx + dx * 0.8, hy - 46); c.stroke()
    ell(c, hx + 8, hy + 26, 46, 30); rgb(c, CREAM); c.fill()
    ell(c, hx - 48, hy + 18, 13, 8); rgb(c, PINK, 0.55); c.fill()
    ell(c, hx + 62, hy + 18, 13, 8); rgb(c, PINK, 0.55); c.fill()
    ex = (hx - 28, hy - 4), (hx + 40, hy - 4)
    blink = mood == "normal" and ((t + 1.0) % 2.4) < 0.11
    if mood == "happy" or blink:
        rgb(c, DARK); c.set_line_width(7)
        for (px, py) in ex:
            if blink:
                c.move_to(px - 14, py); c.line_to(px + 14, py); c.stroke()
            else:
                c.move_to(px - 14, py + 6); c.line_to(px, py - 8); c.line_to(px + 14, py + 6); c.stroke()
    else:
        look = 7 if mood == "watch" else 3
        for (px, py) in ex:
            ell(c, px, py, 15, 19); rgb(c, DARK); c.fill()
            ell(c, px + look - 4, py - 7 + (6 if mood == "watch" else 0), 5.5, 5.5); rgb(c, (255, 255, 255)); c.fill()
            ell(c, px - 4, py + 8, 2.5, 2.5); rgb(c, (255, 255, 255), 0.8); c.fill()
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


def draw_steam(c, x, y, t):
    c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ph = (t * 0.9 + k / 3) % 1
        a = math.sin(math.pi * ph) * 0.45
        bx = x - 18 + k * 18
        by = y - 10 - ph * 70
        rgb(c, (255, 255, 255), a)
        c.move_to(bx, by); c.curve_to(bx + 10, by - 12, bx - 10, by - 24, bx, by - 36); c.stroke()


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """The falling object is a phone now. x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    rrect(c, -w / 2, -h, w, h, 11); rgb(c, (28, 28, 34), alpha); c.fill()
    rrect(c, -w / 2 + 4, -h + 4, w - 8, h - 8, 8)
    g = cairo.LinearGradient(0, -h, 0, 0)
    g.add_color_stop_rgba(0, 0.30, 0.42, 0.95, alpha); g.add_color_stop_rgba(1, 0.62, 0.30, 0.88, alpha)
    c.set_source(g); c.fill()
    rrect(c, -9, -h + 8, 18, 6, 3); rgb(c, (10, 10, 14), alpha); c.fill()
    for k in range(3):
        rrect(c, -w / 2 + 10, -h + 26 + k * 22, w - 20, 12, 4); rgb(c, (255, 255, 255), 0.25 * alpha); c.fill()
    c.set_line_width(2); rgb(c, (255, 255, 255), 0.35 * alpha)
    c.move_to(-w / 2 + 6, -h + 14); c.line_to(-w / 2 + 6, -16); c.stroke()
    c.restore()


def draw_cracked_inset(c, cx, cy, sc, cracks):
    R = 118 * sc
    if R < 2:
        return
    c.save()
    c.new_sub_path(); c.arc(cx, cy, R, 0, 2 * math.pi); c.clip()
    g = cairo.LinearGradient(0, cy - R, 0, cy + R)
    g.add_color_stop_rgb(0, 0.22, 0.32, 0.85); g.add_color_stop_rgb(1, 0.52, 0.24, 0.78)
    c.rectangle(cx - R, cy - R, 2 * R, 2 * R); c.set_source(g); c.fill()
    ox, oy = cx + cracks["ox"] * sc, cy + cracks["oy"] * sc
    c.set_line_width(3.2 * sc); rgb(c, (255, 255, 255), 0.92)
    for ray in cracks["rays"]:
        c.move_to(ox, oy)
        for (px, py) in ray:
            c.line_to(ox + px * sc, oy + py * sc)
        c.stroke()
    c.set_line_width(2 * sc)
    for (rr, a0, a1) in cracks["rings"]:
        c.new_sub_path(); c.arc(ox, oy, rr * sc, a0, a1); c.stroke()
    c.new_sub_path(); c.arc(ox, oy, 9 * sc, 0, 2 * math.pi); rgb(c, (255, 255, 255), 0.95); c.fill()
    c.restore()
    c.set_line_width(9 * sc); rgb(c, (255, 255, 255))
    c.new_sub_path(); c.arc(cx, cy, R, 0, 2 * math.pi); c.stroke()


def draw_room(rng):
    s, c = surf()
    bg = cairo.LinearGradient(0, 0, 0, H)
    bg.add_color_stop_rgb(0, 0.09, 0.08, 0.13)
    bg.add_color_stop_rgb(0.6, 0.12, 0.10, 0.15)
    bg.add_color_stop_rgb(1, 0.06, 0.05, 0.08)
    c.rectangle(0, 0, W, H); c.set_source(bg); c.fill()
    # wallpaper dots
    for yy in range(40, FLOOR_Y, 70):
        for xx in range(35 + (yy // 70 % 2) * 35, W, 70):
            c.new_sub_path(); c.arc(xx, yy, 3, 0, 2 * math.pi); rgb(c, (255, 220, 180), 0.05); c.fill()
    # skirting board
    c.rectangle(0, FLOOR_Y - 26, W, 26); rgb(c, (52, 40, 44)); c.fill()
    # picture frame
    c.rectangle(110, 430, 190, 150); rgb(c, (70, 52, 40)); c.fill()
    c.rectangle(124, 444, 162, 122); rgb(c, (60, 90, 110)); c.fill()
    c.move_to(124, 566); c.line_to(180, 500); c.line_to(220, 540); c.line_to(250, 512); c.line_to(286, 566); c.close_path()
    rgb(c, (90, 130, 110)); c.fill()
    c.new_sub_path(); c.arc(250, 474, 12, 0, 2 * math.pi); rgb(c, (250, 220, 150)); c.fill()
    # window with moon
    c.rectangle(650, 440, 300, 330); rgb(c, (30, 40, 70)); c.fill()
    c.new_sub_path(); c.arc(860, 520, 34, 0, 2 * math.pi); rgb(c, (250, 240, 200)); c.fill()
    c.set_line_width(10); rgb(c, (60, 48, 50))
    c.rectangle(650, 440, 300, 330); c.stroke()
    c.move_to(800, 440); c.line_to(800, 770); c.move_to(650, 605); c.line_to(950, 605); c.stroke()
    for _ in range(14):
        c.new_sub_path(); c.arc(rng.uniform(660, 940), rng.uniform(450, 760), rng.uniform(1, 2.4), 0, 2 * math.pi)
        rgb(c, (255, 255, 255), 0.7); c.fill()
    # floor
    c.rectangle(0, FLOOR_Y, W, H - FLOOR_Y)
    fg = cairo.LinearGradient(0, FLOOR_Y, 0, H)
    fg.add_color_stop_rgb(0, 0.27, 0.18, 0.13)
    fg.add_color_stop_rgb(1, 0.12, 0.08, 0.06)
    c.set_source(fg); c.fill()
    c.set_line_width(3); rgb(c, (0, 0, 0), 0.35)
    for k in range(-8, 9):
        c.move_to(W / 2 + k * 40, FLOOR_Y); c.line_to(W / 2 + k * 230, H); c.stroke()
    for yy in (FLOOR_Y + 60, FLOOR_Y + 150, FLOOR_Y + 280, FLOOR_Y + 470):
        c.move_to(0, yy); c.line_to(W, yy); c.stroke()
    c.set_line_width(6); rgb(c, (0, 0, 0), 0.5)
    c.move_to(0, FLOOR_Y); c.line_to(W, FLOOR_Y); c.stroke()
    # plant
    c.rectangle(980, FLOOR_Y - 120, 80, 120); rgb(c, (150, 80, 60)); c.fill()
    for a_ in (-0.9, -0.5, -0.1, 0.3, 0.7):
        c.save(); c.translate(1020, FLOOR_Y - 120); c.rotate(a_)
        ell(c, 0, -80, 22, 80); rgb(c, (60, 120, 80)); c.fill(); c.restore()
    # floor lamp
    c.set_line_width(10); rgb(c, (40, 34, 36)); c.move_to(560, FLOOR_Y); c.line_to(560, 560); c.stroke()
    ell(c, 560, FLOOR_Y - 4, 50, 10); rgb(c, (40, 34, 36)); c.fill()
    c.move_to(500, 560); c.line_to(620, 560); c.line_to(595, 470); c.line_to(525, 470); c.close_path()
    rgb(c, (250, 210, 150)); c.fill()
    cone = cairo.LinearGradient(0, 560, 0, FLOOR_Y)
    cone.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.18); cone.add_color_stop_rgba(1, 1, 0.85, 0.55, 0.0)
    c.move_to(505, 560); c.line_to(615, 560); c.line_to(760, FLOOR_Y); c.line_to(360, FLOOR_Y); c.close_path()
    c.set_source(cone); c.fill()
    # lamp glow
    rg = cairo.RadialGradient(560, 520, 20, 560, 520, 700)
    rg.add_color_stop_rgba(0, 1.0, 0.78, 0.45, 0.30)
    rg.add_color_stop_rgba(1, 1.0, 0.70, 0.40, 0.0)
    c.rectangle(0, 0, W, H); c.set_source(rg); c.fill()
    # table
    soft_shadow(c, 230, FLOOR_Y + 6, 300, 26, 0.6)
    rgb(c, (122, 78, 48)); c.rectangle(-10, TABLE_Y, TABLE_X1 + 10, 34); c.fill()
    rgb(c, (150, 98, 60)); c.rectangle(-10, TABLE_Y, TABLE_X1 + 10, 10); c.fill()
    rgb(c, (100, 62, 38))
    c.rectangle(TABLE_X1 - 60, TABLE_Y + 34, 30, FLOOR_Y - TABLE_Y - 34); c.fill()
    c.rectangle(40, TABLE_Y + 34, 30, FLOOR_Y - TABLE_Y - 34); c.fill()
    return s2pil(s)


def status(ms):
    a = abs(ms)
    if a < 1:
        return "PERFECT!", (80, 240, 140)
    if a <= 50:
        return "SO CLOSE!", (140, 240, 110)
    if a <= 200:
        return ("EARLY" if ms < 0 else "LATE"), (255, 205, 70)
    if a <= 450:
        return ("EARLY" if ms < 0 else "LATE"), (255, 150, 60)
    return ("TOO EARLY" if ms < 0 else "TOO LATE"), (250, 80, 80)


def meter_layer(k, ms):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 110, 1330, 970, 1540
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=(18, 16, 22, 225), outline=(90, 86, 100, 255), width=3)
    d.text((x0 + 40, y0 + 40), f"DROP {k + 1}/{N_DROPS}", font=font("poppins_b", 30), fill=(170, 168, 180), anchor="lm")
    txt, col = status(ms)
    d.text((x0 + 40, y0 + 92), txt, font=font("poppins_b", 52), fill=col, anchor="lm")
    sign = "+" if ms > 0.5 else ("-" if ms < -0.5 else "")
    d.text((x1 - 40, y0 + 92), f"{sign}{int(round(abs(ms)))} ms", font=font("poppins_b", 52), fill=col, anchor="rm")
    bx0, bx1, by = x0 + 40, x1 - 40, y0 + 150
    n = bx1 - bx0
    for i in range(int(n)):
        u = abs(i / n * 2 - 1)
        if u < 0.5:
            cc = (int(80 + 350 * u), 230, int(120 - 200 * u))
        else:
            cc = (250, int(230 - 300 * (u - 0.5)), 60)
        d.line((bx0 + i, by - 7, bx0 + i, by + 7), fill=tuple(max(0, min(255, v)) for v in cc))
    cx = (bx0 + bx1) / 2
    d.line((cx, by - 16, cx, by + 16), fill=(80, 240, 140), width=4)
    v = max(-700, min(700, ms))
    nx = cx + v / 700 * n / 2
    d.rounded_rectangle((nx - 6, by - 24, nx + 6, by + 24), 5, fill=(255, 255, 255), outline=(30, 30, 30), width=2)
    d.text((bx0, by + 38), "-700ms", font=font("poppins_m", 24), fill=(130, 128, 140), anchor="lm")
    d.text((cx, by + 38), "0 ms", font=font("poppins_b", 26), fill=(80, 240, 140), anchor="mm")
    d.text((bx1, by + 38), "+700ms", font=font("poppins_m", 24), fill=(130, 128, 140), anchor="rm")
    return lay


def main():
    import os
    os.makedirs(ROOT + "/p3/out6", exist_ok=True)
    rng = np.random.default_rng(1717)
    drops = plan(rng)
    drops[0]["appear"] -= 0.3   # phone already on the table at frame 0
    TOTAL = drops[-1]["end"]
    room = draw_room(rng).convert("RGBA")
    d = ImageDraw.Draw(room)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((W / 2 + 4, 254), "Pause before the phone CRACKS!", font=font("poppins_b", 58), fill=(0, 0, 0, 200), anchor="mm")
    room.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d.text((W / 2, 250), "Pause before the phone CRACKS!", font=font("poppins_b", 58), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 330), "99% can't hit exactly 0 ms", font=font("poppins_b", 44), fill=(255, 205, 70), anchor="mm")
    d.text((W / 2, 1590), "0 ms challenge  ·  comment your best score", font=font("poppins_m", 32), fill=(150, 146, 160), anchor="mm")

    # shards per drop
    shards = []
    for dr in drops:
        r = np.random.default_rng(dr["seed"])
        lst = []
        for i in range(14):
            ang = r.uniform(math.pi * 1.05, math.pi * 1.95)
            sp = r.uniform(250, 700)
            pts = [(r.uniform(-12, 12), r.uniform(-9, 9)) for _ in range(3)]
            col = (205, 230, 255) if i % 3 else (40, 40, 52)
            lst.append(dict(vx=math.cos(ang) * sp, vy=math.sin(ang) * sp, rot=r.uniform(-12, 12), pts=pts, col=col))
        rays = []
        for j in range(10):
            a = j / 10 * 2 * math.pi + r.uniform(-0.2, 0.2)
            pts, d_ = [], 0
            for _ in range(5):
                d_ += r.uniform(22, 40)
                a += r.uniform(-0.25, 0.25)
                pts.append((math.cos(a) * d_, math.sin(a) * d_))
            rays.append(pts)
        rings = [(r.uniform(24, 70), a0, a0 + r.uniform(0.5, 1.4)) for a0 in r.uniform(0, 6.28, 7)]
        shards.append((lst, dict(ox=r.uniform(-30, 30), oy=r.uniform(-30, 20), rays=rays, rings=rings)))

    enc = HQEncoder(OUT)
    vig = vignette(0.6)
    nf = int(round(TOTAL * FPS))
    for f in range(nf):
        t = f / FPS
        k = max(i for i, dr in enumerate(drops) if dr["appear"] <= t + 1e-9)
        dr = drops[k]
        ms = (t - dr["impact"]) * 1000
        if abs(ms) < 0.5:
            ms = 0.0
        s, c = surf()
        land_x = TABLE_X1 + dr["vx"] * (dr["impact"] - dr["leave"])
        # landing marker
        c.set_line_width(3); rgb(c, (255, 200, 120), 0.35); c.set_dash([10, 8])
        c.move_to(land_x - 90, FLOOR_Y + 8); c.line_to(land_x + 90, FLOOR_Y + 8); c.stroke(); c.set_dash([])
        # cat
        paw = 0.0
        if dr["swipe"] <= t < dr["leave"] + 0.1:
            p = (t - dr["swipe"]) / 0.14
            paw = ease(min(1, p)) if p < 1 else max(0, 1 - (t - dr["leave"]) / 0.1)
        if t > dr["impact"] + 1e-6:
            mood = "happy"
        elif t >= dr["leave"]:
            mood = "watch"
        else:
            mood = "normal"
        mug_start = TABLE_X1 - MUG_W / 2 - 8
        # mug
        if t < dr["impact"]:
            if t < dr["swipe"] + 0.06:
                pop = ease_out_back((t - dr["appear"]) / 0.18)
                if pop > 0.01:
                    soft_shadow(c, mug_start, TABLE_Y + 3, 48 * pop, 8 * pop, 0.5)
                    draw_mug(c, mug_start, TABLE_Y, 0, 1, max(0.01, pop))
            elif t < dr["leave"]:
                p = (t - dr["swipe"] - 0.06) / (dr["leave"] - dr["swipe"] - 0.06)
                x = mug_start + (TABLE_X1 + MUG_W * 0.2 - mug_start) * ease(p)
                draw_mug(c, x, TABLE_Y, 0.15 * p)
            else:
                tf = t - dr["leave"]
                x = TABLE_X1 + MUG_W * 0.2 + dr["vx"] * tf
                y = TABLE_Y + 0.5 * G * tf * tf
                # shadow growing on floor
                p = min(1, (y - TABLE_Y) / (FLOOR_Y - TABLE_Y))
                soft_shadow(c, x, FLOOR_Y + 6, 30 + 40 * p, 6 + 6 * p, 0.25 + 0.4 * p)
                for gk in (3, 2, 1):
                    tg = max(0.0, tf - gk * 0.022)
                    draw_mug(c, TABLE_X1 + MUG_W * 0.2 + dr["vx"] * tg, TABLE_Y + 0.5 * G * tg * tg,
                             0.15 + dr["spin"] * 0.15 * tg, 0.12 * (4 - gk))
                # motion streaks
                c.set_line_width(3); rgb(c, (255, 255, 255), 0.25)
                for dx in (-20, 0, 20):
                    c.move_to(x + dx, y - MUG_H - 10); c.line_to(x + dx, y - MUG_H - 10 - 60 * p); c.stroke()
                draw_mug(c, x, y, 0.15 + dr["spin"] * 0.15 * tf)
        else:
            k2 = t - dr["impact"]
            ix = TABLE_X1 + MUG_W * 0.2 + dr["vx"] * (dr["impact"] - dr["leave"])
            if k2 < 1e-6:
                draw_mug(c, ix, FLOOR_Y, 0.15 + dr["spin"] * 0.15 * (dr["impact"] - dr["leave"]))
            else:
                lst, cracks = shards[k]
                bounce = 34 * math.sin(math.pi * k2 / 0.24) if k2 < 0.24 else 0
                soft_shadow(c, ix, FLOOR_Y + 6, 80, 9, 0.5)
                c.save(); c.translate(ix, FLOOR_Y - 9 - bounce); c.rotate(0.06 * math.sin(k2 * 30) if k2 < 0.24 else 0)
                rrect(c, -MUG_H / 2, -9, MUG_H, 18, 6); rgb(c, (28, 28, 34)); c.fill()
                c.rectangle(-MUG_H / 2 + 6, -9, MUG_H - 12, 3); rgb(c, (140, 110, 230)); c.fill()
                c.restore()
                for sd in lst:
                    x = ix + sd["vx"] * k2
                    y = FLOOR_Y - 20 + sd["vy"] * k2 + 0.5 * G * k2 * k2
                    if y > FLOOR_Y + 4:
                        y = FLOOR_Y + 4
                    c.save(); c.translate(x, y); c.rotate(sd["rot"] * k2)
                    c.move_to(*sd["pts"][0])
                    for p_ in sd["pts"][1:]:
                        c.line_to(*p_)
                    c.close_path(); rgb(c, sd["col"]); c.fill(); c.restore()
                pop = ease_out_back((k2 - 0.04) / 0.22)
                if pop > 0.02:
                    icx = min(930, max(250, ix + 120))
                    icy = FLOOR_Y - 320
                    c.set_line_width(5); rgb(c, (255, 255, 255), 0.8)
                    c.move_to(ix + 10, FLOOR_Y - 24); c.line_to(icx - 60 * pop, icy + 90 * pop); c.stroke()
                    draw_cracked_inset(c, icx, icy, pop, cracks)
                for j in range(6):
                    ang = math.pi + (j + 0.5) / 6 * math.pi
                    px = ix + math.cos(ang) * (30 + 220 * k2)
                    py = FLOOR_Y + math.sin(ang) * 40 * k2 - 10
                    rgb(c, (230, 210, 190), max(0, 0.35 - k2 * 0.8))
                    c.new_sub_path(); c.arc(px, py, 14 + 40 * k2, 0, 2 * math.pi); c.fill()
                # impact flash ring
                if k2 < 0.18:
                    c.set_line_width(5); rgb(c, (255, 230, 180), 1 - k2 / 0.18)
                    ell(c, ix, FLOOR_Y, 40 + 500 * k2, 8 + 90 * k2); c.stroke()
        draw_cat(c, CAT_X, TABLE_Y, mood, paw, t)
        scene = room.copy()
        scene.alpha_composite(s2pil(s))
        k2 = t - dr["impact"]
        if 0 < k2 < 0.22:
            amp = 14 * (1 - k2 / 0.22)
            sx, sy = int(amp * math.sin(k2 * 140)), int(amp * math.cos(k2 * 110))
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            img.alpha_composite(scene, (sx, sy))
        else:
            img = scene
        img.alpha_composite(vig)
        img.alpha_composite(meter(k, N_DROPS, ms, label="DROP"))
        enc.write(img)

    # ---------------- audio ----------------
    mix = Mix(TOTAL, seed=17)
    r = mix.rng
    beat = 60 / 92
    t = 0.0
    i = 0
    chords = [(45, 52, 57, 60), (41, 48, 53, 57), (43, 50, 55, 59), (40, 47, 52, 55)]
    while t < TOTAL - 0.2:
        if i % 4 == 0:
            mix.add(pad_note([midi(x) for x in chords[(i // 4) % 4]], min(beat * 4, TOTAL - t), 0.10, 1000), t)
        mix.add(sfx_kick(0.3) if i % 2 == 0 else sfx_snare(r, 0.1), t)
        mix.add(sfx_hat(r, 0.05), t + beat / 2)
        t += beat
        i += 1

    def shatter():
        n = int(0.7 * SR)
        tq = np.arange(n) / SR
        y = hp(r.standard_normal(n), 2500) * np.exp(-tq / 0.05) * 0.9
        y += lp(r.standard_normal(n), 400) * np.exp(-tq / 0.04) * 0.8
        y += sfx_kick(0.6)[:n] if len(sfx_kick()) >= n else np.pad(sfx_kick(0.6), (0, n - len(sfx_kick())))
        for _ in range(26):
            st = int(r.uniform(0, 0.4) * SR)
            fq = r.uniform(2500, 7000)
            ln = int(0.08 * SR)
            if st + ln < n:
                tt_ = np.arange(ln) / SR
                y[st:st + ln] += np.sin(2 * np.pi * fq * tt_) * np.exp(-tt_ / 0.012) * r.uniform(0.15, 0.4)
        return y / np.abs(y).max()

    def meow():
        dur = 0.38
        tq = tt(dur)
        f0 = 480 + 330 * np.sin(np.pi * tq / dur) ** 0.7 - 80 * tq / dur
        ph = np.cumsum(f0) / SR
        saw = 2 * (ph % 1) - 1
        y = bp(saw, 600, 900) * 1.0 + bp(saw, 1100, 1600) * 0.8 + bp(saw, 2400, 3200) * 0.4
        e = np.sin(np.pi * tq / dur) ** 0.6
        return y / np.abs(y).max() * e

    for dr in drops:
        mix.add(sfx_pop(r, 600, 0.25), dr["appear"])
        mix.add(sfx_whoosh(r, 0.2, 600, 5000, 0.35), dr["swipe"])
        mix.add(sfx_whoosh(r, dr["impact"] - dr["leave"], 300, 2500, 0.2), dr["leave"])
        mix.add(shatter() * 0.75, dr["impact"], pan=r.uniform(-0.2, 0.3))
        if dr["meow"]:
            mix.add(meow() * 0.3, dr["swipe"] - 0.3, pan=-0.3)
    mix.save(WAV)
    enc.finish(WAV)
    return [(round(dr["impact"], 3)) for dr in drops], TOTAL


if __name__ == "__main__":
    print(main())
