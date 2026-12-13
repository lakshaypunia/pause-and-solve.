"""Count triangles formed by a set of drawn line segments."""
import itertools
import numpy as np

EPS = 1e-6


def seg_intersect(a, b):
    (x1, y1), (x2, y2) = a
    (x3, y3), (x4, y4) = b
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < EPS:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    return None


def count_triangles(segs):
    pts = []

    def key(p):
        for i, q in enumerate(pts):
            if abs(p[0] - q[0]) < 1e-3 and abs(p[1] - q[1]) < 1e-3:
                return i
        pts.append(p)
        return len(pts) - 1

    on = [set() for _ in segs]
    for i, s in enumerate(segs):
        on[i].add(key(s[0])); on[i].add(key(s[1]))
    for i, j in itertools.combinations(range(len(segs)), 2):
        p = seg_intersect(segs[i], segs[j])
        if p is not None:
            k = key(p)
            on[i].add(k); on[j].add(k)

    def connected(a, b):
        return any(a in s and b in s for s in on)

    def collinear(a, b, c):
        (x1, y1), (x2, y2), (x3, y3) = pts[a], pts[b], pts[c]
        return abs((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1)) < 1e-3

    tris = []
    for a, b, c in itertools.combinations(range(len(pts)), 3):
        if connected(a, b) and connected(b, c) and connected(a, c) and not collinear(a, b, c):
            tris.append((a, b, c))
    return len(tris), pts
