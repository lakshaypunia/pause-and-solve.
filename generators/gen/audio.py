import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import wave

SR = 44100


def env_ad(n, attack, decay_tau):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay_tau)


def chirp(rng):
    dur = rng.uniform(0.06, 0.09)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0, f1 = (rng.uniform(3200, 3800), rng.uniform(5000, 5800))
    if rng.random() < 0.4:
        f0, f1 = f1, f0
    f = f0 + (f1 - f0) * (t / dur) ** 0.8
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    e = np.sin(np.pi * t / dur) ** 1.5
    return y * e * 0.55


def bubble(rng):
    dur = rng.uniform(0.05, 0.09)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = rng.uniform(380, 700)
    f = f0 * np.exp(t / dur * np.log(rng.uniform(2.2, 3.2)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_ad(n, 0.003, dur / 3) * 0.75


def flutter(rng):
    dur = rng.uniform(0.28, 0.4)
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    sos = butter(2, [900, 4200], btype="band", fs=SR, output="sos")
    noise = sosfilt(sos, noise)
    rate = rng.uniform(20, 26)
    am = (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 3
    e = np.sin(np.pi * t / dur)
    y = noise * am * e
    return y / (np.abs(y).max() + 1e-9) * 0.5


def buzz(rng):
    dur = rng.uniform(0.28, 0.42)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = rng.uniform(200, 240)
    f = f0 * (1 + 0.06 * np.sin(2 * np.pi * 9 * t)) * (1 + 0.12 * (t / dur - 0.5))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    sos = butter(2, [250, 3500], btype="band", fs=SR, output="sos")
    y = sosfilt(sos, saw)
    e = np.sin(np.pi * t / dur) ** 0.7
    y = y * e
    return y / (np.abs(y).max() + 1e-9) * 0.45


def tick(rng):
    dur = 0.05
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = rng.uniform(1500, 2100)
    y = np.sin(2 * np.pi * f * t) * env_ad(n, 0.0008, 0.008)
    y += 0.4 * rng.standard_normal(n) * env_ad(n, 0.0003, 0.002)
    return y * 0.55


SOUNDS = {
    "bird": (chirp, (1, 3), 0.11),
    "fish": (bubble, (2, 4), 0.07),
    "butterfly": (flutter, (1, 1), 0.3),
    "bee": (buzz, (1, 1), 0.3),
    "ladybug": (tick, (2, 3), 0.09),
}


def boom(rng):
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t / 0.08)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45)
    noise = rng.standard_normal(n)
    sos = butter(2, 2500, btype="low", fs=SR, output="sos")
    hit = sosfilt(sos, noise) * np.exp(-t / 0.18)
    air = sosfilt(butter(2, 3000, btype="high", fs=SR, output="sos"), noise) * np.exp(-t / 0.06) * 0.35
    y = sub * 0.9 + hit * 0.5 + air
    ir_n = int(1.4 * SR)
    ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR / 0.35)
    wet = fftconvolve(y, ir)[:n]
    wet /= np.abs(wet).max() + 1e-9
    y = y / (np.abs(y).max() + 1e-9) + 0.35 * wet
    fade = np.minimum(1, (n - np.arange(n)) / (0.3 * SR))
    return y / np.abs(y).max() * 0.95 * fade


def build_audio(kind, events, puzzle_t, total_t, path, seed=0):
    rng = np.random.default_rng(seed + 7)
    n = int(total_t * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    fn, burst, spacing = SOUNDS[kind]
    chosen = []
    last = -1.0
    for t in sorted(events):
        if t > puzzle_t - 0.35:
            break
        if t - last < rng.uniform(0.35, 1.1):
            continue
        if rng.random() < 0.55:
            chosen.append(t)
            last = t
    for t in chosen:
        k = rng.integers(burst[0], burst[1] + 1)
        pan = rng.uniform(-0.6, 0.6)
        for j in range(k):
            s = fn(rng)
            st = int((t + j * spacing * rng.uniform(0.85, 1.15)) * SR)
            en = min(n, st + len(s))
            g = rng.uniform(0.45, 0.6)
            L[st:en] += s[: en - st] * g * (1 - max(0, pan))
            R[st:en] += s[: en - st] * g * (1 + min(0, pan))
    b = boom(rng)
    st = int(puzzle_t * SR)
    en = min(n, st + len(b))
    L[st:en] += b[: en - st] * 0.9
    R[st:en] += b[: en - st] * 0.9
    mix = np.stack([L, R], -1)
    peak = np.abs(mix).max()
    mix = mix / peak * 0.89
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return chosen
