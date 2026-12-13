"""Hook 5: move ONE matchstick to fix 8+5=2. The countdown is a burning match."""
from psroot import ROOT
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from common import *
from pause_kit import HQEncoder, soft_shadow
from hook_kit import *
from match_solver import solutions, SEG

OUT = ROOT + "/p3/out6/Hook 7 - matchstick 5+3=7.mp4"
WAV = ROOT + "/p3/out6/hook7.wav"
EQ = "5+3=7"
T_H1, T_H2, T_UP = 5.0, 10.0, 15.0
TOTAL = 18.0
L = 112


def wood_bg(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = gaussian_filter(rng.standard_normal((H // 2, W // 2)), [0.6, 40])
    grain = np.kron(grain / np.abs(grain).max(), np.ones((2, 2)))[:H, :W]
    base = np.array([92, 58, 36], np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - 900) / H)
    light = np.clip(1.25 - r * 1.6, 0.35, 1.25)
    img = base * (light + grain * 0.18)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def stick(c, x0, y0, x1, y1, wob=0.0):
    ang = math.atan2(y1 - y0, x1 - x0) + wob
    ln = math.hypot(x1 - x0, y1 - y0)
    c.save(); c.translate(x0, y0); c.rotate(ang)
    # shadow
    c.rectangle(4, 6, ln, 14); c.set_source_rgba(0, 0, 0, 0.35); c.fill()
    g = cairo.LinearGradient(0, -8, 0, 8)
    g.add_color_stop_rgb(0, 0.95, 0.80, 0.55)
    g.add_color_stop_rgb(0.5, 0.88, 0.70, 0.44)
    g.add_color_stop_rgb(1, 0.70, 0.52, 0.30)
    c.rectangle(0, -7, ln - 10, 14); c.set_source(g); c.fill()
    # head at the far end
    c.save(); c.translate(ln - 8, 0); c.scale(16, 11)
    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    hg = cairo.RadialGradient(ln - 12, -4, 1, ln - 8, 0, 16)
    hg.add_color_stop_rgb(0, 0.95, 0.35, 0.28)
    hg.add_color_stop_rgb(1, 0.55, 0.08, 0.06)
    c.set_source(hg); c.fill()
    c.restore()


def seg_lines(ch, x, y):
    """return list of (x0,y0,x1,y1) with the head at (x1,y1)."""
    S = {
        "a": (x + 12, y, x + 12 + L, y), "b": (x + L + 24, y + 12 + L, x + L + 24, y + 12),
        "c": (x + L + 24, y + 2 * L + 36, x + L + 24, y + L + 36), "d": (x + 12, y + 2 * L + 48, x + 12 + L, y + 2 * L + 48),
        "e": (x, y + 2 * L + 36, x, y + L + 36), "f": (x, y + 12 + L, x, y + 12), "g": (x + 12, y + L + 24, x + 12 + L, y + L + 24),
    }
    return [S[s] for s in SEG[ch]]


def main():
    os.makedirs(ROOT + "/p3/out6", exist_ok=True)
    sols = solutions(EQ)
    assert len({s for s, _, _ in sols}) == 1
    answer = list(sols)[0][0]
    rng = np.random.default_rng(8686)
    base = wood_bg(rng)
    header(base, (18, 18, 22), "ENGINEERS ONLY  ·  15 SECONDS", "Move ONE", "MATCHSTICK", txt=(255, 255, 255),
           chip_bg=(255, 120, 40), chip_fg=(255, 255, 255), pill_bg=(255, 120, 40), pill_fg=(255, 255, 255), size=64)
    dw, opw, gap = L + 24, 116, 46
    total = 3 * dw + 2 * opw + 4 * gap
    x = (W - total) / 2
    top = 700
    lines = []
    for ch in EQ:
        if ch.isdigit():
            lines += seg_lines(ch, x, top)
            x += dw + gap
        else:
            cx, cy = x + opw / 2, top + L + 24
            if ch == "+":
                lines += [(cx - 56, cy, cx + 56, cy), (cx, cy + 56, cx, cy - 56)]
            elif ch == "-":
                lines += [(cx - 56, cy, cx + 56, cy)]
            elif ch == "=":
                lines += [(cx - 56, cy - 24, cx + 56, cy - 24), (cx - 56, cy + 24, cx + 56, cy + 24)]
            x += opw + gap
    phase = rng.uniform(0, 6.28, len(lines))
    d = ImageDraw.Draw(base)
    d.text((W / 2, 1150), "make the equation TRUE", font=font("poppins_b", 44), fill=(255, 230, 200), anchor="mm")

    enc = HQEncoder(OUT)
    MX0, MX1, MY = 150, 930, 1360
    for f in range(int(round(TOTAL * FPS))):
        t = f / FPS
        img = base.copy()
        s, c = surf()
        for i, ln in enumerate(lines):
            stick(c, *ln, wob=0.006 * math.sin(t * 2 + phase[i]))
        # burning-match countdown: wood burns from the right towards the head on the left
        p = min(1.0, t / T_UP)
        bx = MX1 - (MX1 - MX0 - 40) * p
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.rectangle(MX0, MY - 9, bx - MX0, 18)
        g = cairo.LinearGradient(0, MY - 9, 0, MY + 9)
        g.add_color_stop_rgb(0, 0.95, 0.80, 0.55); g.add_color_stop_rgb(1, 0.70, 0.52, 0.30)
        c.set_source(g); c.fill()
        c.save(); c.translate(MX0 - 6, MY); c.scale(22, 15); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.62, 0.1, 0.08); c.fill()
        if p < 1:
            # charred stub behind the flame
            c.set_source_rgba(0.12, 0.08, 0.06, 0.9)
            c.move_to(bx, MY); c.curve_to(bx + 30, MY - 6, bx + 50, MY - 20, bx + 70, MY - 34)
            c.set_line_width(10); c.stroke()
            # ember
            c.new_sub_path(); c.arc(bx, MY, 12, 0, 2 * math.pi); c.set_source_rgba(1, 0.45, 0.1, 0.9); c.fill()
            # flame
            fl = 1 + 0.15 * math.sin(t * 31) + 0.1 * math.sin(t * 17)
            for (rx, ry, col, a) in ((34, 70, (1, 0.45, 0.05), 0.85), (22, 50, (1, 0.75, 0.15), 0.95), (11, 28, (1, 0.97, 0.75), 1)):
                c.save(); c.translate(bx + 4, MY - ry * fl * 0.55); c.scale(rx, ry * fl * 0.6)
                c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
                c.set_source_rgba(*col, a); c.fill()
        img.alpha_composite(s2pil(s))
        if p < 1:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(gl).ellipse((bx - 120, MY - 160, bx + 120, MY + 60), fill=(255, 150, 40, 70))
            img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
            dd = ImageDraw.Draw(img)
            rem = T_UP - t
            dd.text((W / 2, MY + 80), f"{int(math.ceil(rem))}s", font=font("archivo", 56),
                    fill=(255, 230, 200) if rem > 3 else (255, 90, 70), anchor="mm")
        hints(img, t, "Only 2% solve it", "HINT: don't touch the + or =", "HINT 2: the stick stays in the same number",
              T_H1, T_H2, T_UP, intro_col=(255, 255, 255))
        if t >= T_UP:
            end_card(img, t - T_UP, "Comment the new equation", "(like 1+1=2)", "solved it? engineer brain", accent=(255, 160, 60))
        enc.write(img)

    mix = Mix(TOTAL, seed=85)
    r = mix.rng
    # match strike at frame 0: scratch + ignite whoosh (the hook sound)
    t1 = tt(0.25)
    scratch = bp(r.standard_normal(len(t1)), 1500, 7000) * np.sin(np.pi * t1 / 0.25) ** 0.5
    mix.add(scratch * 0.8, 0.0)
    t2 = tt(0.9)
    ign = (lp(r.standard_normal(len(t2)), 1800) * np.exp(-t2 / 0.35) + bp(r.standard_normal(len(t2)), 300, 1200) * np.exp(-t2 / 0.2))
    mix.add(ign / np.abs(ign).max() * 0.8, 0.18)
    mix.add(sfx_kick(0.6), 0.0)
    # fire crackle during the countdown
    n = int(T_UP * SR)
    crackle = lp(r.standard_normal(n), 900) * 0.05
    for _ in range(int(T_UP * 14)):
        st = int(r.uniform(0, T_UP) * SR)
        ln = int(0.006 * SR)
        if st + ln < n:
            crackle[st:st + ln] += r.standard_normal(ln) * np.exp(-np.arange(ln) / (0.0015 * SR)) * r.uniform(0.1, 0.4)
    mix.add(crackle, 0.0)
    tense_audio(mix, T_UP, T_H1, T_H2, root=42)
    t3 = tt(0.6)
    mix.add(hp(r.standard_normal(len(t3)), 2500) * np.exp(-t3 / 0.2) * 0.3, T_UP)
    mix.save(WAV)
    enc.finish(WAV)
    return answer


if __name__ == "__main__":
    print("answer", main())
