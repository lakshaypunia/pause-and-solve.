"""Shared pieces for the 0 ms pause-challenge reels."""
import math
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *


def fr(t):
    return round(t * FPS) / FPS


def status(ms):
    a = abs(ms)
    if a < 1:
        return "PERFECT!", (70, 235, 130)
    if a <= 50:
        return "SO CLOSE!", (150, 235, 100)
    if a <= 200:
        return ("EARLY" if ms < 0 else "LATE"), (255, 205, 70)
    if a <= 450:
        return ("EARLY" if ms < 0 else "LATE"), (255, 150, 60)
    return ("TOO EARLY" if ms < 0 else "TOO LATE"), (250, 80, 80)


DARK_THEME = dict(panel=(16, 14, 22, 230), outline=(95, 90, 110, 255), label=(170, 168, 182), dim=(130, 128, 142))
LIGHT_THEME = dict(panel=(255, 255, 255, 235), outline=(30, 30, 40, 255), label=(90, 90, 105), dim=(120, 120, 130))

_bar_cache = {}


def _bar(n):
    if n not in _bar_cache:
        u = np.abs(np.linspace(-1, 1, n))
        r = np.where(u < 0.5, 80 + 350 * u, 250)
        g = np.where(u < 0.5, 230, 230 - 300 * (u - 0.5))
        b = np.where(u < 0.5, 120 - 200 * u, 60)
        row = np.clip(np.stack([r, g, b, np.full(n, 255)], -1), 0, 255).astype(np.uint8)
        img = np.repeat(row[None], 16, 0)
        mask = Image.new("L", (n, 16), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, n - 1, 15), 8, fill=255)
        im = Image.fromarray(img, "RGBA")
        im.putalpha(mask)
        _bar_cache[n] = im
    return _bar_cache[n]


def meter(k, n_rounds, ms, theme=DARK_THEME, y0=1330, label="ROUND"):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, x1, y1 = 110, 970, y0 + 215
    txt, col = status(ms)
    perfect = abs(ms) < 1
    if perfect or abs(ms) <= 50:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 36, fill=col + (150 if perfect else 70,))
        lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=theme["panel"], outline=theme["outline"], width=3)
    d.text((x0 + 40, y0 + 40), f"{label} {k + 1}/{n_rounds}" if n_rounds > 1 else label, font=font("poppins_b", 30), fill=theme["label"], anchor="lm")
    d.text((x0 + 40, y0 + 94), txt, font=font("poppins_b", 54), fill=col, anchor="lm")
    sign = "+" if ms > 0.5 else ("-" if ms < -0.5 else "")
    d.text((x1 - 40, y0 + 94), f"{sign}{int(round(abs(ms)))} ms", font=font("poppins_b", 54), fill=col, anchor="rm")
    bx0, bx1, by = x0 + 40, x1 - 40, y0 + 152
    bar = _bar(int(bx1 - bx0))
    lay.alpha_composite(bar, (int(bx0), int(by - 8)))
    cx = (bx0 + bx1) / 2
    d.line((cx, by - 18, cx, by + 18), fill=(70, 235, 130), width=4)
    v = max(-700, min(700, ms))
    nx = cx + v / 700 * (bx1 - bx0) / 2
    d.rounded_rectangle((nx - 7, by - 26, nx + 7, by + 26), 6, fill=(255, 255, 255), outline=(25, 25, 30), width=3)
    d.text((bx0, by + 40), "-700ms", font=font("poppins_m", 24), fill=theme["dim"], anchor="lm")
    d.text((cx, by + 40), "0 ms", font=font("poppins_b", 26), fill=(60, 210, 120), anchor="mm")
    d.text((bx1, by + 40), "+700ms", font=font("poppins_m", 24), fill=theme["dim"], anchor="rm")
    return lay


class HQEncoder(Encoder):
    """Higher quality encode: lower CRF, higher audio bitrate."""

    def __init__(self, out):
        import os
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        self.out = out
        self.tmp = out + ".v.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
               "-pix_fmt", "yuv420p", "-profile:v", "high", self.tmp]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def finish(self, wav):
        self.p.stdin.close()
        self.p.wait()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", self.tmp, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "256k", "-shortest", "-movflags", "+faststart", self.out], check=True)
        os.remove(self.tmp)
        os.remove(wav)


def lofi_bed(mix, total, bpm=92, root=45, gain=1.0):
    r = mix.rng
    beat = 60 / bpm
    chords = [(0, 7, 12, 15), (-4, 3, 8, 12), (-2, 5, 10, 14), (-5, 2, 7, 10)]
    t, i = 0.0, 0
    while t < total - 0.2:
        if i % 4 == 0:
            ch = [root + x for x in chords[(i // 4) % 4]]
            mix.add(pad_note([midi(x) for x in ch], min(beat * 4, total - t), 0.10 * gain, 1100), t)
        mix.add(sfx_kick(0.3 * gain) if i % 2 == 0 else sfx_snare(r, 0.1 * gain), t)
        mix.add(sfx_hat(r, 0.05 * gain), t + beat / 2)
        t += beat
        i += 1


def soft_shadow(c, x, y, rx, ry, a=0.5):
    c.save(); c.translate(x, y); c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    g.add_color_stop_rgba(0, 0, 0, 0, a)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.set_source(g); c.fill()
    c.restore()


def vignette(strength=0.55):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.62))
    a = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.5 * 255 * strength
    v = np.zeros((H, W, 4), np.uint8)
    v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v)
