import math
import cairo
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

INK = (0.16, 0.16, 0.16)
HI = 240  # drawing canvas
OUT = 64  # final sprite size


def _surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, HI, HI)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return s, c


def _ink(c):
    c.set_source_rgb(*INK)


def _white(c):
    c.set_source_rgb(0.97, 0.97, 0.95)


def _ellipse(c, x, y, rx, ry, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(rx, ry)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()


def draw_bird(c):
    _ink(c)
    # tail
    c.move_to(70, 128); c.line_to(18, 104); c.line_to(26, 122); c.line_to(16, 140); c.line_to(72, 146); c.close_path(); c.fill()
    _ellipse(c, 112, 134, 62, 44, 0.12); c.fill()
    c.arc(162, 98, 33, 0, 2 * math.pi); c.fill()
    c.move_to(188, 88); c.line_to(222, 98); c.line_to(188, 108); c.close_path(); c.fill()
    # legs
    c.set_line_width(7)
    for lx in (104, 128):
        c.move_to(lx, 172); c.line_to(lx - 2, 204); c.stroke()
        c.move_to(lx - 14, 206); c.line_to(lx + 10, 206); c.stroke()
    _white(c)
    c.arc(170, 92, 7, 0, 2 * math.pi); c.fill()
    c.set_line_width(7)
    c.move_to(78, 124); c.curve_to(100, 150, 128, 152, 148, 132); c.stroke()
    c.set_line_width(5)
    c.move_to(92, 142); c.curve_to(106, 154, 122, 154, 134, 146); c.stroke()


def draw_fish(c):
    _ink(c)
    c.move_to(60, 120); c.line_to(10, 78); c.line_to(24, 120); c.line_to(10, 162); c.close_path(); c.fill()
    _ellipse(c, 125, 120, 82, 48); c.fill()
    c.move_to(95, 78); c.curve_to(110, 48, 140, 46, 158, 80); c.close_path(); c.fill()
    c.move_to(110, 160); c.line_to(126, 186); c.line_to(140, 160); c.close_path(); c.fill()
    _white(c)
    c.arc(178, 108, 10, 0, 2 * math.pi); c.fill()
    _ink(c); c.arc(180, 108, 4.5, 0, 2 * math.pi); c.fill()
    _white(c)
    c.set_line_width(6)
    c.move_to(158, 86); c.curve_to(146, 104, 146, 136, 158, 152); c.stroke()
    c.set_line_width(4.5)
    for (sx, sy) in [(118, 104), (118, 136), (96, 120), (138, 120), (76, 104), (76, 136)]:
        c.arc(sx, sy, 10, -0.5 * math.pi, 0.5 * math.pi); c.stroke()
    c.set_line_width(5)
    c.move_to(200, 134); c.curve_to(194, 140, 186, 140, 182, 136); c.stroke()


def draw_butterfly(c):
    _ink(c)
    _ellipse(c, 76, 88, 58, 46, -0.45); c.fill()
    _ellipse(c, 164, 88, 58, 46, 0.45); c.fill()
    _ellipse(c, 88, 158, 40, 34, 0.5); c.fill()
    _ellipse(c, 152, 158, 40, 34, -0.5); c.fill()
    _white(c)
    for (x, y, r) in [(62, 80, 12), (178, 80, 12), (88, 112, 7), (152, 112, 7), (84, 162, 9), (156, 162, 9), (40, 70, 5), (200, 70, 5)]:
        c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_line_width(10)
    _ellipse(c, 120, 126, 11, 58); c.stroke()
    _ink(c)
    _ellipse(c, 120, 126, 11, 58); c.fill()
    c.arc(120, 66, 13, 0, 2 * math.pi); c.fill()
    c.set_line_width(5)
    c.move_to(114, 58); c.curve_to(104, 34, 96, 26, 84, 22); c.stroke()
    c.move_to(126, 58); c.curve_to(136, 34, 144, 26, 156, 22); c.stroke()
    c.arc(84, 22, 7, 0, 2 * math.pi); c.fill()
    c.arc(156, 22, 7, 0, 2 * math.pi); c.fill()


def draw_bee(c):
    # wings (outlined, light)
    c.set_line_width(7)
    for (x, y, rx, ry, r) in [(98, 70, 34, 50, -0.5), (138, 66, 30, 46, 0.35)]:
        _ellipse(c, x, y, rx, ry, r)
        _white(c); c.fill_preserve(); _ink(c); c.stroke()
    _white(c)
    _ink(c)
    c.move_to(54, 136); c.line_to(18, 142); c.line_to(54, 152); c.close_path(); c.fill()
    _ellipse(c, 112, 140, 66, 46); c.fill()
    c.arc(186, 128, 30, 0, 2 * math.pi); c.fill()
    # stripes
    c.save(); _ellipse(c, 112, 140, 66, 46); c.clip()
    _white(c)
    for sx in (86, 128):
        c.rectangle(sx - 8, 80, 16, 120); c.fill()
    c.restore()
    _white(c)
    c.arc(196, 120, 7, 0, 2 * math.pi); c.fill()
    _ink(c)
    c.set_line_width(6)
    c.move_to(190, 100); c.curve_to(194, 78, 204, 66, 216, 60); c.stroke()
    c.arc(216, 60, 7, 0, 2 * math.pi); c.fill()
    for lx in (96, 120, 144):
        c.move_to(lx, 182); c.line_to(lx - 6, 204); c.stroke()


def draw_ladybug(c):
    # top view, facing right
    _ink(c)
    c.set_line_width(7)
    for lx in (92, 122, 150):
        c.move_to(lx, 120); c.line_to(lx - 10, 38); c.stroke()
        c.move_to(lx, 120); c.line_to(lx - 10, 202); c.stroke()
    c.move_to(196, 108); c.curve_to(214, 96, 222, 82, 226, 70); c.stroke()
    c.move_to(196, 132); c.curve_to(214, 144, 222, 158, 226, 170); c.stroke()
    c.arc(184, 120, 30, 0, 2 * math.pi); c.fill()
    c.arc(116, 120, 72, 0, 2 * math.pi); c.fill()
    _white(c)
    c.set_line_width(6)
    c.move_to(46, 120); c.line_to(176, 120); c.stroke()
    for (x, y, r) in [(140, 88, 13), (140, 152, 13), (98, 78, 11), (98, 162, 11), (80, 104, 8), (80, 136, 8), (118, 100, 7), (118, 140, 7)]:
        c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.arc(196, 110, 5, 0, 2 * math.pi); c.fill()
    c.arc(196, 130, 5, 0, 2 * math.pi); c.fill()


DRAW = {
    "bird": draw_bird,
    "fish": draw_fish,
    "butterfly": draw_butterfly,
    "bee": draw_bee,
    "ladybug": draw_ladybug,
}


def make_sprite(kind, seed=1, out=OUT):
    s, c = _surface()
    DRAW[kind](c)
    s.flush()
    buf = np.frombuffer(s.get_data(), dtype=np.uint8).reshape(HI, HI, 4).astype(np.float32) / 255.0
    b, g, r, a = buf[..., 0], buf[..., 1], buf[..., 2], buf[..., 3]
    with np.errstate(invalid="ignore", divide="ignore"):
        rgb = np.where(a[..., None] > 0, np.stack([r, g, b], -1) / np.maximum(a[..., None], 1e-6), 0)
    rng = np.random.default_rng(seed)
    # rough ink edges
    n = gaussian_filter(rng.standard_normal((HI, HI)), 1.6)
    n /= n.std() + 1e-6
    a2 = np.clip((gaussian_filter(a, 1.0) - 0.5 + 0.10 * n) * 6 + 0.5, 0, 1)
    # stamp speckles (paper showing through)
    sp = gaussian_filter(rng.standard_normal((HI, HI)), 0.9)
    sp /= sp.std() + 1e-6
    a2 *= np.where(sp > 2.3, 0.15, 1.0)
    img = np.dstack([np.clip(rgb, 0, 1), a2])
    pil = Image.fromarray((img * 255).astype(np.uint8), "RGBA")
    return pil.resize((out, out), Image.LANCZOS)
