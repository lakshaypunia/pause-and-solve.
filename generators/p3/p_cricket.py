"""Pause challenge: pause the frame the ball hits the stumps. Deliveries vary and get harder."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import meter, HQEncoder, soft_shadow, vignette, fr

OUT = ROOT + "/p3/out7/Pause 4 - cricket stumps (one chance).mp4"
WAV = ROOT + "/p3/out7/pause4.wav"
GROUND_Y = 1180
STUMP_X = 800
X0, Y0 = -40, 760
BALL_R = 20
# (name, flight seconds, bounce x, hit height above ground, slow-ball warp, run-up wait)
DELIVERIES = [
    ("SLOWER BALL", 0.78, 500, 160, 0.65, 2.25),
]
KMH = {"MEDIUM PACE": 128, "FAST": 147, "SPIN": 84, "YORKER": 151, "SLOWER BALL": 109, "EXPRESS 160": 160}


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def plan():
    rounds = []
    t = 0.0
    for k, (name, flight, xb, hh, warp, wait) in enumerate(DELIVERIES):
        start = t
        release = start + 0.15 + wait
        impact = fr(release + flight)
        release = impact - flight
        rounds.append(dict(name=name, start=start, release=release, impact=impact, flight=flight, xb=xb, hh=hh,
                           warp=warp, end=impact + 1.0, seed=1000 + k))
        t = impact + 1.0
    return rounds, t


def ball_pos(rd, t):
    u = min(1.0, max(0.0, (t - rd["release"]) / rd["flight"]))
    if rd["warp"] > 0:   # slower ball: floats, then dips late
        u = u - rd["warp"] * 0.18 * math.sin(math.pi * u)
    u = min(1.0, max(0.0, u))
    xs = STUMP_X - 30
    x = X0 + (xs - X0) * u
    yg = GROUND_Y - BALL_R
    xb = min(rd["xb"], xs)
    if x <= xb:
        q = (x - X0) / (xb - X0)
        y = Y0 + (yg - Y0) * q * q
    else:
        q = (x - xb) / max(1e-6, (xs - xb))
        y = yg - rd["hh"] * math.sin(math.pi / 2 * q)
    if rd["name"] == "SPIN" and x > xb:
        y += 6 * math.sin(q * 9)  # a little wobble after it grips
    return x, y, u


def stadium(rng):
    s, c = surf()
    sky = cairo.LinearGradient(0, 0, 0, 900)
    sky.add_color_stop_rgb(0, 0.03, 0.04, 0.12); sky.add_color_stop_rgb(1, 0.10, 0.14, 0.30)
    c.rectangle(0, 0, W, 900); c.set_source(sky); c.fill()
    # floodlights
    for fx in (110, 970):
        c.set_line_width(14); rgb(c, (40, 44, 60)); c.move_to(fx, 900); c.line_to(fx, 520); c.stroke()
        c.rectangle(fx - 60, 470, 120, 56); rgb(c, (60, 64, 84)); c.fill()
        for k in range(4):
            c.new_sub_path(); c.arc(fx - 42 + k * 28, 498, 10, 0, 2 * math.pi); rgb(c, (255, 250, 220)); c.fill()
        g = cairo.RadialGradient(fx, 498, 10, fx, 498, 380)
        g.add_color_stop_rgba(0, 1, 0.98, 0.85, 0.35); g.add_color_stop_rgba(1, 1, 0.98, 0.85, 0)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    # crowd
    for _ in range(1600):
        x, y = rng.uniform(0, W), rng.uniform(760, 880)
        col = [(240, 90, 90), (90, 160, 255), (255, 220, 80), (255, 255, 255), (120, 220, 140), (40, 40, 60)][int(rng.integers(6))]
        rgb(c, col, rng.uniform(0.3, 0.8)); c.new_sub_path(); c.arc(x, y, rng.uniform(2, 4), 0, 2 * math.pi); c.fill()
    # boundary board
    c.rectangle(0, 880, W, 46); rgb(c, (20, 24, 40)); c.fill()
    c.rectangle(0, 880, W, 4); rgb(c, (255, 214, 0)); c.fill()
    # grass with mowing stripes
    for k in range(10):
        y0 = 926 + k * 48
        c.rectangle(0, y0, W, 48); rgb(c, (46, 140, 70) if k % 2 == 0 else (40, 126, 62)); c.fill()
    c.rectangle(0, 1406, W, H - 1406); rgb(c, (34, 110, 54)); c.fill()
    # pitch strip
    c.rectangle(0, GROUND_Y - 6, W, 40); rgb(c, (196, 168, 112)); c.fill()
    c.rectangle(0, GROUND_Y - 6, W, 5); rgb(c, (220, 196, 140)); c.fill()
    # crease
    c.rectangle(STUMP_X - 70, GROUND_Y - 6, 6, 40); rgb(c, (255, 255, 255), 0.9); c.fill()
    lay = s2pil(s)
    d = ImageDraw.Draw(lay)
    d.text((W / 2, 903), "0 MS CHALLENGE  ·  0 MS CHALLENGE  ·  0 MS CHALLENGE", font=font("poppins_b", 24), fill=(255, 214, 0), anchor="mm")
    return lay


def draw_stumps(c, k2, seed):
    r = np.random.default_rng(seed)
    base = GROUND_Y
    flying = k2 > 1e-6
    for i, dx in enumerate((-13, 0, 13)):
        x = STUMP_X + dx
        ang, ox, oy = 0, 0, 0
        if flying:
            ang = (0.5 + 0.5 * i) * min(1, k2 * 5) * (1 if i != 1 else 1.4)
            ox = 120 * k2 * (1 + i * 0.4)
        c.save(); c.translate(x + ox, base); c.rotate(ang)
        c.rectangle(-7, -240, 14, 240)
        g = cairo.LinearGradient(-7, 0, 7, 0)
        g.add_color_stop_rgb(0, 0.85, 0.78, 0.62); g.add_color_stop_rgb(0.5, 0.99, 0.95, 0.85); g.add_color_stop_rgb(1, 0.78, 0.70, 0.55)
        c.set_source(g); c.fill(); c.restore()
    # bails
    for j in range(2):
        if flying:
            vx = 280 + 180 * j
            vy = -620 - 140 * j
            bx = STUMP_X - 8 + j * 16 + vx * k2
            by = base - 248 + vy * k2 + 0.5 * 2600 * k2 * k2
            rot = (8 + 5 * j) * k2
        else:
            bx, by, rot = STUMP_X - 8 + j * 16, base - 248, 0
        c.save(); c.translate(bx, by); c.rotate(rot)
        c.rectangle(-14, -4, 28, 8); rgb(c, (240, 220, 170)); c.fill(); c.restore()


def draw_ball(c, x, y, trail):
    for k, (tx, ty) in enumerate(trail):
        rgb(c, (255, 200, 200), 0.10 + 0.06 * k)
        c.new_sub_path(); c.arc(tx, ty, BALL_R * (0.6 + 0.1 * k), 0, 2 * math.pi); c.fill()
    g = cairo.RadialGradient(x - 4, y - 5, 2, x, y, BALL_R)
    g.add_color_stop_rgb(0, 0.95, 0.35, 0.30); g.add_color_stop_rgb(1, 0.55, 0.05, 0.05)
    c.new_sub_path(); c.arc(x, y, BALL_R, 0, 2 * math.pi); c.set_source(g); c.fill()
    c.set_line_width(2); rgb(c, (255, 240, 220), 0.9)
    c.new_sub_path(); c.arc(x, y, BALL_R * 0.75, -1.2, 1.2); c.stroke()


def main():
    os.makedirs(ROOT + "/p3/out7", exist_ok=True)
    rng = np.random.default_rng(4444)
    rounds, TOTAL = plan()
    base = stadium(rng).convert("RGBA")
    d = ImageDraw.Draw(base)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for (txt, y) in (("Pause when the ball", 225), ("hits the STUMPS!", 315)):
        sd.text((W / 2 + 4, y + 5), txt, font=font("archivo", 72), fill=(0, 0, 0, 200), anchor="mm")
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.text((W / 2, 225), "Pause when the ball", font=font("archivo", 72), fill=(255, 255, 255), anchor="mm")
    f = font("archivo", 72)
    a, b = "hits the ", "STUMPS!"
    wa, wb = text_w(d, a, f), text_w(d, b, f)
    x0 = W / 2 - (wa + wb) / 2
    d.text((x0, 315), a, font=f, fill=(255, 255, 255), anchor="lm")
    d.text((x0 + wa, 315), b, font=f, fill=(255, 214, 0), anchor="lm")
    d.text((W / 2, 405), "ONE chance. 0 ms or nothing.", font=font("poppins_b", 42), fill=(160, 210, 255), anchor="mm")
    d.text((W / 2, 1600), "0 ms challenge  ·  comment your best score", font=font("poppins_m", 32), fill=(190, 230, 200), anchor="mm")
    vig = vignette(0.45)

    enc = HQEncoder(OUT)
    for fi in range(int(round(TOTAL * FPS))):
        t = fi / FPS
        k = max(i for i, rd in enumerate(rounds) if rd["start"] <= t + 1e-9)
        rd = rounds[k]
        ms = (t - rd["impact"]) * 1000
        if abs(ms) < 0.5:
            ms = 0.0
        k2 = t - rd["impact"]
        s, c = surf()
        draw_stumps(c, max(0.0, k2) if k2 > 1e-6 else 0.0, rd["seed"])
        if rd["release"] <= t <= rd["impact"] + 1e-6:
            x, y, u = ball_pos(rd, t)
            soft_shadow(c, x, GROUND_Y + 2, 24, 6, 0.5 * (0.4 + 0.6 * u))
            trail = [ball_pos(rd, t - dt)[:2] for dt in (0.05, 0.035, 0.02)] if t - rd["release"] > 0.05 else []
            draw_ball(c, x, y, trail)
        elif k2 > 1e-6:
            # ball deflects back off the stumps
            x = STUMP_X - 30 - 160 * k2
            y = GROUND_Y - BALL_R - rd["hh"] - 200 * k2 + 0.5 * 2600 * k2 * k2
            y = min(y, GROUND_Y - BALL_R)
            draw_ball(c, x, y, [])
            if k2 < 0.2:
                c.set_line_width(6); rgb(c, (255, 240, 200), 1 - k2 / 0.2)
                c.new_sub_path(); c.arc(STUMP_X, GROUND_Y - rd["hh"] - 20, 40 + 480 * k2, 0, 2 * math.pi); c.stroke()
        scene = base.copy()
        scene.alpha_composite(s2pil(s))
        dd = ImageDraw.Draw(scene)
        # broadcast lower-left: delivery type + speed
        dd.rounded_rectangle((40, 470, 420, 540), 12, fill=(10, 14, 30, 220))
        dd.rectangle((40, 470, 52, 540), fill=(255, 214, 0))
        dd.text((70, 505), rd["name"], font=font("poppins_b", 34), fill=(255, 255, 255), anchor="lm")
        if t >= rd["release"]:
            dd.rounded_rectangle((W - 300, 470, W - 40, 540), 12, fill=(10, 14, 30, 220))
            dd.text((W - 170, 505), f"{KMH[rd['name']]} km/h", font=font("poppins_b", 36), fill=(255, 214, 0), anchor="mm")
        elif t > rd["start"]:
            if int(t * 4) % 2 == 0:
                dd.text((W / 2, 1100), "bowler running in…", font=font("poppins_m", 34), fill=(230, 245, 230), anchor="mm")
        if 1e-6 < k2 < 0.55:
            sc = ease_out_back(k2 / 0.18)
            al = int(255 * min(1, (0.55 - k2) / 0.15))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((W / 2 - 40, 1010), "BOWLED!", font=font("archivo", max(8, int(120 * sc))),
                                     fill=(255, 255, 255, al), anchor="mm", stroke_width=10, stroke_fill=(200, 30, 40, al))
            scene.alpha_composite(lay)
        if 1e-6 < k2 < 0.2:
            amp = 12 * (1 - k2 / 0.2)
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            img.alpha_composite(scene, (int(amp * math.sin(k2 * 150)), int(amp * math.cos(k2 * 120))))
        else:
            img = scene
        img.alpha_composite(vig)
        img.alpha_composite(meter(k, len(rounds), ms, label="ONE CHANCE", y0=1340))
        enc.write(img)

    # ---------------- audio ----------------
    mix = Mix(TOTAL, seed=44)
    r = mix.rng
    n = int(TOTAL * SR)
    crowd = bp(r.standard_normal(n), 300, 2500)
    crowd *= 0.6 + 0.4 * np.abs(lp(r.standard_normal(n), 2) * 4).clip(0, 1)
    mix.add(crowd / np.abs(crowd).max() * 0.12, 0.0)
    mix.add(sfx_boom(r, 0.6)[: int(0.6 * SR)], 0.0)
    for rd in rounds:
        # run-up footsteps that speed up
        tstep = rd["start"] + 0.1
        gap = 0.22
        while tstep < rd["release"] - 0.05:
            mix.add(lp(sfx_kick(0.25), 500), tstep)
            tstep += gap
            gap = max(0.1, gap * 0.85)
        mix.add(sfx_whoosh(r, min(0.4, rd["flight"]), 800, 6000, 0.35), rd["release"])
        # bounce 'thock'
        xs = STUMP_X - 30
        xb = min(rd["xb"], xs)
        ub = (xb - X0) / (xs - X0)
        if xb < xs - 5:
            tb = tt(0.08)
            th = np.sin(2 * np.pi * 420 * tb) * np.exp(-tb / 0.015) + 0.5 * r.standard_normal(len(tb)) * np.exp(-tb / 0.004)
            mix.add(th * 0.35, rd["release"] + rd["flight"] * ub)
        # stumps clatter + crowd roar
        tc = tt(0.4)
        clack = sum(np.sin(2 * np.pi * f0 * tc) * np.exp(-tc / 0.03) for f0 in (880, 1320, 1760)) / 3
        clack += 0.6 * hp(r.standard_normal(len(tc)), 2000) * np.exp(-tc / 0.02)
        mix.add(clack * 0.9, rd["impact"])
        mix.add(sfx_kick(0.5), rd["impact"])
        tr = tt(1.0)
        roar = bp(r.standard_normal(len(tr)), 400, 3500) * np.minimum(1, tr / 0.12) * np.exp(-tr / 0.5)
        mix.add(roar * 0.35, rd["impact"] + 0.03)
    mix.save(WAV)
    enc.finish(WAV)
    return [(rd["name"], rd["impact"]) for rd in rounds], TOTAL


if __name__ == "__main__":
    print(main())
