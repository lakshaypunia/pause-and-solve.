"""Generate cat-push variants from the mug v2 script."""
from psroot import ROOT
import sys, subprocess

base = open("p_pause_v2.py").read()

DRAW = {
"milk": '''def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """tall glass of milk; x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    c.move_to(-w / 2, -h); c.line_to(-w / 2 + 6, 0); c.line_to(w / 2 - 6, 0); c.line_to(w / 2, -h); c.close_path()
    rgb(c, (220, 240, 255), 0.35 * alpha); c.fill()
    c.move_to(-w / 2 + 2, -h * 0.82); c.line_to(-w / 2 + 7, -3); c.line_to(w / 2 - 7, -3); c.line_to(w / 2 - 2, -h * 0.82); c.close_path()
    rgb(c, (252, 252, 248), alpha); c.fill()
    ell(c, 0, -h * 0.82, w / 2 - 2, 6); rgb(c, (240, 240, 236), alpha); c.fill()
    c.set_line_width(3); rgb(c, (255, 255, 255), 0.9 * alpha)
    c.move_to(-w / 2, -h); c.line_to(-w / 2 + 6, 0); c.line_to(w / 2 - 6, 0); c.line_to(w / 2, -h); c.stroke()
    c.set_line_width(5); rgb(c, (255, 255, 255), 0.6 * alpha)
    c.move_to(-w / 2 + 12, -h + 10); c.line_to(-w / 2 + 15, -16); c.stroke()
    c.restore()
''',
"plant": '''def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """terracotta pot with a plant; x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    for a_, ln in ((-0.6, 70), (-0.2, 90), (0.25, 85), (0.65, 65)):
        c.save(); c.translate(0, -h); c.rotate(a_)
        ell(c, 0, -ln / 2, 13, ln / 2); rgb(c, (70, 150, 80), alpha); c.fill()
        c.restore()
    c.move_to(-w / 2, -h); c.line_to(w / 2, -h); c.line_to(w / 2 - 12, 0); c.line_to(-w / 2 + 12, 0); c.close_path()
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgba(0, 0.70, 0.33, 0.20, alpha); g.add_color_stop_rgba(0.4, 0.88, 0.48, 0.30, alpha)
    g.add_color_stop_rgba(1, 0.62, 0.28, 0.17, alpha)
    c.set_source(g); c.fill()
    c.rectangle(-w / 2 - 4, -h - 4, w + 8, 16); rgb(c, (200, 100, 62), alpha); c.fill()
    c.restore()
''',
"egg": '''def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """an egg; x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    c.save(); c.translate(0, -h * 0.47); c.scale(w / 2, h / 2)
    c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    g = cairo.RadialGradient(-w * 0.15, -h * 0.65, 2, 0, -h * 0.47, h * 0.6)
    g.add_color_stop_rgba(0, 1, 1, 0.98, alpha); g.add_color_stop_rgba(1, 0.93, 0.86, 0.74, alpha)
    c.set_source(g); c.fill()
    c.restore()
''',
"vase": '''def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """blue vase with flowers; x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    for a_, col in ((-0.35, (240, 90, 120)), (0.0, (255, 210, 60)), (0.32, (120, 190, 255))):
        c.save(); c.translate(0, -h); c.rotate(a_)
        c.set_line_width(5); rgb(c, (70, 140, 70), alpha); c.move_to(0, 0); c.line_to(0, -60); c.stroke()
        for k in range(5):
            ang = k / 5 * 2 * math.pi
            ell(c, math.cos(ang) * 11, -64 + math.sin(ang) * 11, 9, 9); rgb(c, col, alpha); c.fill()
        ell(c, 0, -64, 7, 7); rgb(c, (255, 240, 200), alpha); c.fill()
        c.restore()
    c.move_to(-w * 0.22, -h); c.curve_to(-w * 0.2, -h * 0.75, -w * 0.62, -h * 0.55, -w * 0.48, -h * 0.2)
    c.line_to(-w * 0.32, 0); c.line_to(w * 0.32, 0); c.line_to(w * 0.48, -h * 0.2)
    c.curve_to(w * 0.62, -h * 0.55, w * 0.2, -h * 0.75, w * 0.22, -h); c.close_path()
    g = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    g.add_color_stop_rgba(0, 0.16, 0.36, 0.72, alpha); g.add_color_stop_rgba(0.4, 0.36, 0.60, 0.95, alpha)
    g.add_color_stop_rgba(1, 0.12, 0.28, 0.62, alpha)
    c.set_source(g); c.fill()
    c.set_line_width(4); rgb(c, (255, 255, 255), 0.7 * alpha)
    c.move_to(-w * 0.42, -h * 0.42); c.curve_to(-w * 0.2, -h * 0.36, w * 0.2, -h * 0.36, w * 0.42, -h * 0.42); c.stroke()
    c.restore()
''',
"cake": '''def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """small birthday cake with a candle; x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    ell(c, 0, -2, w / 2 + 8, 7); rgb(c, (240, 240, 245), alpha); c.fill()
    c.rectangle(-w / 2, -h, w, h - 2); rgb(c, (255, 228, 190), alpha); c.fill()
    c.rectangle(-w / 2, -h * 0.55, w, 10); rgb(c, (240, 110, 150), alpha); c.fill()
    ell(c, 0, -h, w / 2, 10); rgb(c, (255, 182, 205), alpha); c.fill()
    for k in range(5):
        ell(c, -w / 2 + 9 + k * (w - 18) / 4, -h + 8, 7, 11); rgb(c, (255, 182, 205), alpha); c.fill()
    c.rectangle(-4, -h - 34, 8, 30); rgb(c, (120, 190, 255), alpha); c.fill()
    ell(c, 0, -h - 42, 6, 10); rgb(c, (255, 200, 60), alpha); c.fill()
    ell(c, 0, -h - 40, 3, 5); rgb(c, (255, 250, 220), alpha); c.fill()
    c.restore()
''',
"laptop": '''def draw_mug(c, x, y, rot, alpha=1.0, sc=1.0):
    """open laptop, side-on; x,y = bottom centre."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    w, h = MUG_W, MUG_H
    c.save(); c.translate(-w / 2 + 6, -10); c.rotate(-1.35)
    c.rectangle(0, -10, h, 16); rgb(c, (70, 76, 90), alpha); c.fill()
    c.rectangle(4, 6, h - 8, 7); rgb(c, (120, 180, 255), alpha); c.fill()
    c.restore()
    c.rectangle(-w / 2, -14, w, 14); rgb(c, (150, 156, 170), alpha); c.fill()
    c.rectangle(-w / 2, -14, w, 4); rgb(c, (200, 205, 215), alpha); c.fill()
    g = cairo.LinearGradient(-w / 2 + 14, -h, -w / 2 + 40, -12)
    g.add_color_stop_rgba(0, 0.45, 0.65, 1, 0.35 * alpha); g.add_color_stop_rgba(1, 0.45, 0.65, 1, 0)
    c.move_to(-w / 2 + 10, -16); c.line_to(-w / 2 + 22, -h); c.line_to(w / 2, -16); c.close_path(); c.set_source(g); c.fill()
    c.restore()
''',
}

V = {
 "milk": dict(out="Cat 1 - milk glass", title="Pause before the glass SHATTERS!", sub="Can you hit exactly 0 ms?", wh=(62, 100),
              shard="(205, 230, 255) if i % 3 == 0 else (255, 255, 255)", puddle="(246, 246, 240)", drop="(252, 252, 248)",
              n=3, g=3000.0, wait="rng.uniform(0.15, 0.5) if k else 0.35", swipe_dt=0.14, seed=7101, meow="(0,)"),
 "plant": dict(out="Cat 2 - plant pot", title="Pause before the pot BREAKS!", sub="Can you hit exactly 0 ms?", wh=(80, 76),
              shard="(200, 100, 62) if i % 3 else (150, 70, 44)", puddle="(92, 62, 40)", drop="(80, 140, 72) if j % 3 == 0 else (98, 66, 42)",
              n=3, g=3000.0, wait="rng.uniform(0.15, 0.5) if k else 0.35", swipe_dt=0.14, seed=7202, meow="(1,)"),
 "vase": dict(out="Cat 4 - flower vase", title="Pause before the vase SMASHES!", sub="Can you hit exactly 0 ms?", wh=(60, 100),
              shard="(60, 110, 200) if i % 3 else (240, 244, 255)", puddle="(150, 200, 250)", drop="(240, 90, 120) if j % 3 == 0 else ((255, 210, 60) if j % 3 == 1 else (120, 190, 255))",
              n=3, g=3000.0, wait="rng.uniform(0.15, 0.5) if k else 0.35", swipe_dt=0.14, seed=7404, meow="(0,)"),
 "cake": dict(out="Cat 5 - birthday cake HARD MODE", title="Pause before the cake SPLATS!", sub="HARD MODE · 2x speed · 0 ms?", wh=(90, 64),
              shard="(255, 228, 190) if i % 2 else (255, 182, 205)", puddle="(255, 196, 215)", drop="(255, 240, 245)",
              n=4, g=6200.0, wait="rng.uniform(0.04, 0.3) if k else 0.3", swipe_dt=0.08, seed=7505, meow="(0,)"),
 "laptop": dict(out="Cat 6 - laptop IMPOSSIBLE MODE", title="Pause before the laptop BREAKS!", sub="IMPOSSIBLE MODE · 3x speed", wh=(124, 96),
              shard="(40, 46, 60) if i % 2 else (150, 190, 255)", puddle="(30, 32, 40)", drop="(200, 205, 215)",
              n=5, g=9000.0, wait="rng.uniform(0.03, 0.22) if k else 0.3", swipe_dt=0.06, seed=7606, meow="(0,)"),
 "egg": dict(out="Cat 3 - egg HARD MODE", title="Pause before the egg CRACKS!", sub="HARD MODE · 2x speed · 0 ms?", wh=(52, 66),
              shard="(250, 246, 236) if i % 2 else (236, 226, 206)", puddle="(250, 248, 238)", drop="(255, 190, 40)",
              n=4, g=6200.0, wait="rng.uniform(0.04, 0.3) if k else 0.3", swipe_dt=0.08, seed=7303, meow="(0,)"),
}

name = sys.argv[1]
v = V[name]
s = base
s = s.replace('OUT = ROOT + "/p3/out4/Pause 1 - mug smash v2.mp4"', f'OUT = ROOT + "/p3/out8/{v["out"]}.mp4"')
s = s.replace('WAV = ROOT + "/p3/out4/pause1.wav"', f'WAV = ROOT + "/p3/out8/{name}.wav"')
s = s.replace('os.makedirs(ROOT + "/p3/out4", exist_ok=True)', 'os.makedirs(ROOT + "/p3/out8", exist_ok=True)')
s = s.replace("G = 3000.0", f"G = {v['g']}")
s = s.replace("N_DROPS = 8", f"N_DROPS = {v['n']}")
s = s.replace("MUG_W, MUG_H = 74, 84", f"MUG_W, MUG_H = {v['wh'][0]}, {v['wh'][1]}")
s = s.replace("wait = rng.uniform(0.12, 0.55) if k else 0.35", f"wait = {v['wait']}")
s = s.replace("leave = swipe + 0.14", f"leave = swipe + {v['swipe_dt']}")
s = s.replace('p = (t - dr["swipe"]) / 0.14', f'p = (t - dr["swipe"]) / {v["swipe_dt"]}')
s = s.replace("meow=(k in (0, 3, 6))", f"meow=(k in {v['meow']})")
s = s.replace("rng = np.random.default_rng(1717)", f"rng = np.random.default_rng({v['seed']})")
i0 = s.index("def draw_mug("); i1 = s.index("def draw_room(")
s = s[:i0] + DRAW[name] + "\n\n" + s[i1:]
s = s.replace('''                    if pop > 0.9:
                        draw_steam(c, mug_start, TABLE_Y - MUG_H, t)
''', "")
s = s.replace('"Pause before the mug SMASHES!"', f'"{v["title"]}"')
s = s.replace('"Can you stop at exactly 0 ms?"', f'"{v["sub"]}"')
s = s.replace("col = (220, 60, 60) if i % 4 == 0 else (238, 234, 226)", f"col = {v['shard']}")
s = s.replace("rgb(c, (90, 50, 26), 0.9)", f"rgb(c, {v['puddle']}, 0.92)")
s = s.replace("for cd in coffee:", "for j, cd in enumerate(coffee):")
s = s.replace("rgb(c, (110, 64, 36)); c.fill()\n", f"rgb(c, {v['drop']}); c.fill()\n")
# frame 0 must already show the object on the table, cat eyes open
s = s.replace("    drops = plan(rng)\n", "    drops = plan(rng)\n    drops[0]['appear'] -= 0.3\n", 1)
s = s.replace('blink = mood == "normal" and (t % 2.4) < 0.11', 'blink = mood == "normal" and ((t + 1.0) % 2.4) < 0.11')
if name == "egg":
    # yolk sits on the splat
    s = s.replace("                for sd in lst:", "                ell(c, ix, FLOOR_Y + 6, 18 + 22 * pr, 6 + 5 * pr); rgb(c, (255, 186, 30)); c.fill()\n                for sd in lst:", 1)
open(f"p_cat_{name}.py", "w").write(s)
print("written", name)
