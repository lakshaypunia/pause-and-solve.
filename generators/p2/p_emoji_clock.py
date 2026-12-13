from psroot import ROOT
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *

OUT = ROOT + "/p3/out9/Odd Emoji 3 - clock HARD MODE.mp4"
WAV = ROOT + "/p3/out9/clock.wav"
COLS, ROWS = 8, 9
CELL = 104
GX0 = 60 + 70           # grid left
GY0 = 520 + 80          # grid top
BASE, ODD = "🕐", "🕜"
T_IN, T_CD0, T_CD1, TOTAL = -1.0, 0.0, 10.0, 12.5
BPM = 120


def emoji_img(ch, size):
    f = font("emoji", 109)
    im = Image.new("RGBA", (140, 130), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


def background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = (xx / W * 0.35 + yy / H * 0.65)
    c0 = np.array([20, 170, 120], np.float32)
    c1 = np.array([150, 220, 60], np.float32)
    img = c0 * (1 - p[..., None]) + c1 * p[..., None]
    # halftone dots
    sp = 36
    cx = (xx % sp) - sp / 2
    cy = (yy % sp) - sp / 2
    rad = 3 + 5 * (yy / H)
    dots = (np.hypot(cx, cy) < rad).astype(np.float32)
    img = img * (1 - 0.07 * dots[..., None]) + 255 * 0.07 * dots[..., None] * 0
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def outlined(d, xy, txt, f, fill, stroke=(40, 20, 50), sw=10):
    d.text(xy, txt, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)


def main():
    rng = np.random.default_rng(1010)
    oc, orow = int(rng.integers(2, COLS - 1)), int(rng.integers(2, ROWS - 1))
    answer = f"{'ABCDEFGH'[oc]}{orow + 1}"
    bg = background()
    # card shadow + card
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((70, 540, 1030, 1560), 48, fill=(80, 0, 40, 110))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((60, 520, 1020, 1540), 48, fill=(255, 255, 255))
    outlined(d, (W / 2, 290), "FIND THE", font("archivo", 104), (255, 255, 255))
    d.rounded_rectangle((W / 2 - 150, 120, W / 2 + 150, 190), 35, fill=(40, 20, 50))
    d.text((W / 2, 156), "HARD MODE", font=font("archivo", 40), fill=(255, 236, 80), anchor="mm")
    outlined(d, (W / 2, 405), "ODD CLOCK", font("archivo", 104), (255, 236, 80))
    fl = font("poppins_b", 34)
    for i in range(COLS):
        d.text((GX0 + (i + 0.5) * CELL, GY0 - 38), "ABCDEFGH"[i], font=fl, fill=(150, 150, 165), anchor="mm")
    for j in range(ROWS):
        d.text((GX0 - 36, GY0 + (j + 0.5) * CELL), str(j + 1), font=fl, fill=(150, 150, 165), anchor="mm")
    clock = emoji_img("⏰", 70)
    point = emoji_img("👇", 80)

    levels = np.linspace(0.0, 1.25, 26)
    spr = {ch: [emoji_img(ch, max(4, int(86 * s))) if s > 0.02 else None for s in levels] for ch in (BASE, ODD)}

    def lvl(s):
        return int(round(min(1.25, max(0, s)) / 1.25 * 25))

    enc = Encoder(OUT)
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        img = bg.copy()
        for j in range(ROWS):
            for i in range(COLS):
                delay = (i + j) * 0.03
                if t < T_IN + 0.3:
                    s = ease_out_back((t - delay) / 0.35)
                else:
                    s = 1.0 + 0.06 * math.sin(2 * math.pi * (t * 1.0 - (i * 0.11 + j * 0.07)))
                ch = ODD if (i == oc and j == orow) else BASE
                im = spr[ch][lvl(s)]
                if im is None:
                    continue
                x = GX0 + (i + 0.5) * CELL
                y = GY0 + (j + 0.5) * CELL
                img.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
        dd = ImageDraw.Draw(img)
        if T_CD0 <= t < T_CD1:
            rem = T_CD1 - t
            p = rem / (T_CD1 - T_CD0)
            x0, x1, y = 190, 1000, 1660
            dd.rounded_rectangle((x0, y - 32, x1, y + 32), 32, fill=(255, 255, 255, 255), outline=(40, 20, 50), width=6)
            col = (60, 200, 120) if rem > 6 else ((255, 190, 40) if rem > 3 else (240, 60, 70))
            dd.rounded_rectangle((x0 + 10, y - 22, x0 + 10 + (x1 - x0 - 20) * p, y + 22), 22, fill=col)
            wob = 6 * math.sin(t * 40) if rem <= 3 else 0
            img.alpha_composite(clock, (90, int(y - clock.height / 2 + wob)))
            outlined(dd, (W / 2, 1770), f"{int(math.ceil(rem))}", font("archivo", 90), (255, 255, 255), sw=8)
        elif t >= T_CD1:
            k = t - T_CD1
            sc = ease_out_back(k / 0.3)
            if sc > 0.02:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ld = ImageDraw.Draw(lay)
                ld.rounded_rectangle((150, 1600, 930, 1720), 30, fill=(40, 20, 50))
                ld.text((W / 2, 1660), "TIME'S UP!", font=font("archivo", 72), fill=(255, 236, 80), anchor="mm")
                lay = lay.rotate(-4 * sc, center=(W / 2, 1660))
                if sc < 0.999:
                    lay = lay.resize((int(W * sc), int(H * sc)))
                    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    tmp.alpha_composite(lay, (int(W / 2 - W * sc / 2), int(1660 - 1660 * sc)))
                    lay = tmp
                img.alpha_composite(lay)
            if k > 0.35:
                s2 = ease_out_back((k - 0.35) / 0.3)
                dd = ImageDraw.Draw(img)
                outlined(dd, (W / 2 - 40, 1790), "comment the cell", font("poppins_b", max(6, int(56 * s2))),
                         (255, 255, 255), sw=6)
                bob = int(8 * math.sin(k * 8))
                if s2 > 0.9:
                    img.alpha_composite(point, (W // 2 + 230, 1750 + bob))
        enc.write(img)

    # ---- audio: 120bpm pop beat ----
    mix = Mix(TOTAL, seed=8)
    r = mix.rng
    for k in range(10):
        mix.add(sfx_pop(r, 450 + 40 * k, 0.28), 0.03 + k * 0.06, pan=r.uniform(-0.5, 0.5))
    beat = 60 / BPM
    bass = [45, 45, 48, 50, 45, 45, 52, 50]  # midi
    t = T_CD0
    i = 0
    while t < T_CD1 - 0.01:
        mix.add(sfx_kick(0.6), t)
        mix.add(sfx_hat(r, 0.14), t + beat / 2)
        if i % 2 == 1:
            mix.add(sfx_snare(r, 0.3), t)
        n = bass[i % len(bass)]
        tb = tt(beat * 0.9)
        b = np.sin(2 * np.pi * midi(n) * tb) + 0.3 * np.sin(4 * np.pi * midi(n) * tb)
        b *= np.minimum(1, tb / 0.01) * np.exp(-tb / 0.25)
        mix.add(b * 0.35, t)
        # bright pluck on off-beats
        if i % 2 == 0:
            tp = tt(0.18)
            pl = np.sin(2 * np.pi * midi(n + 24 + (7 if i % 4 == 0 else 12)) * tp) * np.exp(-tp / 0.06)
            mix.add(pl * 0.12, t + beat / 2, pan=0.3)
        rem = T_CD1 - t
        if rem <= 3.01 and abs((rem) - round(rem)) < 0.02:
            mix.add(sfx_beep(1046.5, 0.1, 0.3), t)
        t += beat
        i += 1
    mix.add(sfx_boom(r, 0.8), T_CD1)
    mix.add(sfx_ding(1318.5, 0.4), T_CD1 + 0.35)
    mix.save(WAV)
    enc.finish(WAV)
    return answer


if __name__ == "__main__":
    print("answer", main())
