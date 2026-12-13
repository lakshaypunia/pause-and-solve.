"""Build sim input from plan.json, run the C sim, load results."""
from psroot import ROOT
import json
import subprocess
import numpy as np

CELL = 130
WX0, WX1, FLOOR = 150, 930, 1540
COLS, ROWS = 6, 6
SUBN = 3
S = CELL / SUBN
R = S / 2
FPS = 30
INTERVAL = 0.36
T0 = 0.0
SPAWN_Y = 470
START_X = 540.0
MOVE = 0.75
V0 = 220.0
TAIL = 1.8


def build(params=None):
    p = dict(stiff=0.03, beta=0.6, damp=0.998, fric=0.4, grav=3000, sub=14, iters=3, gap=0.06, vdrop=540.0)
    if params:
        p.update(params)
    plan = json.load(open(ROOT + "/tetris/plan.json"))["pieces"]
    bodies = []
    for i, (k, cells) in enumerate(plan):
        pts = []
        for (cx, cy) in cells:
            X = WX0 + (cx + 0.5) * CELL
            Y = FLOOR - (cy + 0.5) * CELL
            for a in range(SUBN):
                for b in range(SUBN):
                    pts.append((X + (a - (SUBN - 1) / 2) * S, Y + (b - (SUBN - 1) / 2) * S))
        pts = np.array(pts)
        com = pts.mean(0)
        rest = pts - com
        bodies.append(dict(kind=k, cells=cells, rest=rest, target=com, t=0.0))
    # sequential hard drops: each piece spawns at the top as the previous one lands
    # one at a time: the next block appears after the previous one has landed and oozed in
    t = T0
    for b in bodies:
        d = b["target"][1] - SPAWN_Y
        tf = max(d / p["vdrop"], MOVE * 0.8)
        b["t"] = t
        b["land"] = t + tf
        t = b["land"] + 0.3
    frames = int((bodies[-1]["land"] + TAIL) * FPS)
    with open(ROOT + "/tetris/in.txt", "w") as f:
        f.write(f"{R} {p['grav']} {WX0} {WX1} {FLOOR} {p['stiff']} {p['beta']} {p['damp']} {p['fric']} {FPS} {frames} {p['sub']} {p['iters']} {p['vdrop']}\n")
        f.write(f"{len(bodies)}\n")
        for b in bodies:
            f.write(f"{len(b['rest'])} {b['t']} {b['target'][0]} {SPAWN_Y} {START_X} {MOVE}\n")
            for (x, y) in b["rest"]:
                f.write(f"{x} {y}\n")
    subprocess.run([ROOT + "/tetris/jelly", ROOT + "/tetris/in.txt", ROOT + "/tetris/out.bin",
                    ROOT + "/tetris/events.txt"], check=True)
    n = sum(len(b["rest"]) for b in bodies)
    data = np.fromfile(ROOT + "/tetris/out.bin", dtype=np.float32).reshape(frames, n, 2)
    ev = {}
    for line in open(ROOT + "/tetris/events.txt"):
        bi, t, v = line.split()
        ev[int(bi)] = (float(t), float(v))
    return bodies, data, ev, frames


if __name__ == "__main__":
    import time
    t = time.time()
    bodies, data, ev, frames = build()
    print("frames", frames, "sim s", round(time.time() - t, 2), "landings", len(ev))
    # how full is the well at the end? compare final COM vs target
    off = 0
    final = data[-1]
    for b in bodies:
        pass
    idx = 0
    errs = []
    for b in bodies:
        n = len(b["rest"])
        com = final[idx:idx + n].mean(0)
        errs.append(np.hypot(*(com - b["target"])))
        idx += n
    print("COM error px: mean", round(float(np.mean(errs)), 1), "max", round(float(np.max(errs)), 1))
    print("top of stack y", round(float(final[:, 1].min()), 1), "(well top", FLOOR - ROWS * CELL, ")")
