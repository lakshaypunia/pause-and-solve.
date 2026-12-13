from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from common import *

OUT = ROOT + "/p2/out/Puzzle 6 - tangled lines.mp4"
WAV = ROOT + "/p2/out/p6.wav"
T_DRAW0, T_DRAW1, T_CD1, TOTAL = 0.5, 3.0, 11.0, 13.0
STARTS_Y, ENDS_Y = 640, 1330
XS = [180, 420, 660, 900]
CHALK = (238, 238, 228)
YEL = (250, 226, 120)


def catmull(pts, per=60):
    pts = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = map(np.array, pts[i - 1:i + 3])
        for t in np.linspace(0, 1, per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(pts[-2]))
    return np.array(out)


def resample(poly, step=4.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(poly, axis=0).T))]
    s = np.arange(0, d[-1], step)
    return np.c_[np.interp(s, d, poly[:, 0]), np.interp(s, d, poly[:, 1])]


def gen_lines(rng):
    while True:
        perm = rng.permutation(4)
        if any(perm[i] == i for i in range(4)):
            continue
        lines = []
        for i in range(4):
            pts = [(XS[i], STARTS_Y + 20), (XS[i] + rng.uniform(-40, 40), STARTS_Y + 70)]
            k = 5
            for j in range(1, k + 1):
                y = STARTS_Y + 70 + j * (ENDS_Y - STARTS_Y - 140) / (k + 1) + rng.uniform(-35, 35)
                pts.append((rng.uniform(120, 960), y))
            pts += [(XS[perm[i]] + rng.uniform(-30, 30), ENDS_Y - 75), (XS[perm[i]], ENDS_Y - 30)]
            lines.append(resample(catmull(pts)))
        ok = True
        crossings = 0
        for i in range(4):
            for j in range(i + 1, 4):
                tree = cKDTree(lines[j])
                d, _ = tree.query(lines[i])
                close = d < 18
                run = best = 0
                for c in close:
                    run = run + 1 if c else 0
                    best = max(best, run)
                if best * 4 > 64:
                    ok = False
                crossings += int(np.sum(np.diff(close.astype(int)) == 1))
        # keep away from canvas edges and labels
        for L in lines:
            if L[:, 0].min() < 100 or L[:, 0].max() > 980:
                ok = False
        if ok and crossings >= 9:
            return lines, perm


def chalkboard(rng):
    base = np.zeros((H, W, 3), np.float32)
    base[:] = (30, 42, 36)
    big = gaussian_filter(rng.standard_normal((H // 10, W // 10)), 6)
    big = np.kron(big / np.abs(big).max(), np.ones((10, 10)))[:H, :W]
    grain = gaussian_filter(rng.standard_normal((H, W)), 0.8)
    smear = gaussian_filter(rng.standard_normal((H // 4, W // 4)), [1, 12])
    smear = np.kron(smear / np.abs(smear).max(), np.ones((4, 4)))[:H, :W]
    v = big * 7 + grain * 3 + np.clip(smear, 0, 1) * 10
    img = np.clip(base + v[..., None], 0, 255)
    # wooden frame
    fr = 26
    wood = np.zeros((H, W, 3), np.float32)
    wood[:] = (120, 78, 44)
    wg = gaussian_filter(rng.standard_normal((H, W)), [0.5, 30]) * 40
    wood += wg[..., None]
    mask = np.zeros((H, W), bool)
    mask[:fr] = mask[-fr:] = True
    mask[:, :fr] = mask[:, -fr:] = True
    img[mask] = np.clip(wood[mask], 0, 255)
    return Image.fromarray(img.astype(np.uint8))


GRAIN = None


def chalkify(layer, rng_seed=5):
    global GRAIN
    if GRAIN is None:
        r = np.random.default_rng(rng_seed)
        g = gaussian_filter(r.standard_normal((H, W)), 0.7)
        GRAIN = np.clip(0.55 + 0.45 * g / g.std(), 0.15, 1.0)
    a = np.array(layer)
    a[..., 3] = (a[..., 3] * GRAIN).astype(np.uint8)
    return Image.fromarray(a)


def chalk_text(img, xy, txt, f, fill, anchor="mm"):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, txt, font=f, fill=fill + (255,), anchor=anchor)
    img.alpha_composite(chalkify(lay))


def draw_icon(c, kind, x, y):
    c.set_line_width(7)
    c.set_source_rgba(0.93, 0.93, 0.9, 1)
    if kind == "gift":
        c.rectangle(x - 50, y - 26, 100, 70); c.stroke()
        c.rectangle(x - 58, y - 46, 116, 22); c.stroke()
        c.move_to(x, y - 46); c.line_to(x, y + 44); c.stroke()
        c.move_to(x, y - 46); c.curve_to(x - 40, y - 90, x - 50, y - 50, x, y - 46); c.stroke()
        c.move_to(x, y - 46); c.curve_to(x + 40, y - 90, x + 50, y - 50, x, y - 46); c.stroke()
    elif kind == "bomb":
        c.arc(x, y + 6, 42, 0, 2 * math.pi); c.stroke()
        c.rectangle(x - 12, y - 46, 24, 14); c.stroke()
        c.move_to(x, y - 46); c.curve_to(x + 10, y - 70, x + 30, y - 60, x + 40, y - 78); c.stroke()
        for a in range(0, 360, 60):
            r = math.radians(a)
            c.move_to(x + 46 + 8 * math.cos(r), y - 84 + 8 * math.sin(r))
            c.line_to(x + 46 + 18 * math.cos(r), y - 84 + 18 * math.sin(r)); c.stroke()
    elif kind == "x":
        c.arc(x, y, 44, 0, 2 * math.pi); c.stroke()
        c.move_to(x - 22, y - 22); c.line_to(x + 22, y + 22); c.stroke()
        c.move_to(x + 22, y - 22); c.line_to(x - 22, y + 22); c.stroke()
    elif kind == "sad":
        c.arc(x, y, 44, 0, 2 * math.pi); c.stroke()
        c.arc(x - 15, y - 10, 4, 0, 2 * math.pi); c.fill()
        c.arc(x + 15, y - 10, 4, 0, 2 * math.pi); c.fill()
        c.arc(x, y + 30, 18, math.pi * 1.15, math.pi * 1.85); c.stroke()


def main():
    rng = np.random.default_rng(606)
    lines, perm = gen_lines(rng)
    gift_slot = int(rng.integers(4))
    answer = "ABCD"[list(perm).index(gift_slot)]
    icons = ["bomb", "x", "sad"]
    rng.shuffle(icons)
    slot_icons = []
    k = 0
    for s in range(4):
        if s == gift_slot:
            slot_icons.append("gift")
        else:
            slot_icons.append(icons[k]); k += 1

    bg = chalkboard(rng).convert("RGBA")
    d = ImageDraw.Draw(bg)
    chalk_text(bg, (W / 2, 300), "Which line leads", font("caveat", 112, 700), CHALK)
    chalk_text(bg, (W / 2, 410), "to the GIFT?", font("caveat", 128, 700), CHALK)
    chalk_text(bg, (W / 2, 515), "only 3% get this right", font("caveat", 62, 600), YEL)

    def static_layer(scale_icons=1.0, scale_starts=1.0):
        s, c = surf()
        for i, x in enumerate(XS):
            if scale_starts > 0:
                c.save(); c.translate(x, STARTS_Y - 20); c.scale(scale_starts, scale_starts)
                c.set_source_rgba(0.93, 0.93, 0.9, 1); c.set_line_width(7)
                c.arc(0, 0, 38, 0, 2 * math.pi); c.stroke(); c.restore()
            if scale_icons > 0:
                c.save(); c.translate(x, ENDS_Y + 40); c.scale(scale_icons, scale_icons)
                draw_icon(c, slot_icons[i], 0, 0); c.restore()
        lay = chalkify(s2pil(s))
        dd = ImageDraw.Draw(lay)
        if scale_starts > 0.3:
            for i, x in enumerate(XS):
                dd.text((x, STARTS_Y - 24), "ABCD"[i], font=font("caveat", int(64 * scale_starts), 700),
                        fill=YEL + (255,), anchor="mm")
        return lay

    full_static = static_layer()
    mix = Mix(TOTAL, seed=6)
    enc = Encoder(OUT)

    def lines_layer(frac):
        s, c = surf()
        c.set_source_rgba(0.95, 0.95, 0.92, 1)
        c.set_line_width(9)
        for L in lines:
            n = max(2, int(len(L) * frac))
            c.move_to(*L[0])
            for p in L[1:n]:
                c.line_to(*p)
            c.stroke()
        return chalkify(s2pil(s))

    full_lines = None
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        img = bg.copy()
        # pop-in of starts/icons
        if t < T_DRAW0:
            sc = ease_out_back(t / T_DRAW0)
            img.alpha_composite(static_layer(sc, sc))
        else:
            img.alpha_composite(full_static)
        if t >= T_DRAW0:
            frac = ease((t - T_DRAW0) / (T_DRAW1 - T_DRAW0))
            if frac >= 1:
                if full_lines is None:
                    full_lines = lines_layer(1.0)
                img.alpha_composite(full_lines)
            else:
                img.alpha_composite(lines_layer(frac))
        dd = ImageDraw.Draw(img)
        # countdown bar
        if T_DRAW1 <= t < T_CD1:
            rem = T_CD1 - t
            p = rem / (T_CD1 - T_DRAW1)
            bx0, bx1, by = 160, 920, 1530
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((bx0, by - 18, bx1, by + 18), 18, outline=CHALK + (255,), width=5)
            col = YEL if rem > 3 else (255, 120, 110)
            ld.rounded_rectangle((bx0 + 8, by - 10, bx0 + 8 + (bx1 - bx0 - 16) * p, by + 10), 10, fill=col + (255,))
            num = str(int(math.ceil(rem)))
            ld.text((W / 2, by + 90), num, font=font("caveat", 110, 700), fill=col + (255,), anchor="mm")
            img.alpha_composite(chalkify(lay))
        elif t >= T_CD1:
            k = t - T_CD1
            sc = ease_out_back(k / 0.35)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(lay)
            ld.text((W / 2, 1545), "comment A, B, C or D", font=font("caveat", max(10, int(96 * sc)), 700),
                    fill=YEL + (255,), anchor="mm")
            ld.text((W / 2, 1640), "time's up!", font=font("caveat", max(10, int(64 * sc)), 600),
                    fill=CHALK + (255,), anchor="mm")
            img.alpha_composite(chalkify(lay))
        enc.write(img)

    # ---- audio ----
    r = mix.rng
    for i in range(4):
        mix.add(sfx_pop(r, 420 + i * 60, 0.45), 0.05 + i * 0.08, pan=-0.6 + i * 0.4)
    # chalk scratching
    dur = T_DRAW1 - T_DRAW0
    n = int(dur * SR)
    tq = np.arange(n) / SR
    noise = bp(r.standard_normal(n), 1800, 6500)
    strokes = np.clip(np.sin(2 * np.pi * 3.2 * tq + r.uniform(0, 6)) * 0.6 + 0.4 +
                      0.3 * np.sin(2 * np.pi * 7.1 * tq), 0, 1) ** 1.5
    rough = 0.6 + 0.4 * np.abs(lp(r.standard_normal(n), 60) * 8).clip(0, 1)
    sc = noise * strokes * rough * np.minimum(1, tq / 0.1) * np.minimum(1, (dur - tq) / 0.2)
    mix.add(sc / np.abs(sc).max() * 0.38, T_DRAW0)
    # heartbeat + ticks during countdown
    for s in range(int(T_DRAW1), int(T_CD1)):
        tsec = s + (T_DRAW1 % 1)
        mix.add(sfx_kick(0.5), tsec); mix.add(sfx_kick(0.35), tsec + 0.22)
        rem = T_CD1 - tsec
        mix.add(sfx_tick(r) if s % 2 == 0 else sfx_tock(r), tsec, 0.9)
        if rem <= 3.01:
            mix.add(sfx_beep(988, 0.12, 0.35), tsec)
    mix.add(sfx_ding(1046.5, 0.6), T_CD1)
    mix.add(sfx_ding(1568, 0.35), T_CD1 + 0.12)
    mix.save(WAV)
    enc.finish(WAV)
    return answer


if __name__ == "__main__":
    import os
    os.makedirs(ROOT + "/p2/out", exist_ok=True)
    print("answer", main())
