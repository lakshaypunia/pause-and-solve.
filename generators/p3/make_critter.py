"""Character + object variants of the HARD MODE 'knock it off the table' pause reel (v2: jointed arm)."""
from psroot import ROOT
import sys

base = open(ROOT + "/p3/p_cat_egg.py").read()

EGG = dict(puddle=(250, 248, 238), center=(255, 186, 30), drop=(255, 190, 40), rad=(4, 9))
V = {
    "catgold": dict(out="Pause 10 - cat GOLDEN egg HARD MODE", title="Pause before the GOLDEN egg cracks!",
                    char="draw_cat2", obj="make_egg(MUG_W, MUG_H, (1, 0.95, 0.55), (0.85, 0.55, 0.08))", wh=(96, 122), seed=2101,
                    voice="meow()", impact="shatter()", shard=("(255, 214, 80)", "(214, 150, 30)"), **EGG),
    "bunny": dict(out="Pause 11 - bunny donut HARD MODE", title="Pause before the donut DROPS!",
                  char="draw_bunny", obj="make_donut(MUG_W, MUG_H)", wh=(104, 104), seed=2202,
                  voice="critters.snd_squeak()", impact="critters.snd_splat(r)",
                  puddle=(255, 178, 206), center=(232, 176, 112), drop=(255, 130, 180), rad=(3, 7),
                  shard=("(255, 128, 184)", "(220, 160, 96)")),
    "hamsterboba": dict(out="Pause 12 - hamster boba HARD MODE", title="Pause before the boba SPILLS!",
                        char="draw_hamster", obj="make_boba(MUG_W, MUG_H)", wh=(88, 150), seed=2303,
                        voice="critters.snd_squeak()", impact="critters.snd_splat(r)",
                        puddle=(214, 172, 126), center=(186, 136, 92), drop=(40, 26, 22), rad=(7, 11),
                        shard=("(236, 244, 250)", "(255, 120, 166)")),
    "puppycake": dict(out="Pause 13 - puppy cupcake IMPOSSIBLE MODE", title="Pause before the cupcake SPLATS!",
                      sub="IMPOSSIBLE MODE · 3x speed", fast=True,
                      char="draw_puppy", obj="make_cupcake(MUG_W, MUG_H)", wh=(100, 124), seed=2404,
                      voice="critters.snd_woof()", impact="critters.snd_splat(r)",
                      puddle=(255, 228, 238), center=(255, 140, 172), drop=(255, 196, 214), rad=(4, 9),
                      shard=("(255, 128, 166)", "(204, 150, 96)")),
    "pandamelon": dict(out="Pause 14 - panda watermelon HARD MODE", title="Pause before the watermelon SMASHES!",
                       char="draw_panda", obj="make_watermelon(MUG_W, MUG_H)", wh=(128, 100), seed=2505,
                       voice=None, impact="critters.snd_splat(r)",
                       puddle=(232, 62, 76), center=(250, 112, 118), drop=(36, 26, 26), rad=(3, 6),
                       shard=("(64, 150, 70)", "(236, 70, 84)")),
    "cattomato": dict(out="Pause 15 - cat tomato HARD MODE", title="Pause before the tomato SPLATS!", dir="out15",
                      char="draw_cat2", obj="make_tomato(MUG_W, MUG_H)", wh=(104, 92), seed=3101,
                      voice="meow()", impact="critters.snd_splat(r)",
                      puddle=(214, 34, 34), center=(250, 96, 70), drop=(244, 214, 120), rad=(3, 6),
                      shard=("(236, 50, 44)", "(76, 150, 60)")),
    "pandapumpkin": dict(out="Pause 16 - panda pumpkin HARD MODE", title="Pause before the pumpkin SMASHES!", dir="out15",
                         char="draw_panda", obj="make_pumpkin(MUG_W, MUG_H)", wh=(132, 104), seed=3202,
                         voice=None, impact="critters.snd_splat(r)",
                         puddle=(238, 130, 30), center=(252, 200, 90), drop=(248, 236, 196), rad=(3, 6),
                         shard=("(240, 140, 34)", "(196, 96, 20)")),
    "puppycoconut": dict(out="Pause 17 - puppy coconut HARD MODE", title="Pause before the coconut CRACKS!", dir="out15",
                         char="draw_puppy", obj="make_coconut(MUG_W, MUG_H)", wh=(106, 100), seed=3303,
                         voice="critters.snd_woof()", impact="critters.snd_splat(r)",
                         puddle=(214, 232, 244), center=(250, 250, 244), drop=(196, 224, 246), rad=(4, 8),
                         shard=("(116, 76, 44)", "(250, 248, 238)")),
    "hamstermango": dict(out="Pause 18 - hamster mango IMPOSSIBLE MODE", title="Pause before the mango SPLATS!", dir="out15",
                         sub="IMPOSSIBLE MODE · 3x speed", fast=True,
                         char="draw_hamster", obj="make_mango(MUG_W, MUG_H)", wh=(98, 120), seed=3404,
                         voice="critters.snd_squeak()", impact="critters.snd_splat(r)",
                         puddle=(255, 186, 36), center=(255, 140, 30), drop=(255, 212, 80), rad=(4, 8),
                         shard=("(255, 196, 40)", "(236, 96, 40)")),
    "plushegg": dict(out="Pause 19 - plush cat BIG egg HARD MODE", title="Pause before the egg CRACKS!", dir="out16", plush=True,
                     char="draw_cat_plush", obj="make_egg(MUG_W, MUG_H)", wh=(96, 122), seed=4101,
                     voice="meow()", impact="shatter()", shard=("(250, 246, 236)", "(236, 226, 206)"), **EGG),
    "plushtomato": dict(out="Pause 20 - plush cat tomato HARD MODE", title="Pause before the tomato SPLATS!", dir="out16", plush=True,
                        char="draw_cat_plush", obj="make_tomato(MUG_W, MUG_H)", wh=(104, 92), seed=4202,
                        voice="meow()", impact="critters.snd_splat(r)",
                        puddle=(214, 34, 34), center=(250, 96, 70), drop=(244, 214, 120), rad=(3, 6),
                        shard=("(236, 50, 44)", "(76, 150, 60)")),
    "plushmango": dict(out="Pause 21 - plush cat mango HARD MODE", title="Pause before the mango SPLATS!", dir="out16", plush=True,
                       char="draw_cat_plush", obj="make_mango(MUG_W, MUG_H)", wh=(98, 120), seed=4303,
                       voice="meow()", impact="critters.snd_splat(r)",
                       puddle=(255, 186, 36), center=(255, 140, 30), drop=(255, 212, 80), rad=(4, 8),
                       shard=("(255, 196, 40)", "(236, 96, 40)")),
    "bg_sky": dict(out="Pause 22 - plush cat egg SKY", title="Pause before the egg CRACKS!", dir="out17", plush=True, bg="sky",
                   char="draw_cat_plush", obj="make_egg(MUG_W, MUG_H)", wh=(96, 122), seed=5101,
                   voice="meow()", impact="shatter()", shard=("(250, 246, 236)", "(236, 226, 206)"), **EGG),
    "bg_kitchen": dict(out="Pause 23 - plush cat tomato KITCHEN", title="Pause before the tomato SPLATS!", dir="out17", plush=True, bg="kitchen",
                       char="draw_cat_plush", obj="make_tomato(MUG_W, MUG_H)", wh=(104, 92), seed=5202,
                       voice="meow()", impact="critters.snd_splat(r)",
                       puddle=(214, 34, 34), center=(250, 96, 70), drop=(244, 214, 120), rad=(3, 6),
                       shard=("(236, 50, 44)", "(76, 150, 60)")),
    "bg_garden": dict(out="Pause 24 - puppy watermelon GARDEN", title="Pause before the watermelon SMASHES!", dir="out17", bg="garden",
                      char="draw_puppy", obj="make_watermelon(MUG_W, MUG_H)", wh=(128, 100), seed=5303,
                      voice="critters.snd_woof()", impact="critters.snd_splat(r)",
                      puddle=(232, 62, 76), center=(250, 112, 118), drop=(36, 26, 26), rad=(3, 6),
                      shard=("(64, 150, 70)", "(236, 70, 84)")),
    "bg_neon": dict(out="Pause 25 - panda boba NEON", title="Pause before the boba SPILLS!", dir="out17", bg="neon",
                    char="draw_panda", obj="make_boba(MUG_W, MUG_H)", wh=(88, 150), seed=5404,
                    voice=None, impact="critters.snd_splat(r)",
                    puddle=(214, 172, 126), center=(186, 136, 92), drop=(40, 26, 22), rad=(7, 11),
                    shard=("(236, 244, 250)", "(255, 120, 166)")),
    "bg_bedroom": dict(out="Pause 26 - bunny donut BEDROOM", title="Pause before the donut DROPS!", dir="out17", bg="bedroom",
                       char="draw_bunny", obj="make_donut(MUG_W, MUG_H)", wh=(104, 104), seed=5505,
                       voice="critters.snd_squeak()", impact="critters.snd_splat(r)",
                       puddle=(255, 178, 206), center=(232, 176, 112), drop=(255, 130, 180), rad=(3, 7),
                       shard=("(255, 128, 184)", "(220, 160, 96)")),
    "plushladdoo": dict(out="Pause 27 - plush cat laddoo HARD MODE", title="Pause before the laddoo DROPS!", dir="out18", plush=True,
                        char="draw_cat_plush", obj="make_laddoo(MUG_W, MUG_H)", wh=(104, 100), seed=6101,
                        voice="meow()", impact="critters.snd_splat(r)",
                        puddle=(236, 150, 34), center=(255, 196, 80), drop=(250, 170, 50), rad=(3, 6),
                        shard=("(250, 170, 48)", "(214, 120, 20)")),
    "catmug": dict(out="Pause 28 - cat coffee mug HARD MODE", title="Pause before the mug SMASHES!", dir="out18",
                   char="draw_cat2", obj="make_mug(MUG_W, MUG_H)", wh=(92, 112), seed=6202,
                   voice="meow()", impact="shatter()",
                   puddle=(112, 66, 34), center=(150, 96, 56), drop=(120, 72, 40), rad=(4, 8),
                   shard=("(250, 250, 248)", "(228, 64, 70)")),
    "catimpossible": dict(out="Pause 29 - cat egg IMPOSSIBLE MODE", title="Pause before the egg CRACKS!", dir="out18",
                          sub="IMPOSSIBLE MODE · 3x speed", fast=True,
                          char="draw_cat2", obj="make_egg(MUG_W, MUG_H)", wh=(96, 122), seed=6303,
                          voice="meow()", impact="shatter()", shard=("(250, 246, 236)", "(236, 226, 206)"), **EGG),
    "catglobe": dict(out="Pause 28 - cat snow globe HARD MODE", title="Pause before the snow globe SHATTERS!", dir="out18",
                     char="draw_cat2", obj="make_snowglobe(MUG_W, MUG_H)", wh=(100, 124), seed=6404,
                     voice="meow()", impact="shatter()",
                     puddle=(200, 226, 246), center=(250, 252, 255), drop=(255, 255, 255), rad=(3, 6),
                     shard=("(214, 234, 250)", "(150, 92, 50)")),
    "cathoney": dict(out="Pause 29 - cat honey jar IMPOSSIBLE MODE", title="Pause before the honey jar SMASHES!", dir="out18",
                     sub="IMPOSSIBLE MODE · 3x speed", fast=True,
                     char="draw_cat2", obj="make_honeyjar(MUG_W, MUG_H)", wh=(96, 116), seed=6505,
                     voice="meow()", impact="shatter()",
                     puddle=(236, 160, 24), center=(255, 196, 56), drop=(250, 176, 36), rad=(4, 8),
                     shard=("(250, 226, 170)", "(214, 50, 46)")),
}

name = sys.argv[1]
v = V[name]
esc = v["wh"][0] / 52.0
s = base
rep = [
    ('OUT = ROOT + "/p3/out8/Cat 3 - egg HARD MODE.mp4"', f'OUT = ROOT + "/p3/{v.get("dir", "out14")}/{v["out"]}.mp4"'),
    ('WAV = ROOT + "/p3/out8/egg.wav"', f'WAV = ROOT + "/p3/{v.get("dir", "out14")}/{name}.wav"'),
    ("MUG_W, MUG_H = 52, 66", f"MUG_W, MUG_H = {v['wh'][0]}, {v['wh'][1]}\nESC = {esc:.3f}"),
    ("col = (250, 246, 236) if i % 2 else (236, 226, 206)", f"col = {v['shard'][0]} if i % 2 else {v['shard'][1]}"),
    ("pts = [(r.uniform(-26, 26), r.uniform(-20, 20)) for _ in range(4)]",
     "pts = [(r.uniform(-26, 26) * ESC, r.uniform(-20, 20) * ESC) for _ in range(4)]"),
    ("rad=r.uniform(4, 9)", f"rad=r.uniform{v['rad']} * ESC ** 0.5"),
    ("soft_shadow(c, mug_start, TABLE_Y + 3, 48 * pop, 8 * pop, 0.5)", "soft_shadow(c, mug_start, TABLE_Y + 3, 48 * ESC * pop, 8 * pop, 0.5)"),
    ("soft_shadow(c, x, FLOOR_Y + 6, 30 + 40 * p, 6 + 6 * p, 0.25 + 0.4 * p)", "soft_shadow(c, x, FLOOR_Y + 6, (30 + 40 * p) * ESC, 6 + 6 * p, 0.25 + 0.4 * p)"),
    ("ell(c, ix, FLOOR_Y + 10, 30 + 80 * pr, 6 + 12 * pr); rgb(c, (250, 248, 238), 0.92)",
     f"ell(c, ix, FLOOR_Y + 10, (30 + 80 * pr) * ESC, (6 + 12 * pr) * ESC ** 0.6); rgb(c, {v['puddle']}, 0.95)"),
    ("ell(c, ix, FLOOR_Y + 6, 18 + 22 * pr, 6 + 5 * pr); rgb(c, (255, 186, 30))",
     f"ell(c, ix, FLOOR_Y + 6, (18 + 22 * pr) * ESC, (6 + 5 * pr) * ESC ** 0.6); rgb(c, {v['center']})"),
    ("rgb(c, (255, 190, 40)); c.fill()", f"rgb(c, {v['drop']}); c.fill()"),
    ('"Pause before the egg CRACKS!"', f'"{v["title"]}"'),
    ("rng = np.random.default_rng(7303)", f"rng = np.random.default_rng({v['seed']})"),
    ("mix.add(shatter() * 0.75", f"mix.add({v['impact']} * 0.8"),
    ('''        paw = 0.0
        if dr["swipe"] <= t < dr["leave"] + 0.1:
            p = (t - dr["swipe"]) / 0.08
            paw = ease(min(1, p)) if p < 1 else max(0, 1 - (t - dr["leave"]) / 0.1)''',
     '''        paw = critters.paw_state(t, dr, CAT_X, TABLE_Y, TABLE_X1, MUG_W, MUG_H)'''),
    ('if __name__ == "__main__":',
     f'import critters\ndraw_cat = critters.{v["char"]}\ndraw_mug = critters.{v["obj"]}\n'
     + ('import plush\ndraw_cat = plush.Plush().wrap(draw_cat)\n' if v.get("plush") else '') + '\n\nif __name__ == "__main__":'),
]
if v.get("fast"):
    rep += [("G = 6200.0", "G = 9000.0"), ("N_DROPS = 4", "N_DROPS = 5"),
            ("wait = rng.uniform(0.04, 0.3) if k else 0.3", "wait = rng.uniform(0.03, 0.22) if k else 0.3"),
            ('"HARD MODE · 2x speed · 0 ms?"', f'"{v["sub"]}"')]
if v["voice"]:
    rep.append(("mix.add(meow() * 0.3", f"mix.add({v['voice']} * 0.35"))
else:
    rep.append(("meow=(k in (0,))", "meow=False"))
for a, b in rep:
    if a not in s:
        print("MISSING:", a[:70])
    s = s.replace(a, b)
if v.get("bg"):
    a_ = 'room = draw_room(rng).convert("RGBA")'
    if a_ not in s: print("MISSING room")
    s = s.replace(a_, f'import backgrounds\n    room = backgrounds.render("{v["bg"]}", rng, surf, s2pil, TABLE_Y, TABLE_X1, FLOOR_Y).convert("RGBA")'
                  '\n    _ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _od = ImageDraw.Draw(_ov)'
                  '\n    _od.rounded_rectangle((50, 196, 1030, 376), 44, fill=(22, 16, 34, 170))'
                  '\n    _od.rounded_rectangle((170, 1562, 910, 1618), 28, fill=(22, 16, 34, 150))'
                  '\n    room.alpha_composite(_ov)')
    s = s.replace('fill=(150, 146, 160), anchor="mm")', 'fill=(235, 230, 245), anchor="mm")')
if len(v["title"]) > 30:
    s = s.replace('font=font("poppins_b", 58)', 'font=font("poppins_b", 50)')
open(ROOT + f"/p3/p_critter_{name}.py", "w").write(s)
print("written", name)
