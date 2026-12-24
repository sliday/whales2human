"""Hunts of two tagged whales that overlap: do their paces rise and fall together, on pairs that same_hunt.py did not use?

    confirm.py CLALL TAGS --old          the eight pairs already opened, against strangers
    confirm.py CLALL TAGS --count        new pairs, number of hunts only
    confirm.py CLALL TAGS --planted      new pairs, with a stranger in place of the real companion
    confirm.py CLALL TAGS --rehearse     everything --score prints, with strangers in place of the companions
    confirm.py CLALL TAGS --score        new pairs, once
"""
import importlib.util, sys
from itertools import combinations
from pathlib import Path
import numpy as np
spec = importlib.util.spec_from_file_location("same_hunt", Path(__file__).with_name("same_hunt.py")); h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h); d = h.d

# seconds to add to the time of each tag. 2010: start times printed to the minute. 2003: clicks on two lists (T-1326). 2014 and 2015: TagOnTime of S19A, as in T-1363, not confirmed by a shared sound
NEW = [{"pm10_222a": 0, "pm10_222b": 960}, {"pm10_228a": 0, "pm10_228b": 6600}, {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
       {"sw14_106a": 0, "sw14_106b": 12898.0}, {"sw14_114a": 0, "sw14_114b": 4286.0}, {"sw15_100a": 0, "sw15_100b": 2751.0}]
DRAWS = 4999


def hunts(rows):
    """Tag to its hunts in order: rows of (time, pace at equal depth), hunts of ten minutes or more."""
    who = np.array([r[0] for r in rows]); y, x = (np.array([r[i] for r in rows]) for i in (2, 3)); X = np.c_[x - 6, (x - 6) ** 2]
    tags = np.unique(who); at = np.searchsorted(tags, who); m = lambda V: V - np.array([V[at == i].mean(0) for i in range(len(tags))])[at]
    e = y - X @ np.linalg.lstsq(m(X), m(y), rcond=None)[0]; out = {}
    for r, v in zip(rows, e):
        out.setdefault(r[0], {}).setdefault(r[1], []).append((r[4], v))
    return {k: [np.array(v) for _, v in sorted(g.items()) if len(v) >= 10] for k, g in out.items()}


def overlaps(H, groups, share=300, whole=True, least=4):
    """(one, other, paces of both in the hunts that share enough seconds, in order of time). whole: pace of the whole hunt, else of the shared part."""
    out = []
    for g in groups:
        for a, b in combinations(g, 2):
            got = []
            for p in H.get(a, []):
                for q in H.get(b, []):
                    p2, q2 = p + [g[a], 0], q + [g[b], 0]; lo, hi = max(p2[0, 0], q2[0, 0]), min(p2[-1, 0], q2[-1, 0])
                    if hi - lo >= share:
                        u, w = (s[:, 1] if whole else s[(s[:, 0] >= lo - 30) & (s[:, 0] <= hi + 30), 1] for s in (p2, q2))
                        if min(len(u), len(w)) >= 8:
                            got.append((lo, u.mean(), w.mean()))
            if len(got) >= least:
                out.append((a, b, np.array(sorted(got))[:, 1:]))
    return out


def unit(v):
    v = v - v.mean(); return v / np.sqrt(v @ v)


def together(P):
    """Correlation of every pair, each weighing its hunts less one."""
    n = np.array([len(v) - 1 for *_, v in P]); return n @ [unit(v[:, 0]) @ unit(v[:, 1]) for *_, v in P] / n.sum()


class Strangers:
    """Whales of other days in place of the companion: as many of their hunts in a row, in their own order."""

    def __init__(self, H, P):
        self.runs = {}
        for i, (a, b, v) in enumerate(P):
            for side, keep in ((0, a), (1, b)):
                self.runs[i, side] = [unit(s[k:k + len(v)]) for t, g in H.items() if t[:-1] != keep[:-1] for s in [np.array([q[:, 1].mean() for q in g])] for k in range(len(s) - len(v) + 1)]

    def draw(self, P, rng, only=None):
        n = np.array([len(v) - 1 for *_, v in P]); r = np.empty((DRAWS if only is None else only, len(P)))
        for i, (_, _, v) in enumerate(P):
            for side in (0, 1):                                            # half of the draws keep the one whale, half the other
                pick = np.arange(side, len(r), 2); S = np.array(self.runs[i, side]); r[pick, i] = S[rng.integers(len(S), size=len(pick))] @ unit(v[:, side])
        return r @ n / n.sum()


def verdict(P, S, rng, draws=None):
    got, null = together(P), S.draw(P, rng, draws); return got, (1 + (null >= got - 1e-12).sum()) / (len(null) + 1), null


def tell(name, P, S, rng):
    got, p, null = verdict(P, S, rng); print(f"{name}: r {got:+.2f}, one-sided p {p:.4f}, strangers {null.mean():+.2f} with 95% below {np.quantile(null, .95):+.2f}; {len(P)} pairs, {len({a[:-1] for a, *_ in P})} days, {sum(len(v) for *_, v in P)} hunts")


def full(H, P, narrow):
    S = Strangers(H, P); rng = np.random.default_rng(20261224); tell("THE VOTE, hunts that share five minutes, pace of the whole hunt", P, S, rng)
    print("    pair by pair:", ", ".join(f"{a}/{b[-1]} {unit(v[:, 0]) @ unit(v[:, 1]):+.2f} ({len(v)})" for a, b, v in P))
    print("Beside it, no decision")
    for q in sorted({a[:-1] for a, *_ in P}):
        Q = [x for x in P if x[0][:-1] != q]; tell(f"    without {q}", Q, Strangers(H, Q), rng)
    tell("    ten minutes shared, pace of the shared part, as in same_hunt.py", narrow, Strangers(H, narrow), rng)
    Q = [(a, b, np.r_[np.c_[v[1:, 0], v[:-1, 1]], np.c_[v[:-1, 0], v[1:, 1]]]) for a, b, v in P]; print(f"    one hunt apart: r {together(Q):+.2f}")


def planted(H, P, tries=400):
    rng, S = np.random.default_rng(11), Strangers(H, P)
    for r in (0, .2, .3, .4, .5, .6):
        hit = []
        for _ in range(tries):
            Q = []
            for i, (a, b, v) in enumerate(P):
                s = S.runs[i, 0]; x, z = unit(v[:, 0]), s[rng.integers(len(s))]; c = unit(rng.standard_normal(len(v)))
                Q.append((a, b, np.c_[np.sqrt(1 - r) * x + np.sqrt(r) * c, np.sqrt(1 - r) * z + np.sqrt(r) * c]))
            hit.append(verdict(Q, S, rng, 499)[:2])
        hit = np.array(hit); print(f"  shared part {r}: reads {hit[:, 0].mean():+.2f}, found in {np.mean(hit[:, 1] <= .05):.0%}", flush=True)


def disguised(H, P, seed=4):
    """Real companions out, strangers in."""
    S, rng = Strangers(H, P), np.random.default_rng(seed); return [(a, b, np.c_[v[:, 0], S.runs[i, 0][rng.integers(len(S.runs[i, 0]))]]) for i, (a, b, v) in enumerate(P)]


if __name__ == "__main__":
    H = hunts(d.minutes(*sys.argv[1:3])[0]); groups = h.CLOCK if "--old" in sys.argv else NEW
    P, narrow = overlaps(H, groups), overlaps(H, groups, 600, False)
    print(f"pairs {len(P)}, days {len({a[:-1] for a, *_ in P})}, hunts {sum(len(v) for *_, v in P)}:", ", ".join(f"{a}/{b[-1]} {len(v)}" for a, b, v in P))
    if "--planted" in sys.argv:
        planted(H, P)
    if "--rehearse" in sys.argv:
        print("REHEARSAL, no real companion in it"); full(H, disguised(H, P), disguised(H, narrow))
    if "--old" in sys.argv or "--score" in sys.argv:
        full(H, P, narrow)
