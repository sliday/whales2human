"""Separate recount for joint_switch.py. Shares no code with it or with agreement_scale.py.

python3 -I experiments/joint_switch_check.py DIALOGUES
"""
import csv
import hashlib
import io
import sys
from collections import defaultdict

import numpy as np

WANT = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
raw = open(sys.argv[1], "rb").read()
got = hashlib.sha256(raw).hexdigest()
if got != WANT:
    sys.exit(f"refused: input SHA-256 is {got}, expected {WANT}")
print("input SHA-256 verified:", got)

calls = []
for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
    n = int(r["nClicks"])
    if n < 3:
        continue
    g = [float(r["ICI%d" % j]) for j in range(1, n)]
    top, low = max(g), min(g)
    form = "long" if n > 10 else (n,) if top / low < 1.5 else (n, *[x * x > top * low for x in g])
    c = (r["REC"], r["Whale"], float(r["TsTo"]), form, g)
    if not any(o[0][:5] == c[0][:5] and len(o[4]) == len(g) and max(abs(a - b) for a, b in zip(o[4], g)) < .002
               and (o[0][5] != c[0][5] or (o[0] == c[0] and abs(o[2] - c[2]) < .5)) for o in calls):
        calls.append(c)
ep = defaultdict(lambda: defaultdict(list))
for c in calls:
    ep[c[0]][c[1]].append((c[2], c[3], sum(c[4])))
voices = []                                     # (episode, times, kinds)
for e, w in ep.items():
    for v in w.values():
        if len(v) >= 4:
            v.sort(key=lambda x: x[0])
            voices.append((e, [x[0] for x in v], [x[1] for x in v], [x[2] for x in v]))
pairs, base = [], np.cumsum([0] + [len(v[1]) - 1 for v in voices])
for x, (e, t, _, _) in enumerate(voices):
    for y in range(x + 1, len(voices)):
        if voices[y][0] == e:
            u = voices[y][1]
            for i in range(len(t) - 1):
                for j in range(len(u) - 1):
                    if min(t[i + 1], u[j + 1]) - max(t[i], u[j]) > .5 * min(t[i + 1] - t[i], u[j + 1] - u[j]):
                        pairs.append((base[x] + i, base[y] + j, e[2:5]))
I, J = (np.array([p[k] for p in pairs]) for k in (0, 1))
day = np.array([p[2] for p in pairs])
gap = np.concatenate([np.log(np.diff(v[1])) for v in voices])
early = np.concatenate([np.arange(len(v[1]) - 1) < 3 for v in voices]) * 1.
size = np.array([len(v[1]) - 1 for v in voices])
later = [k for k, (e, *_) in enumerate(voices) if any(o[0] == e for o in voices[:k])]
days = sorted({d for d in day if (day == d).sum() >= 20})
print(len(voices), "voices,", int(base[-1]), "steps,", len(pairs), "pairs")


def score(kinds):
    change = [np.array([a != b for a, b in zip(k, k[1:])]) * 1. for k in kinds]
    odds = np.concatenate([np.full(len(c), np.log((c.sum() + .5) / (len(c) - c.sum() + .5))) for c in change])
    c = np.concatenate(change)
    X = np.stack([np.ones(len(c)), gap, early, odds], 1)
    beta = np.array([0., 0., 0., 1.])
    for _ in range(6):                          # weighted least squares on the working response
        eta = X @ beta
        p = 1 / (1 + np.exp(-eta))
        s = np.sqrt(np.maximum(p * (1 - p), 1e-9))
        beta = np.linalg.lstsq(X * s[:, None], s * eta + (c - p) / s, rcond=None)[0]
    p = 1 / (1 + np.exp(-X @ beta))
    z = (c - p)[I] * (c - p)[J] / np.sqrt((p * (1 - p))[I].mean() * (p * (1 - p))[J].mean())
    by = [z[day == d].mean() for d in days]
    big = days.index("061")
    rest = [b for k, b in enumerate(by) if k != big]
    return np.array([z.mean(), z[day != "061"].mean(), np.mean(by), np.mean(rest), *by])


rng = np.random.default_rng(11)
kinds = [v[2] for v in voices]
real = score(kinds)
null = []
for _ in range(1000):
    k = list(kinds)
    for v in later:
        s = rng.integers(1, len(k[v]))
        k[v] = k[v][s:] + k[v][:s]
    null.append(score(k))
null = np.array(null)
for i, name in enumerate(["all pairs", "without 2 March 2015", "dates equal", "dates equal without 2 March 2015", *("date " + d for d in days)]):
    up = (1 + (null[:, i] >= real[i] - 1e-12).sum()) / 1001
    print(f"{name}: {real[i]:+.3f}, rotated {null[:, i].mean():+.3f} [{np.quantile(null[:, i], .025):+.3f}, {np.quantile(null[:, i], .975):+.3f}], p higher {up:.3f}, p lower {(1 + (null[:, i] <= real[i] + 1e-12).sum()) / 1001:.3f}")

print("POST HOC: what lies behind the difference between 2 March 2015 and the other dates?")
crowd = defaultdict(int)
for e, *_ in voices:
    crowd[e] += 1
people = np.array([crowd[voices[k][0]] for k in np.repeat(np.arange(len(voices)), size)])[I]
own = np.repeat(np.arange(len(voices)), size)
start = np.repeat(base[:-1], size)


def surprise(kinds):
    c = np.concatenate([np.array([a != b for a, b in zip(k, k[1:])]) * 1. for k in kinds])
    odds = np.array([np.log((c[own == v].sum() + .5) / ((1 - c[own == v]).sum() + .5)) for v in range(len(voices))])[own]
    X = np.stack([np.ones(len(c)), gap, early, odds], 1)
    beta = np.array([0., 0., 0., 1.])
    for _ in range(6):
        p = 1 / (1 + np.exp(-X @ beta))
        s = np.sqrt(np.maximum(p * (1 - p), 1e-9))
        beta = np.linalg.lstsq(X * s[:, None], s * (X @ beta) + (c - p) / s, rcond=None)[0]
    p = 1 / (1 + np.exp(-X @ beta))
    return c, c - p, p * (1 - p)


out = day != "061"
masks = {"2 March, two voices": ~out & (people == 2), "2 March, three voices or more": ~out & (people > 2),
         "others, two voices": out & (people == 2), "others, three voices or more": out & (people > 2)}
end = np.concatenate([np.array([k for k in range(len(v[2]) - 1)]) for v in voices])
code = {f: i for i, f in enumerate(dict.fromkeys(f for v in voices for f in v[2]))}


def looks(kinds):
    c, z, v = surprise(kinds)
    f = lambda i, j: (z[i] * z[j]).mean() / np.sqrt(v[i].mean() * v[j].mean())
    r = [f(I[m], J[m]) if m.sum() > 30 else np.nan for m in masks.values()]
    for m in (out, ~out):                       # the partner's step 1, 2 or 3 further on or back
        for lag in (1, 2, 3):
            i, j = [], []
            for s in (lag, -lag):
                ok = m & (J + s >= start[J]) & (J + s < start[J] + size[own[J]])
                i.append(I[ok]); j.append(J[ok] + s)
            r.append(f(np.concatenate(i), np.concatenate(j)))
    to = np.array([code[x] for k in kinds for x in k[1:]])
    both = (c[I] * c[J]) > 0
    r += [(to[I] == to[J])[both & m].mean() for m in (out, ~out)]
    was = np.array([code[x] for k in kinds for x in k[:-1]])
    swap = both & ((to[I] == was[J]) | (to[J] == was[I]))
    two = masks["others, two voices"]
    apart = ~(both & (to[I] == to[J]))          # drop joint changes that end in the same kind
    return np.array(r + [f(I[m], J[m]) for m in (out & apart, out & ~swap, out & ~(swap | ~apart), out & clear, two & clear, two & ~(swap | ~apart), two & clear & ~(swap | ~apart))])


# no overlap between any call of one step and any call of the other
at = np.array([(v[1][k], v[1][k] + v[3][k], v[1][k + 1], v[1][k + 1] + v[3][k + 1]) for v in voices for k in range(len(v[1]) - 1)])
clear = np.ones(len(I), bool)
for x in (0, 2):
    for y in (0, 2):
        clear &= (at[I, x] > at[J, y + 1] + .1) | (at[J, y] > at[I, x + 1] + .1)
print(f"  pairs of steps without overlapping calls: {(out & clear).sum()} of {out.sum()} on the other dates")
real = looks(kinds)
null = []
for _ in range(400):
    k = list(kinds)
    for v in later:
        s = rng.integers(1, len(k[v]))
        k[v] = k[v][s:] + k[v][:s]
    null.append(looks(k))
null = np.array(null)
names = [f"{n} ({m.sum()} pairs)" for n, m in masks.items()] + [f"{w}, partner's step {g} away" for w in ("others", "2 March") for g in (1, 2, 3)] + \
    ["others, same kind after a joint change", "2 March, same kind after a joint change", "others, without joint changes to the same kind", "others, without joint changes where one takes the other's old kind", "others, without both of these",
     "others, no overlapping calls", "others, two voices, no overlapping calls", "others, two voices, without same or traded kinds", "others, two voices, no overlap, no same or traded kinds"]
for i, n in enumerate(names):
    print(f"  {n}: {real[i]:+.3f}, rotated {null[:, i].mean():+.3f}, p higher {(1 + (null[:, i] >= real[i] - 1e-12).sum()) / 401:.3f}")
