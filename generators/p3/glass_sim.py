"""Water-flow simulation for the 'which glass fills first' puzzle.

Each glass is an open-topped container of width w and height h (volume w*h).
Side outlets sit at a height fraction; an open outlet passes on everything that
flows in once the level reaches it (lowest open outlet wins, ties split).
Blocked outlets pass nothing. A full glass overflows over its rim (lost).
"""

GLASSES = {
    # id: x centre, y bottom, width, height
    1: dict(x=540, yb=800, w=150, h=180),
    2: dict(x=290, yb=1110, w=130, h=170),
    3: dict(x=790, yb=1110, w=130, h=170),
    4: dict(x=150, yb=1450, w=150, h=150),
    5: dict(x=420, yb=1450, w=110, h=160),
    6: dict(x=670, yb=1450, w=150, h=140),
    7: dict(x=930, yb=1450, w=90, h=160),
}
OUTLETS = {
    1: [dict(side="L", frac=0.72, to=2, blocked=False), dict(side="R", frac=0.38, to=3, blocked=False)],
    2: [dict(side="L", frac=0.40, to=4, blocked=False), dict(side="R", frac=0.40, to=5, blocked=False)],
    3: [dict(side="L", frac=0.22, to=6, blocked=True), dict(side="R", frac=0.85, to=7, blocked=False)],
}
ORDER = [1, 2, 3, 4, 5, 6, 7]


def simulate(q=600.0, dt=0.0005, tmax=200.0):
    vol = {g: 0.0 for g in GLASSES}
    full_t = {}
    t = 0.0
    hist = []
    while t < tmax and len(full_t) < len(GLASSES):
        inflow = {g: 0.0 for g in GLASSES}
        inflow[1] = q
        for g in ORDER:
            G = GLASSES[g]
            cap = G["w"] * G["h"]
            lvl = vol[g] / cap
            opens = [o for o in OUTLETS.get(g, []) if not o["blocked"] and o["frac"] <= lvl + 1e-9]
            if opens:
                m = min(o["frac"] for o in opens)
                outs = [o for o in opens if abs(o["frac"] - m) < 1e-9]
                for o in outs:
                    inflow[o["to"]] += inflow[g] / len(outs)
            else:
                vol[g] = min(cap, vol[g] + inflow[g] * dt)
                if vol[g] >= cap - 1e-6 and g not in full_t:
                    full_t[g] = t
        t += dt
        if int(t / dt) % 200 == 0:
            hist.append((t, dict(vol)))
    return full_t, hist


if __name__ == "__main__":
    ft, _ = simulate()
    for g, tt in sorted(ft.items(), key=lambda e: e[1]):
        print(g, round(tt, 2))
