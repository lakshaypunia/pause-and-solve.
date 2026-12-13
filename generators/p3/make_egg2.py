"""Big-egg variants of the HARD MODE cat egg reel (the best pause reel)."""
from psroot import ROOT
import sys

base = open(ROOT + "/p3/p_cat_egg.py").read()

V = {
    "big": dict(out="Cat 7 - BIG egg HARD MODE", title="Pause before the egg CRACKS!", sub="HARD MODE · 2x speed · 0 ms?",
                wh=(96, 122), g=6200.0, n=4, wait="rng.uniform(0.04, 0.3) if k else 0.3", sdt=0.08, seed=8701,
                light=(1, 1, 0.98), dark=(0.93, 0.86, 0.74), shard=("(250, 246, 236)", "(236, 226, 206)")),
    "gold": dict(out="Cat 8 - GOLDEN egg HARD MODE", title="Pause before the GOLDEN egg cracks!", sub="HARD MODE · 2x speed · 0 ms?",
                 wh=(96, 122), g=6200.0, n=4, wait="rng.uniform(0.04, 0.3) if k else 0.3", sdt=0.08, seed=8802,
                 light=(1, 0.95, 0.55), dark=(0.85, 0.55, 0.08), shard=("(255, 214, 80)", "(214, 150, 30)")),
    "giant": dict(out="Cat 9 - GIANT egg IMPOSSIBLE MODE", title="Pause before the GIANT egg cracks!", sub="IMPOSSIBLE MODE · 3x speed",
                  wh=(110, 140), g=9000.0, n=5, wait="rng.uniform(0.03, 0.22) if k else 0.3", sdt=0.06, seed=8903,
                  light=(0.93, 0.78, 0.62), dark=(0.66, 0.44, 0.27), shard=("(222, 176, 130)", "(170, 118, 74)")),
    "dino": dict(out="Cat 10 - DINO egg HARD MODE", title="Pause before the DINO egg cracks!", sub="HARD MODE · 2x speed · 0 ms?",
                 wh=(100, 128), g=6200.0, n=4, wait="rng.uniform(0.04, 0.3) if k else 0.3", sdt=0.08, seed=9104,
                 light=(0.80, 0.93, 0.62), dark=(0.42, 0.66, 0.30), shard=("(170, 214, 120)", "(96, 150, 70)"), pattern="spots"),
    "rainbow": dict(out="Cat 11 - RAINBOW egg HARD MODE", title="Pause before the RAINBOW egg cracks!", sub="HARD MODE · 2x speed · 0 ms?",
                    wh=(100, 128), g=6200.0, n=4, wait="rng.uniform(0.04, 0.3) if k else 0.3", sdt=0.08, seed=9205,
                    light=(1, 1, 1), dark=(0.92, 0.90, 0.95), shard=("(255, 120, 150)", "(110, 170, 255)"), pattern="rainbow"),
    "grey": dict(out="Cat 12 - grey cat BIG egg HARD MODE", title="Pause before the egg CRACKS!", sub="HARD MODE · 2x speed · 0 ms?",
                 wh=(96, 122), g=6200.0, n=4, wait="rng.uniform(0.04, 0.3) if k else 0.3", sdt=0.08, seed=9306,
                 light=(1, 1, 0.98), dark=(0.93, 0.86, 0.74), shard=("(250, 246, 236)", "(236, 226, 206)"), cat="grey"),
}

PATTERNS = {
    "spots": """
def egg_pattern(c, w, h, alpha):
    for fx, fy, fr in ((-0.25, -0.78, 0.13), (0.22, -0.62, 0.10), (-0.08, -0.40, 0.15), (0.30, -0.28, 0.09),
                       (0.04, -0.92, 0.08), (-0.34, -0.20, 0.08), (0.12, -0.12, 0.07), (-0.36, -0.55, 0.07)):
        c.new_sub_path(); c.arc(fx * w, fy * h, fr * w, 0, 2 * math.pi)
        c.set_source_rgba(0.22, 0.42, 0.16, 0.75 * alpha); c.fill()
""",
    "rainbow": """
def egg_pattern(c, w, h, alpha):
    cols = ((0.98, 0.33, 0.42), (1.0, 0.62, 0.20), (1.0, 0.86, 0.25), (0.35, 0.80, 0.45), (0.30, 0.60, 0.98), (0.62, 0.40, 0.92))
    band = h * 0.96 / len(cols)
    for i, col in enumerate(cols):
        y0 = -h * 0.96 + i * band
        c.move_to(-w, y0)
        for k in range(9):
            c.line_to(-w + (k + 0.5) * w / 4, y0 + (band * 0.22 if k % 2 == 0 else -band * 0.22))
        c.line_to(w, y0); c.line_to(w, y0 + band + 2); c.line_to(-w, y0 + band + 2); c.close_path()
        c.set_source_rgba(*col, 0.92 * alpha); c.fill()
    hl = cairo.RadialGradient(-w * 0.18, -h * 0.70, 1, -w * 0.18, -h * 0.70, w * 0.35)
    hl.add_color_stop_rgba(0, 1, 1, 1, 0.55 * alpha); hl.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(hl); c.paint()
""",
}

name = sys.argv[1]
v = V[name]
esc = v["wh"][0] / 52.0
s = base
rep = [
    ('OUT = ROOT + "/p3/out8/Cat 3 - egg HARD MODE.mp4"', f'OUT = ROOT + "/p3/out11/{v["out"]}.mp4"'),
    ('WAV = ROOT + "/p3/out8/egg.wav"', f'WAV = ROOT + "/p3/out11/{name}.wav"'),
    ("MUG_W, MUG_H = 52, 66", f"MUG_W, MUG_H = {v['wh'][0]}, {v['wh'][1]}\nESC = {esc:.3f}"),
    ("G = 6200.0", f"G = {v['g']}"),
    ("N_DROPS = 4", f"N_DROPS = {v['n']}"),
    ("wait = rng.uniform(0.04, 0.3) if k else 0.3", f"wait = {v['wait']}"),
    ("leave = swipe + 0.08", f"leave = swipe + {v['sdt']}"),
    ('p = (t - dr["swipe"]) / 0.08', f'p = (t - dr["swipe"]) / {v["sdt"]}'),
    ("g.add_color_stop_rgba(0, 1, 1, 0.98, alpha); g.add_color_stop_rgba(1, 0.93, 0.86, 0.74, alpha)",
     "g.add_color_stop_rgba(0, %s, %s, %s, alpha); g.add_color_stop_rgba(1, %s, %s, %s, alpha)" % (*v["light"], *v["dark"])),
    ("col = (250, 246, 236) if i % 2 else (236, 226, 206)", f"col = {v['shard'][0]} if i % 2 else {v['shard'][1]}"),
    ("pts = [(r.uniform(-26, 26), r.uniform(-20, 20)) for _ in range(4)]",
     "pts = [(r.uniform(-26, 26) * ESC, r.uniform(-20, 20) * ESC) for _ in range(4)]"),
    ("rad=r.uniform(4, 9)", "rad=r.uniform(4, 9) * ESC"),
    ("soft_shadow(c, mug_start, TABLE_Y + 3, 48 * pop, 8 * pop, 0.5)", "soft_shadow(c, mug_start, TABLE_Y + 3, 48 * ESC * pop, 8 * pop, 0.5)"),
    ("soft_shadow(c, x, FLOOR_Y + 6, 30 + 40 * p, 6 + 6 * p, 0.25 + 0.4 * p)", "soft_shadow(c, x, FLOOR_Y + 6, (30 + 40 * p) * ESC, 6 + 6 * p, 0.25 + 0.4 * p)"),
    ("ell(c, ix, FLOOR_Y + 10, 30 + 80 * pr, 6 + 12 * pr)", "ell(c, ix, FLOOR_Y + 10, (30 + 80 * pr) * ESC, (6 + 12 * pr) * ESC ** 0.6)"),
    ("ell(c, ix, FLOOR_Y + 6, 18 + 22 * pr, 6 + 5 * pr)", "ell(c, ix, FLOOR_Y + 6, (18 + 22 * pr) * ESC, (6 + 5 * pr) * ESC ** 0.6)"),
    ('"Pause before the egg CRACKS!"', f'"{v["title"]}"'),
    ('"HARD MODE · 2x speed · 0 ms?"', f'"{v["sub"]}"'),
    ("rng = np.random.default_rng(7303)", f"rng = np.random.default_rng({v['seed']})"),
]
for a, b in rep:
    n = s.count(a)
    if n == 0:
        print("MISSING:", a[:60])
    s = s.replace(a, b)
if v.get("pattern"):
    s = s.replace("    c.set_source(g); c.fill()\n    c.restore()",
                  "    c.set_source(g); c.fill_preserve(); c.save(); c.clip(); egg_pattern(c, w, h, alpha); c.restore(); c.new_path()\n    c.restore()")
    s = s.replace("def draw_mug(", PATTERNS[v["pattern"]] + "\n\ndef draw_mug(", 1)
if v.get("cat") == "grey":
    for a, b in (("ORANGE = (240, 150, 70)", "ORANGE = (168, 170, 182)"), ("ORANGE_D = (196, 104, 40)", "ORANGE_D = (104, 106, 120)"),
                 ("0.86, 0.52, 0.24", "0.58, 0.59, 0.65"), ("0.96, 0.62, 0.30", "0.70, 0.71, 0.77"), ("0.90, 0.55, 0.26", "0.62, 0.63, 0.69"),
                 ("0.99, 0.70, 0.38", "0.76, 0.77, 0.83"), ("0.90, 0.54, 0.25", "0.60, 0.61, 0.67")):
        if a not in s: print("MISSING cat", a)
        s = s.replace(a, b)
if len(v["title"]) > 30:
    s = s.replace('font=font("poppins_b", 58)', 'font=font("poppins_b", 50)')
open(ROOT + f"/p3/p_cat_{name}egg.py", "w").write(s)
print("written", name)
