"""Plush / soft-toy fur look for a cairo-drawn character.

The character is drawn on its own layer, then:
  - soft fibre texture: tiny noise displacement + streaky fibre grain inside the fill
  - volume: rounded shading from a blurred alpha, lit from the top-left
  - rim light: soft warm glow along the lower-left edge
  - fur fringe: hundreds of fine hairs drawn along the silhouette, each pointing outward
    and coloured from the fur just inside it (positions are stable from frame to frame)
"""
import math
import cairo
import cv2
import numpy as np

RX0, RY0, RW, RH = -230, -440, 600, 480   # layer box relative to (x, y) of the character


class Plush:
    def __init__(self, seed=7, rim=(255, 150, 150), amp=1.0, hair_len=(5, 13), hair_step=2):
        r = np.random.default_rng(seed)
        self.rim = np.array(rim[::-1], np.float32) / 255.0  # BGR
        n1 = cv2.GaussianBlur(r.standard_normal((RH, RW)).astype(np.float32), (0, 0), 0.8)
        n2 = cv2.GaussianBlur(r.standard_normal((RH, RW)).astype(np.float32), (0, 0), 0.8)
        self.dx, self.dy = n1 / n1.std() * amp, n2 / n2.std() * amp
        st = r.standard_normal((RH, RW)).astype(np.float32)
        ker = np.zeros((11, 11), np.float32); ker[:, 5] = 1
        ker = cv2.warpAffine(ker, cv2.getRotationMatrix2D((5, 5), 12, 1.0), (11, 11)); ker /= ker.sum()
        st = cv2.filter2D(st, -1, ker)
        g = cv2.GaussianBlur(r.standard_normal((RH, RW)).astype(np.float32), (0, 0), 0.7)
        g2 = cv2.GaussianBlur(r.standard_normal((RH, RW)).astype(np.float32), (0, 0), 3.0)
        self.grain = (st / st.std()) * 0.05 + (g / g.std()) * 0.02 + (g2 / g2.std()) * 0.03
        self.gx, self.gy = np.meshgrid(np.arange(RW, dtype=np.float32), np.arange(RH, dtype=np.float32))
        # stable per-pixel hair attributes
        self.h_len = r.uniform(*hair_len, (RH, RW)).astype(np.float32)
        self.h_ang = r.uniform(-0.55, 0.55, (RH, RW)).astype(np.float32)
        self.h_bend = r.uniform(-0.35, 0.35, (RH, RW)).astype(np.float32)
        self.h_w = r.uniform(1.1, 2.2, (RH, RW)).astype(np.float32)
        self.step = hair_step

    def wrap(self, draw_fn):
        def draw(c, x, y, mood, paw, t=0.0):
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, RW, RH)
            lc = cairo.Context(surf)
            lc.translate(-(x + RX0), -(y + RY0))
            draw_fn(lc, x, y, mood, paw, t)
            surf.flush()
            img = np.ndarray((RH, RW, 4), np.uint8, surf.get_data(), strides=(surf.get_stride(), 4, 1)).astype(np.float32) / 255.0
            a0 = img[..., 3].copy()
            img = cv2.remap(img, self.gx + self.dx, self.gy + self.dy, cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            img = cv2.GaussianBlur(img, (0, 0), 0.6)
            a = img[..., 3]
            small = cv2.resize(a, (RW // 2, RH // 2), interpolation=cv2.INTER_AREA)
            vb = cv2.resize(cv2.GaussianBlur(small, (0, 0), 9), (RW, RH))
            lit = cv2.resize(cv2.GaussianBlur(np.roll(np.roll(small, 8, 0), 8, 1), (0, 0), 12), (RW, RH))
            dark = cv2.resize(cv2.GaussianBlur(np.roll(np.roll(small, -8, 0), -8, 1), (0, 0), 12), (RW, RH))
            shade = (0.62 + 0.46 * np.clip(vb, 0, 1) ** 0.8 + 0.22 * np.clip(lit - dark, -1, 1)) * (1.0 + self.grain)
            rgb = img[..., :3] * shade[..., None]
            rim_zone = np.clip(a - cv2.GaussianBlur(a, (0, 0), 5) * 1.05, 0, 1) * 2.2
            side = np.clip(np.roll(np.roll(a, -10, 0), 10, 1) - a * 0.2, 0, 1)
            rim_m = cv2.GaussianBlur(np.clip(rim_zone * (0.4 + 0.6 * (1 - side)), 0, 1), (0, 0), 2.0)
            rgb = rgb + (self.rim[None, None, :] * a[..., None] - rgb) * (rim_m[..., None] * 0.35)
            out = np.dstack([np.clip(rgb, 0, 1), a])
            halo = cv2.GaussianBlur(out, (0, 0), 3.0)
            out = out + halo * (1 - out[..., 3:4]) * 0.35
            out8 = (np.clip(out, 0, 1) * 255).astype(np.uint8)
            s2 = cairo.ImageSurface.create_for_data(bytearray(out8.tobytes()), cairo.FORMAT_ARGB32, RW, RH, RW * 4)
            c.set_source_surface(s2, x + RX0, y + RY0)
            c.paint()
            # ---- fur fringe ----
            mask = (a0 > 0.5).astype(np.uint8)
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            ab = cv2.GaussianBlur(a0, (0, 0), 3)
            gyy, gxx = np.gradient(ab)
            ox, oy = x + RX0, y + RY0
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for cn in cnts:
                pts = cn[:, 0, :]
                if len(pts) < 20:
                    continue
                for (px, py) in pts[::self.step]:
                    nx, ny = -gxx[py, px], -gyy[py, px]
                    nn = math.hypot(nx, ny)
                    if nn < 1e-5:
                        continue
                    nx, ny = nx / nn, ny / nn
                    ang = math.atan2(ny, nx) + float(self.h_ang[py, px])
                    ln = float(self.h_len[py, px])
                    ix = min(RW - 1, max(0, int(px - nx * 4))); iy = min(RH - 1, max(0, int(py - ny * 4)))
                    col = out[iy, ix]
                    if col[3] < 0.3:
                        continue
                    b_, g_, r_ = col[0] / col[3], col[1] / col[3], col[2] / col[3]
                    sx, sy = ox + px - math.cos(ang) * 3, oy + py - math.sin(ang) * 3
                    ex, ey = sx + math.cos(ang) * ln, sy + math.sin(ang) * ln
                    bend = float(self.h_bend[py, px]) * ln
                    mxp, myp = (sx + ex) / 2 - math.sin(ang) * bend, (sy + ey) / 2 + math.cos(ang) * bend
                    c.move_to(sx, sy); c.curve_to(mxp, myp, mxp, myp, ex, ey)
                    c.set_source_rgba(min(1, r_ * 1.05), min(1, g_ * 1.05), min(1, b_ * 1.05), 0.75)
                    c.set_line_width(float(self.h_w[py, px])); c.stroke()
        return draw
