"""Does a whale end its hunt sooner once a companion that began 3 to 15 min apart has fallen silent? The lead of T-1229 on three pairs it could not use.

three_more_pairs.py clall.txt S06 --plan   counts and power, on hunts dealt out again. The true order is never used
three_more_pairs.py clall.txt S06          the planned score and checks
Rules: plan.md. Prints totals only. Needs NumPy and SciPy."""
import hashlib
import sys
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
ON = {"sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0, "sw14_114b": 4286, "sw15_100a": 0, "sw15_100b": 2751}      # seconds, by cameras (#2023)
OFF = {"sw14_106a": 30625, "sw14_106b": 32120, "sw14_114a": 27988, "sw14_114b": 23360, "sw15_100a": 20510, "sw15_100b": 33920}   # tag came off (#1953)
SILENT, DEEP, LAST, YOUNG, NEAR, FAR, REST = 480, 250, 100, 5.0, 3.0, 15.0, 5.0      # s, m, m, then minutes
DRAWS = 9999


def hunts(path, folder):
    """whale -> [first click, last click] in minutes on the clock of its pair, only hunts whose end was seen"""
    C, h = {t: [] for t in ON}, hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            h.update(line)
            q = line.split()
            if len(q) == 4 and (t := q[2][1:-1].decode()) in C:
                C[t].append(float(q[1]))
    assert h.hexdigest() == CLICKS, "another version of clall.txt"
    out, cut = {}, {}
    for t, c in C.items():
        m = loadmat(Path(folder) / f"{t}prh10.mat", variable_names=["p", "fs"])
        fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
        c = np.unique(c)
        c = c[c <= OFF[t]]
        k = np.flatnonzero(np.diff(c) >= SILENT)
        out[t], cut[t] = [], 0
        for i, j in zip(np.r_[0, k + 1], np.r_[k, len(c) - 1]):
            z = p[int(c[i] * fs):int(c[j] * fs) + 1]
            if c[j] - c[i] < 60 * YOUNG or np.median(z) < DEEP:
                continue
            if c[j] + SILENT > OFF[t] or p[int(c[j] * fs)] < LAST:    # the tag came off before the silence was seen, or the end was not at depth
                cut[t] += 1
                continue
            out[t].append(((c[i] + ON[t]) / 60, (c[j] + ON[t]) / 60))
        out[t] = np.array(out[t])
    return out, cut


class Pairs:
    def __init__(self, H, near=NEAR, far=FAR, order=0, apart=0.0, back=0.0, rest=REST, drop=()):
        self.H = {t: v for t, v in H.items() if t[:8] not in drop}
        self.near, self.far, self.order, self.apart, self.back, self.rest = near, far, order, apart, back, rest
        self.start = {t: v[:, 0] for t, v in self.H.items()}
        self.length = {t: v[:, 1] - v[:, 0] for t, v in self.H.items()}

    def cases(self, L):
        """the listener's hunt less the mean of its own other hunts that got as old, for each end of a companion's hunt during it"""
        out = []
        for a, b in permutations(self.start, 2):
            if a[:8] != b[:8]:
                continue
            gap = self.start[a][:, None] - self.start[b][None]
            for i, j in zip(*np.nonzero((abs(gap) >= self.near) & (abs(gap) < self.far) & (gap * self.order >= 0))):
                end = self.start[b][j] + L[b][j]
                age, x = end - self.back - self.start[a][i], L[a][i]
                if age < YOUNG or x <= age or abs(self.start[a][i] + x - end) < self.apart:
                    continue
                other = np.delete(L[a], i)
                other = other[other > age]
                if len(other):
                    out.append((x - other.mean(), a, b))
        return out

    def score(self, L):
        c = [q[0] for q in self.cases(L)]
        return np.mean(c) if c else np.nan

    def dealt(self, rng):
        """each whale's hunts over its own starts, so that none comes within REST minutes of the next start"""
        out = {}
        for t, L in self.length.items():
            room = np.r_[np.diff(self.start[t]) - self.rest, np.inf]
            room = np.maximum(room, L)                                   # the true order must stay possible
            for _ in range(10000):
                q = rng.permutation(L)
                if (q <= room + 1e-9).all():
                    break
            else:
                raise RuntimeError("no order of the hunts fits: " + t)
            out[t] = q
        return out


def test(g, rng, n=DRAWS):
    null = np.array([g.score(g.dealt(rng)) for _ in range(n)])
    none, null, s = np.isnan(null).mean(), null[~np.isnan(null)], g.score(g.length)
    return s, null.mean(), (1 + (null <= s + 1e-9).sum()) / (1 + len(null)), g.cases(g.length), none


def tell(name, g, rng, n=1999):
    s, chance, p, c, none = test(g, rng, n)
    print(f"  {name:44s} {len(c):2d} cases  {s:+5.1f} min  chance {chance:+5.1f}  effect {s - chance:+5.1f}  p {p:.4f}", flush=True)
    return p


def planted(g, L, rng, share):
    """this share of the listeners still hunting stops within three minutes of the companion's last click"""
    new = {t: v.copy() for t, v in L.items()}
    for a, b in permutations(g.start, 2):
        if a[:8] != b[:8]:
            continue
        for j, t in enumerate(g.start[b]):
            for i in np.flatnonzero((abs(g.start[a] - t) >= g.near) & (abs(g.start[a] - t) < g.far)):
                age = t + L[b][j] - g.start[a][i]
                if YOUNG <= age < L[a][i] and rng.random() < share:
                    new[a][i] = min(new[a][i], age + rng.uniform(0, 3))
    return new


def main():
    H, cut = hunts(sys.argv[1], sys.argv[2])
    g, rng = Pairs(H), np.random.default_rng(1229)
    if "--plan" in sys.argv:
        for t, v in H.items():
            L = v[:, 1] - v[:, 0]
            print(f"{t}: {len(v)} hunts, end not seen {cut[t]}, minutes {np.median(L):.0f} ({L.min():.0f} to {L.max():.0f}), starts 3 to 15 min from one of the companion: "
                  f"{sum(((abs(a - g.start[u]) >= NEAR) & (abs(a - g.start[u]) < FAR)).any() for u in H if u != t and u[:8] == t[:8] for a in v[:, 0])}")
        print("cases by chance %.1f" % np.mean([len(g.cases(g.dealt(rng))) for _ in range(500)]))
        null = lambda L: np.array([(q.length.update(L), q.score(q.dealt(rng)))[1] for q in [Pairs(H)] for _ in range(399)])
        for share in (0, .25, .5, .75, 1):
            hit, eff, n = 0, [], 0
            for _ in range(200):
                L = planted(g, g.dealt(rng), rng, share)
                b, s = null(L), g.score(L)
                b = b[~np.isnan(b)]
                if np.isnan(s) or not len(b):
                    continue
                n += 1
                hit += (1 + (b <= s + 1e-9).sum()) / (1 + len(b)) <= .05
                eff.append(s - b.mean())
            print(f"   {share:.0%} of listeners stop within 3 min: effect {np.mean(eff):+.1f} min, found in {hit / 200:.0%}", flush=True)
        return
    p = tell("PLANNED begun 3 to 15 min apart", g, rng, DRAWS)
    print("  -> " + ("repeated" if p <= .05 else "not repeated"))
    print("each case, minutes against the whale's own other hunts:", ", ".join(f"{a[2:]} {x:+.1f}" for x, a, b in g.cases(g.length)))
    print("checks, no decision")
    tell("not ending within 2 min of the companion", Pairs(H, apart=2), rng)
    tell("any start", Pairs(H, near=0, far=600), rng)
    tell("15 to 60 min apart", Pairs(H, near=15, far=60), rng)
    tell("counted from 10 min before the silence", Pairs(H, back=10), rng)
    tell("listener began later", Pairs(H, order=1), rng)
    tell("listener began earlier", Pairs(H, order=-1), rng)
    tell("hunts dealt without the rest", Pairs(H, rest=-1e9), rng)
    for d in sorted({t[:8] for t in H}):
        tell("without " + d, Pairs(H, drop=(d,)), rng)


if __name__ == "__main__":
    main()
