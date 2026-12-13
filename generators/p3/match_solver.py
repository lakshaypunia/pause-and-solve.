"""Brute-force single-matchstick moves on 7-segment equations."""
import itertools
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
       "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
DIG = {frozenset(v): k for k, v in SEG.items()}
OPS = {"+": frozenset("hv"), "-": frozenset("h")}
OPR = {v: k for k, v in OPS.items()}


def sym_sets(eq):
    """eq like '5+7=2' -> list of (kind, set)."""
    out = []
    for ch in eq:
        if ch.isdigit():
            out.append(("d", frozenset(SEG[ch])))
        elif ch in OPS:
            out.append(("o", OPS[ch]))
        elif ch == "=":
            out.append(("e", frozenset("xy")))
    return out


def to_str(sets):
    s = ""
    for kind, st in sets:
        if kind == "d":
            if st not in DIG:
                return None
            s += DIG[st]
        elif kind == "o":
            if st not in OPR:
                return None
            s += OPR[st]
        else:
            if st != frozenset("xy"):
                return None
            s += "="
    return s


def true_eq(s):
    try:
        l, r = s.split("=")
        if not l or not r or l[0] in "+-" or l[-1] in "+-":
            return False
        for tok in l.replace("+", " ").replace("-", " ").split() + [r]:
            if len(tok) > 1 and tok[0] == "0":
                return False
        return eval(l) == int(r)
    except Exception:
        return False


ALLSEG = {"d": "abcdefg", "o": "hv", "e": ""}


def solutions(eq):
    sets = sym_sets(eq)
    sols = set()
    for i, (ki, si) in enumerate(sets):
        for sg in si:
            if ki == "e":
                continue
            removed = list(sets)
            removed[i] = (ki, si - {sg})
            for j, (kj, sj) in enumerate(removed):
                for sg2 in ALLSEG[kj]:
                    if sg2 in sj:
                        continue
                    if i == j and sg2 == sg:
                        continue
                    new = list(removed)
                    new[j] = (kj, sj | {sg2})
                    s = to_str(new)
                    if s and true_eq(s):
                        sols.add((s, i, j))
    return sols


if __name__ == "__main__":
    good = []
    for a, b in itertools.product(range(10), repeat=2):
        for op in "+-":
            for c in range(0, 19):
                eq = f"{a}{op}{b}={c}"
                if true_eq(eq):
                    continue
                sols = solutions(eq)
                strs = {s for s, i, j in sols}
                if len(strs) == 1:
                    (s, i, j), = list(sols)[:1]
                    cross = all(i != j for _, i, j in sols)
                    good.append((eq, s, cross, len(eq)))
    for g in good:
        if g[2]:
            print(g)
