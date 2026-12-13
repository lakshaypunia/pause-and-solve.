"""Pause challenge: pause the frame the car hits the wall. Brake fake-outs make it hard."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *
from pause_kit import meter, HQEncoder, soft_shadow, vignette, fr

OUT = ROOT + "/p3/out7/Pause 6 - car crash (short).mp4"
WAV = ROOT + "/p3/out7/pause6.wav"
ROAD_Y = 1185
WALL_X = 820
CAR_L = 300
START_X = 330
# speed keypoints (seconds since round start, px/s); the car drives until it reaches the wall
_P = [
    ("FAKE BRAKE", 0.3, [(0, 950), (0.35, 950), (0.6, 60), (0.95, 60), (1.25, 1200)]),
    ("FULL SPEED", 0.5, [(0, 1250), (1, 1350)]),
    ("CREEP… THEN BOOST", 0.3, [(0, 260), (0.9, 260), (1.05, 1600)]),
    ("INSANE", 0.4, [(0, 1900), (1, 2000)]),
]
# idle (engine revving, not moving) for a random moment before each run
PROFILES = [(n, [(0, 0), (w, 0)] + [(w + 0.001 + t, v) for t, v in prof]) for n, w, prof in _P]


def rgb(c, col, a=1.0):
    c.set_source_rgba(col[0] / 255, col[1] / 255, col[2] / 255, a)


def speed_at(prof, t):
    ks = prof
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return ks[-1][1]


def simulate(prof, dt=1 / 1200):
    xs, vs, t, x = [0.0], [speed_at(prof, 0)], 0.0, START_X
    traj = [(0.0, x, speed_at(prof, 0))]
    while x < WALL_X:
        v = speed_at(prof, t)
        x += v * dt
        t += dt
        traj.append((t, x, v))
    return traj, t


def plan():
    rounds = []
    t = 0.0
    for k, (name, prof) in enumerate(PROFILES):
        traj, dur = simulate(prof)
        start = t + 0.15
        impact = fr(start + dur)
        start = impact - dur
        rounds.append(dict(name=name, start=start, impact=impact, traj=traj, dur=dur, seed=900 + k, appear=t))
        t = impact + 0.45
    return rounds, t


def state(rd, t):
    tt_ = min(rd["dur"], max(0.0, t - rd["start"]))
    tr = rd["traj"]
    i = min(len(tr) - 1, int(tt_ / rd["dur"] * (len(tr) - 1)))
    _, x, v = tr[i]
    vprev = tr[max(0, i - 60)][2]
    braking = v < vprev - 30
    return x, v, braking, tt_


def draw_car(c, xf, wheel_ang, braking, crush=0.0):
    y = ROAD_Y
    L = CAR_L * (1 - crush)
    x0 = xf - L
    soft_shadow(c, xf - L / 2, y + 4, L * 0.55, 14, 0.5)
    # body
    c.move_to(x0 + 10, y - 40)
    c.line_to(x0 + 6, y - 92)
    c.curve_to(x0 + 20, y - 104, x0 + 60, y - 106, x0 + 80, y - 108)
    c.line_to(x0 + L * 0.33, y - 160)
    c.line_to(x0 + L * 0.68, y - 160)
    c.line_to(x0 + L * 0.82, y - 112)
    c.curve_to(xf - 10, y - 104, xf, y - 90, xf, y - 64)
    c.line_to(xf - 4, y - 40)
    c.close_path()
    g = cairo.LinearGradient(0, y - 160, 0, y - 40)
    g.add_color_stop_rgb(0, 0.95, 0.28, 0.25); g.add_color_stop_rgb(1, 0.70, 0.10, 0.10)
    c.set_source(g); c.fill()
    # windows
    c.move_to(x0 + L * 0.36, y - 150); c.line_to(x0 + L * 0.49, y - 150); c.line_to(x0 + L * 0.49, y - 114); c.line_to(x0 + L * 0.27, y - 114)
    c.close_path(); rgb(c, (170, 220, 250)); c.fill()
    c.move_to(x0 + L * 0.52, y - 150); c.line_to(x0 + L * 0.66, y - 150); c.line_to(x0 + L * 0.77, y - 114); c.line_to(x0 + L * 0.52, y - 114)
    c.close_path(); rgb(c, (170, 220, 250)); c.fill()
    # stripe, lights
    c.rectangle(x0 + 20, y - 82, L - 40, 8); rgb(c, (255, 255, 255), 0.85); c.fill()
    c.rectangle(xf - 16, y - 84, 14, 14); rgb(c, (255, 245, 190)); c.fill()
    c.rectangle(x0 + 4, y - 88, 12, 16); rgb(c, (255, 40, 40) if braking else (130, 20, 20)); c.fill()
    if braking:
        gr = cairo.RadialGradient(x0 + 8, y - 80, 2, x0 + 8, y - 80, 70)
        gr.add_color_stop_rgba(0, 1, 0.15, 0.1, 0.7); gr.add_color_stop_rgba(1, 1, 0.15, 0.1, 0)
        c.new_sub_path(); c.arc(x0 + 8, y - 80, 70, 0, 2 * math.pi); c.set_source(gr); c.fill()
    # wheels
    for wx in (x0 + 66, xf - 66 * (1 - crush * 0.5)):
        c.new_sub_path(); c.arc(wx, y - 32, 34, 0, 2 * math.pi); rgb(c, (24, 24, 28)); c.fill()
        c.new_sub_path(); c.arc(wx, y - 32, 18, 0, 2 * math.pi); rgb(c, (180, 184, 196)); c.fill()
        c.set_line_width(4); rgb(c, (90, 94, 104))
        for s_ in range(5):
            a = wheel_ang + s_ * 2 * math.pi / 5
            c.move_to(wx, y - 32); c.line_to(wx + math.cos(a) * 17, y - 32 + math.sin(a) * 17); c.stroke()


def background(rng):
    s, c = surf()
    sky = cairo.LinearGradient(0, 0, 0, ROAD_Y)
    sky.add_color_stop_rgb(0, 0.98, 0.62, 0.36); sky.add_color_stop_rgb(0.55, 0.96, 0.42, 0.42); sky.add_color_stop_rgb(1, 0.36, 0.22, 0.42)
    c.rectangle(0, 0, W, ROAD_Y); c.set_source(sky); c.fill()
    c.new_sub_path(); c.arc(300, 760, 110, 0, 2 * math.pi); rgb(c, (255, 230, 170), 0.9); c.fill()
    for layer, (col, hmin, hmax) in enumerate((((90, 50, 90), 160, 380), ((54, 32, 62), 100, 260))):
        x = -20
        while x < W:
            w = rng.uniform(60, 140); h = rng.uniform(hmin, hmax)
            c.rectangle(x, ROAD_Y - 120 - h, w, h + 120); rgb(c, col); c.fill()
            if layer == 1:
                for wy in range(int(ROAD_Y - 100 - h), int(ROAD_Y - 130), 34):
                    for wx in range(int(x + 10), int(x + w - 14), 26):
                        if rng.random() < 0.45:
                            c.rectangle(wx, wy, 12, 16); rgb(c, (255, 210, 120), 0.7); c.fill()
            x += w + rng.uniform(4, 20)
    # road
    c.rectangle(0, ROAD_Y - 10, W, H - ROAD_Y + 10); rgb(c, (44, 44, 50)); c.fill()
    c.rectangle(0, ROAD_Y - 10, W, 8); rgb(c, (80, 80, 88)); c.fill()
    for x in range(-40, W, 160):
        c.rectangle(x, ROAD_Y + 70, 90, 12); rgb(c, (240, 220, 120)); c.fill()
    c.rectangle(0, ROAD_Y + 180, W, H); rgb(c, (34, 34, 40)); c.fill()
    # brick wall
    bw, bh = 56, 28
    for row in range(12):
        yy = ROAD_Y - 10 - (row + 1) * bh
        off = (row % 2) * bw / 2
        x = WALL_X - off
        while x < WALL_X + 230:
            x0 = max(x, WALL_X)
            x1 = min(x + bw - 3, WALL_X + 230)
            if x1 > x0:
                c.rectangle(x0, yy, x1 - x0, bh - 3)
                rgb(c, (176 + rng.integers(-14, 14), 74 + rng.integers(-10, 10), 52)); c.fill()
            x += bw
    c.rectangle(WALL_X - 6, ROAD_Y - 10 - 12 * bh - 12, 242, 14); rgb(c, (120, 110, 105)); c.fill()
    return s2pil(s)


def main():
    os.makedirs(ROOT + "/p3/out7", exist_ok=True)
    rng = np.random.default_rng(6666)
    rounds, TOTAL = plan()
    bg = background(rng).convert("RGBA")
    d = ImageDraw.Draw(bg)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = font("archivo", 76)
    ImageDraw.Draw(sh).text((W / 2 + 4, 235), "Pause before it", font=f, fill=(0, 0, 0, 180), anchor="mm")
    ImageDraw.Draw(sh).text((W / 2 + 4, 330), "CRASHES!", font=font("archivo", 96), fill=(0, 0, 0, 180), anchor="mm")
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.text((W / 2, 230), "Pause before it", font=f, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 325), "CRASHES!", font=font("archivo", 96), fill=(255, 230, 60), anchor="mm", stroke_width=6, stroke_fill=(60, 20, 40))
    d.text((W / 2, 425), "it brakes… then it doesn't", font=font("poppins_b", 42), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1600), "0 ms challenge  ·  comment your best score", font=font("poppins_m", 32), fill=(200, 200, 215), anchor="mm")
    vig = vignette(0.45)

    skid = {}
    enc = HQEncoder(OUT)
    for fi in range(int(round(TOTAL * FPS))):
        t = fi / FPS
        k = max(i for i, rd in enumerate(rounds) if rd["appear"] <= t + 1e-9)
        rd = rounds[k]
        ms = (t - rd["impact"]) * 1000
        if abs(ms) < 0.5:
            ms = 0.0
        k2 = t - rd["impact"]
        s, c = surf()
        marks = skid.setdefault(k, [])
        if k2 <= 1e-6:
            x, v, braking, tt_ = state(rd, t)
            if braking and v > 40:
                marks.append(x - CAR_L + 66)
            for mx in marks:
                c.rectangle(mx - 20, ROAD_Y - 6, 40, 6); rgb(c, (15, 15, 18), 0.6); c.fill()
            ang = (x - START_X) / 34
            draw_car(c, x, ang, braking)
            if v > 900:
                c.set_line_width(4); rgb(c, (255, 255, 255), 0.35)
                for j in range(4):
                    yy = ROAD_Y - 60 - j * 26
                    c.move_to(x - CAR_L - 30 - j * 20, yy); c.line_to(x - CAR_L - 120 - j * 30, yy); c.stroke()
        else:
            for mx in marks:
                c.rectangle(mx - 20, ROAD_Y - 6, 40, 6); rgb(c, (15, 15, 18), 0.6); c.fill()
            crush = min(0.16, k2 * 2.0)
            draw_car(c, WALL_X - 40 * min(1, k2 * 6), 0, False, crush)
            r = np.random.default_rng(rd["seed"])
            for j in range(18):
                ang = r.uniform(-2.6, -0.4)
                sp = r.uniform(300, 900)
                bx = WALL_X + 20 + math.cos(ang) * sp * k2 * (0.6 if j % 2 else 1)
                by = ROAD_Y - 110 + math.sin(ang) * sp * k2 + 1500 * k2 * k2
                by = min(by, ROAD_Y - 10)
                c.save(); c.translate(bx, by); c.rotate(r.uniform(-8, 8) * k2)
                c.rectangle(-16, -8, 32, 16); rgb(c, (176, 74, 52)); c.fill(); c.restore()
            for j in range(8):
                rgb(c, (200, 190, 185), max(0, 0.5 - k2 * 0.7))
                c.new_sub_path(); c.arc(WALL_X - 20 + r.uniform(-60, 60) * (1 + k2 * 4), ROAD_Y - 100 - r.uniform(0, 80) * (1 + k2 * 3),
                                        30 + 90 * k2, 0, 2 * math.pi); c.fill()
            if k2 < 0.15:
                c.set_line_width(7); rgb(c, (255, 250, 220), 1 - k2 / 0.15)
                c.new_sub_path(); c.arc(WALL_X, ROAD_Y - 100, 40 + 600 * k2, 0, 2 * math.pi); c.stroke()
        scene = bg.copy()
        scene.alpha_composite(s2pil(s))
        dd = ImageDraw.Draw(scene)
        dd.rounded_rectangle((40, 500, 40 + 26 + text_w(dd, rd["name"], font("poppins_b", 32)) + 30, 562), 12, fill=(20, 16, 30, 210))
        dd.text((66, 531), rd["name"], font=font("poppins_b", 32), fill=(255, 230, 60), anchor="lm")
        if 1e-6 < k2 < 0.55:
            sc = ease_out_back(k2 / 0.16)
            al = int(255 * min(1, (0.55 - k2) / 0.15))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((W / 2 - 60, 880), "CRASH!", font=font("archivo", max(8, int(150 * sc))), fill=(255, 255, 255, al),
                                     anchor="mm", stroke_width=12, stroke_fill=(220, 40, 40, al))
            scene.alpha_composite(lay)
        if 1e-6 < k2 < 0.25:
            amp = 18 * (1 - k2 / 0.25)
            img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            img.alpha_composite(scene, (int(amp * math.sin(k2 * 150)), int(amp * math.cos(k2 * 120))))
        else:
            img = scene
        img.alpha_composite(vig)
        img.alpha_composite(meter(k, len(rounds), ms, label="CAR", y0=1340))
        enc.write(img)

    # ---------------- audio: engine follows speed, screech on brakes ----------------
    mix = Mix(TOTAL, seed=66)
    r = mix.rng
    n = int(TOTAL * SR)
    tq = np.arange(n) / SR
    spd = np.zeros(n)
    brk = np.zeros(n)
    for rd in rounds:
        a = int(rd["start"] * SR)
        b = int(rd["impact"] * SR)
        for i in range(a, b, 200):
            x, v, braking, _ = state(rd, i / SR)
            spd[i:i + 200] = v
            brk[i:i + 200] = 1.0 if (braking and v > 40) else 0.0
    spd = lp(spd, 6)
    brk = lp(brk, 20).clip(0, 1)
    f0 = 45 + spd * 0.09
    ph = np.cumsum(f0) / SR
    eng = (2 * (ph % 1) - 1) + 0.5 * np.sin(2 * np.pi * ph * 2)
    eng = lp(eng, 900) * (spd > 1) * (0.4 + spd / 2500)
    mix.add(eng / (np.abs(eng).max() + 1e-9) * 0.35, 0)
    scr = bp(r.standard_normal(n), 2200, 4200) + 0.4 * np.sin(2 * np.pi * 2900 * tq)
    mix.add(scr * brk * 0.18, 0)
    mix.add(sfx_boom(r, 0.6)[: int(0.6 * SR)], 0.0)
    for rd in rounds:
        mix.add(sfx_boom(r, 0.9), rd["impact"])
        tc = tt(0.6)
        clang = sum(np.sin(2 * np.pi * f1 * tc) * np.exp(-tc / 0.12) for f1 in (310, 467, 731)) / 3
        mix.add(clang * 0.5, rd["impact"])
        glass = hp(r.standard_normal(len(tc)), 4000) * np.exp(-tc / 0.08)
        mix.add(glass * 0.3, rd["impact"] + 0.01)
    mix.save(WAV)
    enc.finish(WAV)
    return [(rd["name"], round(rd["impact"], 3)) for rd in rounds], TOTAL


if __name__ == "__main__":
    print(main())
