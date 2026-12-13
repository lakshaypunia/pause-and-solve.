from psroot import ROOT
import math
import subprocess
import wave
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt, fftconvolve

W, H, FPS = 1080, 1920, 30
SR = 44100
FD = ROOT + "/fonts/"
GF = ROOT + "/fonts/gf/"
FONTS = {
    "caveat": FD + "Caveat%5Bwght%5D.ttf",
    "marker": FD + "PermanentMarker-Regular.ttf",
    "oswald": FD + "Oswald%5Bwght%5D.ttf",
    "script": FD + "DancingScript%5Bwght%5D.ttf",
    "anton": GF + "ofl/anton/Anton-Regular.ttf",
    "poppins_b": GF + "Poppins-Bold.ttf",
    "poppins_m": GF + "Poppins-Medium.ttf",
    "archivo": GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf",
    "emoji": ROOT + "/fonts/NotoColorEmoji.ttf",
}
_fc = {}


def font(name, size, wght=None):
    key = (name, size, wght)
    if key not in _fc:
        f = ImageFont.truetype(FONTS[name], size)
        if wght is not None:
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
        _fc[key] = f
    return _fc[key]


def text_c(d, x, y, txt, f, fill, anchor="mm", **kw):
    d.text((x, y), txt, font=f, fill=fill, anchor=anchor, **kw)


def text_w(d, txt, f):
    b = d.textbbox((0, 0), txt, font=f)
    return b[2] - b[0]


def surf(w=W, h=H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return s, c


def s2pil(s):
    s.flush()
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(s.get_data(), dtype=np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w]
    rgba = a[..., [2, 1, 0, 3]].astype(np.float32)
    al = rgba[..., 3:4] / 255.0
    with np.errstate(invalid="ignore", divide="ignore"):
        rgb = np.where(al > 0, rgba[..., :3] / np.maximum(al, 1e-6), 0)
    out = np.dstack([np.clip(rgb, 0, 255), rgba[..., 3:4]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def glow(layer, radius=18, strength=1.6):
    """Neon glow: blurred copies under the sharp layer."""
    b1 = layer.filter(ImageFilter.GaussianBlur(radius))
    b2 = layer.filter(ImageFilter.GaussianBlur(radius / 3))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    a = np.array(b1).astype(np.float32)
    a[..., 3] = np.clip(a[..., 3] * strength, 0, 255)
    out = Image.alpha_composite(out, Image.fromarray(a.astype(np.uint8)))
    out = Image.alpha_composite(out, b2)
    out = Image.alpha_composite(out, layer)
    return out


def ease(p):
    p = min(1.0, max(0.0, p))
    return 0.5 - 0.5 * math.cos(math.pi * p)


def ease_out_back(p, k=1.7):
    p = min(1.0, max(0.0, p))
    q = p - 1
    return 1 + (k + 1) * q ** 3 + k * q ** 2


class Encoder:
    """Streams frames to a temp video; finish(wav) muxes the audio in."""

    def __init__(self, out):
        import os
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        self.out = out
        self.tmp = out + ".v.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "18", "-pix_fmt", "yuv420p", self.tmp]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def write(self, img):
        if img.mode != "RGB":
            img = img.convert("RGB")
        self.p.stdin.write(img.tobytes())

    def finish(self, wav):
        import os
        self.p.stdin.close()
        self.p.wait()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", self.tmp, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", self.out], check=True)
        os.remove(self.tmp)


# ---------------- audio ----------------
class Mix:
    def __init__(self, dur, seed=0):
        self.n = int(dur * SR)
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)
        self.rng = np.random.default_rng(seed)

    def add(self, sig, t, gain=1.0, pan=0.0):
        st = int(t * SR)
        if st >= self.n or st < 0:
            return
        en = min(self.n, st + len(sig))
        s = sig[: en - st] * gain
        self.L[st:en] += s * (1 - max(0, pan))
        self.R[st:en] += s * (1 + min(0, pan))

    def save(self, path, peak=0.89):
        import os
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        m = np.stack([self.L, self.R], -1)
        m = m / (np.abs(m).max() + 1e-9) * peak
        fade = int(0.05 * SR)
        m[-fade:] *= np.linspace(1, 0, fade)[:, None]
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((m * 32767).astype(np.int16).tobytes())


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def adsr(n, a=0.005, tau=0.1):
    t = np.arange(n) / SR
    return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.maximum(t - a, 0) / tau)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def sfx_tick(rng, f=2200, g=0.5):
    t = tt(0.04)
    y = np.sin(2 * np.pi * f * t) * adsr(len(t), 0.0005, 0.006)
    y += 0.5 * rng.standard_normal(len(t)) * adsr(len(t), 0.0002, 0.0015)
    return y * g


def sfx_tock(rng):
    return sfx_tick(rng, f=1500, g=0.42)


def sfx_beep(f=880, dur=0.12, g=0.5):
    t = tt(dur)
    y = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)
    e = np.minimum(1, t / 0.005) * np.minimum(1, (dur - t) / 0.03)
    return y * e * g


def sfx_whoosh(rng, dur=0.35, lo=400, hi=5000, g=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # sweep via two bands crossfaded
    a = bp(noise, lo, lo * 3)
    b = bp(noise, hi / 3, hi)
    x = t / dur
    y = a * (1 - x) + b * x
    e = np.sin(np.pi * x) ** 2
    y = y * e
    return y / (np.abs(y).max() + 1e-9) * g


def sfx_pop(rng, f0=500, g=0.6):
    t = tt(0.09)
    f = f0 * np.exp(t / 0.09 * np.log(2.6))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * adsr(len(t), 0.002, 0.025)
    return y * g


def sfx_kick(g=0.9):
    t = tt(0.4)
    f = 48 + 110 * np.exp(-t / 0.03)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
    return y * g


def sfx_hat(rng, g=0.18):
    t = tt(0.05)
    return hp(rng.standard_normal(len(t)), 7000) * adsr(len(t), 0.0005, 0.012) * g


def sfx_snare(rng, g=0.4):
    t = tt(0.2)
    y = bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t / 0.05)
    y += 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.04)
    return y * g


def sfx_ding(f=1318.5, g=0.5, dur=1.2):
    t = tt(dur)
    y = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / (0.5 / m)) for m, a in [(1, 1), (2.76, 0.35), (5.4, 0.15)])
    return y * np.minimum(1, t / 0.002) * g


def sfx_boom(rng, g=0.9):
    t = tt(1.8)
    f = 40 + 70 * np.exp(-t / 0.08)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.4)
    hit = lp(rng.standard_normal(len(t)), 2200) * np.exp(-t / 0.15)
    y = sub + 0.5 * hit
    ir = rng.standard_normal(int(1.0 * SR)) * np.exp(-np.arange(int(1.0 * SR)) / SR / 0.3)
    wet = fftconvolve(y, ir)[: len(y)]
    y = y / np.abs(y).max() + 0.3 * wet / np.abs(wet).max()
    return y / np.abs(y).max() * g


def pad_note(freqs, dur, g=0.15, bright=1800):
    t = tt(dur)
    y = np.zeros(len(t))
    for f in freqs:
        for det in (-0.004, 0.0, 0.004):
            ph = np.cumsum(np.full(len(t), f * (1 + det))) / SR
            y += 2 * (ph % 1.0) - 1
    y = lp(y, bright)
    e = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.4)
    return y / (np.abs(y).max() + 1e-9) * e * g


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)
