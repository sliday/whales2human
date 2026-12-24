"""Reviewer's check of T-2405, written from the text of plan.md. Nothing is imported from the other programs here.
    python3 -I check.py accessory.csv.zip > check.txt        needs numpy
Part 1 makes the dives again from the archive. Part 2 is the planned score. Part 3 was chosen after the result was known."""
import csv
import io
import sys
import zipfile
from collections import Counter
from datetime import datetime
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

W = ("4400837", "4405841", "4405843", "4405963")
ZERO = datetime(2007, 3, 27)
m = lambda s: (datetime.fromisoformat(s[:19].replace("T", " ")) - ZERO).total_seconds() / 60
FIRST, LO, HI, LAST = map(m, ("2007-03-27 18:50:00", "2007-03-27 21:50:00", "2007-03-30 00:00:00", "2007-03-30 03:00:00"))
rng = np.random.default_rng(424242)


def from_archive(path):
    raw = {w: {} for w in W}
    z = zipfile.ZipFile(path)
    name = [n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n][0]
    for r in csv.DictReader(io.TextIOWrapper(z.open(name), "utf-8")):
        w, s = r["individual-local-identifier"], r["timestamp"]
        if w in raw and r["bar:barometric-depth"]:                                # the whole record, it sets the zero
            t = (int(s[8:10]) + 31 * (int(s[5:7]) - 3) - 27) * 86400 + int(s[11:13]) * 3600 + int(s[14:16]) * 60 + float(s[17:])
            raw[w][t] = -float(r["bar:barometric-depth"])
    out = {}
    for w, x in raw.items():
        t = np.array(sorted(x)); d = np.array([x[k] for k in t])
        d = d - Counter(d[d < 6]).most_common(1)[0][0]
        deep = np.r_[False, d >= 10, False].astype(int)
        a, b = np.flatnonzero(np.diff(deep) == 1), np.flatnonzero(np.diff(deep) == -1)      # deep stretch = a .. b-1
        out[w] = np.array([(t[i - 1] / 60, t[j] / 60) for i, j in zip(a, b)
                           if i > 0 and j < len(t) and d[i:j].max() >= 200 and t[i] - t[0] >= 600])
    return out


def from_table():
    out = {w: [] for w in W}
    for r in csv.DictReader(open(Path(__file__).with_name("dives.csv"))):
        if r["whale"] in out:
            out[r["whale"]].append((m(r["leaves"]), m(r["back"])))
    return {w: np.array(v) for w, v in out.items()}


def cases(S, E, lo=LO, hi=HI, near=2):
    """every joint coming up: pair, the two dives, gap of the starts"""
    out = []
    for a, b in combinations(W, 2):
        g = np.abs(E[a][:, None] - E[b])
        j = g.argmin(1)
        for i in np.flatnonzero((g.min(1) <= near) & (E[a] >= lo) & (E[a] < hi)):
            out.append((a, b, i, j[i], abs(S[a][i] - S[b][j[i]])))
    return out


def count(S, E, **k):
    s = np.array([c[4] for c in cases(S, E, **k)])
    return (s <= 5).sum(), (s > 5).sum(), (s > 10).sum()


def runs(n):
    k = rng.integers(6)
    return np.split(np.arange(n), range(k, n, 6)) if k else np.split(np.arange(n), range(6, n, 6))


def planned(S, L):
    return S, {w: S[w] + L[w][np.concatenate([rng.permutation(r) for r in runs(len(S[w]))])] for w in W}


PERM = {n: np.array(list(permutations(range(n)))) for n in range(1, 7)}


def fitting(S, L):
    """All orders of a run in which every dive ends at least 1 min before the next start (or as late as it really did) are listed,
    and one is drawn. No chain, so nothing can mix badly."""
    E = {}
    for w in W:
        room, o = np.maximum(np.r_[np.diff(S[w]) - 1, np.inf], L[w]), []
        for r in runs(len(S[w])):
            if len(r):
                p = L[w][r][PERM[len(r)]]
                p = p[(p <= room[r] + 1e-9).all(1)]
                o.append(p[rng.integers(len(p))])
        E[w] = S[w] + np.concatenate(o)
    return S, E


def cycles(S, L):
    """A dive and the time at the surface after it stay together and change places as one within runs of six: no impossible dive, but common starts move"""
    S2, E = {}, {}
    for w in W:
        c = np.r_[np.diff(S[w]), L[w][-1] + 10]
        k = np.concatenate([rng.permutation(r) for r in runs(len(c))])
        S2[w] = S[w][0] + np.r_[0, np.cumsum(c[k])[:-1]]
        E[w] = S2[w] + L[w][k]
    return S2, E


def say(name, real, null):
    p = (1 + (null >= real).sum()) / (1 + len(null))
    print(f"{name:66s} {real:3d} by chance {null.mean():5.2f} ({np.percentile(null, 2.5):.0f} to {np.percentile(null, 97.5):.0f}) p {p:.4f}", flush=True)


table = from_table()
if len(sys.argv) > 1:
    mine = from_archive(sys.argv[1])
    print("PART 1. Dives made again from the archive, against dives.csv, up to 30 March 03:00")
    for w in W:
        x, y = (v[(v[:, 0] >= FIRST) & (v[:, 0] < LAST)] for v in (mine[w], table[w]))
        same = len(x) == len(y)
        print(f"  {w}: {len(x)} and {len(y)} dives, largest difference {np.abs(x - y).max() * 60 if same else float('nan'):.1f} s")
d = {w: v[(v[:, 0] >= FIRST) & (v[:, 0] < LAST)] for w, v in table.items()}
S, E = {w: v[:, 0] for w, v in d.items()}, {w: v[:, 1] for w, v in d.items()}
L = {w: E[w] - S[w] for w in W}

print("\nPART 2. The planned score")
r = count(S, E)
null = np.array([count(*planned(S, L)) for _ in range(19999)])
say("dives begun within 5 min", r[0], null[:, 0])
say("dives begun more than 5 min apart (decides, limit .025)", r[1], null[:, 1])
say("all", r[0] + r[1], null[:, 0] + null[:, 1])
g = lambda S, E: [abs(E[a][i] - E[b][j]) for a, b in combinations(W, 2) for s in [np.abs(S[a][:, None] - S[b])]
                  for i, j in enumerate(s.argmin(1)) if LO <= S[a][i] < HI and s[i, j] < 5 and s[:, j].argmin() == i]
e = g(S, E); ne = np.array([np.median(g(*planned(S, L))) for _ in range(9999)])
print(f"set of T-1434: {len(e)} pairs, {np.median(e):.2f} min between ends, by chance {np.median(ne):.2f}, p {(1 + (ne <= np.median(e) + 1e-9).sum()) / 10000:.4f} (limit .05)")

print("\nPART 3. After the result")
over = np.mean([np.mean(np.concatenate([(planned(S, L)[1][w][:-1] > S[w][1:]) for w in W])) for _ in range(300)])
print(f"planned dealing: {over:.0%} of dealt dives outlast the whale's own next start")
f = np.array([count(*fitting(S, L)) for _ in range(9999)]); say("apart > 5, no dive outlasts the next start (all orders listed)", r[1], f[:, 1]); say("apart > 10, the same", r[2], f[:, 2])
say("within 5, the same", r[0], f[:, 0])
c = np.array([count(*cycles(S, L)) for _ in range(9999)]); say("apart > 5, dive and following rest dealt as one", r[1], c[:, 1])
say("all, the same", r[0] + r[1], c[:, 0] + c[:, 1])

t = null[:, 0] + null[:, 1]
k = t >= 50
print(f"dealings whose total is 50 or more, as was known before the plan: {k.sum()} of {len(t)}; of these {(null[k, 1] >= 28).mean():.0%} have 28 or more cases begun apart, {(null[k, 1] >= 30).mean():.0%} have 30 or more")


def surface(S, E):
    """cases begun > 5 min apart in which the later whale was still at the surface, between two of its deep dives,
    when the first one went down, and those in which it was already, or still, below on an earlier dive"""
    up = down = 0
    for a, b, i, j, s in cases(S, E):
        if s > 5:
            (w, n), t0 = ((b, j), S[a][i]) if S[b][j] > S[a][i] else ((a, i), S[b][j])
            if n and E0[w][n - 1] <= t0:
                up += 1
            else:
                down += 1
    return up, down


E0 = E                                                  # where the whale really was when the first one left
q = np.array([surface(*planned(S, L)) for _ in range(4999)]); v = surface(S, E)
rest = np.concatenate([S[w][1:] - E[w][:-1] for w in W])
print(f"time between two deep dives, min: median {np.median(rest):.1f}, middle half {np.percentile(rest, 25):.1f} to {np.percentile(rest, 75):.1f}")
say("begun > 5 apart, later whale not on a deep dive as the first left", v[0], q[:, 0])
say("begun > 5 apart, later whale still below on its dive before", v[1], q[:, 1])
q = np.array([surface(*fitting(S, L)) for _ in range(4999)])
say("  the first, no dive outlasts the next start", v[0], q[:, 0])
say("  the second, no dive outlasts the next start", v[1], q[:, 1])
for a, b in combinations(W, 2):
    h = lambda S, E: sum(c[0] == a and c[1] == b and c[4] > 5 for c in cases(S, E))
    say(f"apart > 5, only {a} and {b}", h(S, E), np.array([h(*planned(S, L)) for _ in range(1999)]))

print("\nfalse alarms of the planned test in whales with no link that keep their starts and never dive past their own next start")
got = []
for _ in range(400):
    s2, e2 = fitting(S, L)
    l2 = {w: e2[w] - s2[w] for w in W}
    x = count(s2, e2)[1]
    n = np.array([count(*planned(s2, l2))[1] for _ in range(300)])
    n2 = np.array([count(*fitting(s2, l2))[1] for _ in range(300)])
    got.append((x, n.mean(), n2.mean(), (1 + (n >= x).sum()) / 301, (1 + (n2 >= x).sum()) / 301))
got = np.array(got)
print(f"  apart {got[:, 0].mean():.1f}, planned chance {got[:, 1].mean():.1f}, stricter chance {got[:, 2].mean():.1f}; 'they meet' at .025 in {(got[:, 3] <= .025).mean():.1%} by the planned chance, {(got[:, 4] <= .025).mean():.1%} by the stricter one, 400 worlds")
