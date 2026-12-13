"""Find a gravity-droppable perfect tetromino packing of the well, then write the sim input."""
from psroot import ROOT
import random
import json
import sys

COLS, ROWS = 6, 6
SHAPES = {
    "I": [(0, 0), (1, 0), (2, 0), (3, 0)],
    "O": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "T": [(0, 0), (1, 0), (2, 0), (1, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}


def rotations(cells):
    out, cur = [], cells
    for _ in range(4):
        mx, my = min(x for x, y in cur), min(y for x, y in cur)
        norm = tuple(sorted((x - mx, y - my) for x, y in cur))
        if norm not in out:
            out.append(norm)
        cur = [(-y, x) for x, y in cur]
    return out


ROTS = {k: rotations(v) for k, v in SHAPES.items()}


def solve(seed):
    """Cells use y=0 at the BOTTOM row. Fill bottom-up; every placed piece must rest on
    the floor or a filled cell and have nothing filled above it (so it can drop straight in)."""
    rng = random.Random(seed)
    grid = [[False] * COLS for _ in range(ROWS)]
    placed = []
    counts = {k: 0 for k in SHAPES}

    def first_empty():
        for y in range(ROWS):
            for x in range(COLS):
                if not grid[y][x]:
                    return x, y
        return None

    def ok(cells):
        for x, y in cells:
            if not (0 <= x < COLS and 0 <= y < ROWS) or grid[y][x]:
                return False
        cs = set(cells)
        # nothing filled above any cell (straight drop)
        for x, y in cells:
            for yy in range(y + 1, ROWS):
                if grid[yy][x] and (x, yy) not in cs:
                    return False
        # supported
        if not any(y == 0 or grid[y - 1][x] for x, y in cells):
            return False
        return True

    def rec():
        fe = first_empty()
        if fe is None:
            return True
        fx, fy = fe
        opts = []
        for k in SHAPES:
            for r in ROTS[k]:
                # flip y so the shape reads with y up
                for ax, ay in r:
                    cells = [(fx + x - ax, fy + y - ay) for x, y in r]
                    opts.append((k, cells))
        rng.shuffle(opts)
        opts.sort(key=lambda o: counts[o[0]])  # keep the variety balanced
        seen = set()
        for k, cells in opts:
            key = tuple(sorted(cells))
            if key in seen or (fx, fy) not in cells:
                continue
            seen.add(key)
            if ok(cells):
                for x, y in cells:
                    grid[y][x] = True
                placed.append((k, cells))
                counts[k] += 1
                if rec():
                    return True
                placed.pop()
                counts[k] -= 1
                for x, y in cells:
                    grid[y][x] = False
        return False

    sys.setrecursionlimit(10000)
    if rec():
        return placed
    return None


if __name__ == "__main__":
    for seed in range(1, 200):
        p = solve(seed)
        if p and len({k for k, _ in p}) >= 6:
            break
    print("seed", seed, "pieces", len(p), "".join(k for k, _ in p))
    json.dump({"pieces": p}, open(ROOT + "/tetris/plan.json", "w"))
    g = [["." for _ in range(COLS)] for _ in range(ROWS)]
    for i, (k, cells) in enumerate(p):
        for x, y in cells:
            g[y][x] = k
    for row in reversed(g):
        print("".join(row))
