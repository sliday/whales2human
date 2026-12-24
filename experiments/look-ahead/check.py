"""Second program, no shared code: like with like. Usage: check.py clall.txt ListOfTagsUsed.txt

Every 15 s of the search phase: depth now, vertical speed over the last 20 s, mean gap over the last 15 s, depth 45 s later. Two moments of
one dive are a pair if depth differs by less than 40 m and speed by less than 0.15 m/s, and the gaps by 5% or more. The question is
whether the one with the longer gap goes deeper. A tag gives the share of its pairs, chance is one half.
"""
import csv
import re
import sys

import numpy as np

rng = np.random.default_rng(7)
place, data = {}, {}
with open(sys.argv[2]) as f:
    text = f.read()
sep = max(",;\t ", key=text.split("\n")[0].count)
r = csv.reader(text.strip().split("\n"), delimiter=sep)
head = next(r)
for x in r:
    x = x[-len(head):]
    place[x[head.index("tag")]] = x[head.index("location")]
with open(sys.argv[1]) as f:
    next(f)
    for x in csv.reader(f, delimiter=" "):
        if x[3] != "NA":
            data.setdefault(x[2], []).append((float(x[1]), float(x[3])))
for word, want in (("Dominica", True), ("other seas", False)):
    share, pairs, later = {}, 0, []
    for tag, v in data.items():
        if (place.get(tag) == "Dominica" or bool(re.match(r"sw1[456]_", tag))) != want:
            continue
        v = np.array(sorted(v))
        t, z = v.T
        g = np.append(np.diff(t), 99)
        edge = np.concatenate([[0], np.flatnonzero(g[:-1] > 180) + 1, [len(t)]])
        good = total = 0
        n = 0
        for a, b in zip(edge, edge[1:]):
            if b - a < 300 or z[a:b].max() < 200:
                continue
            deep = np.flatnonzero(z[a:b] > .7 * z[a:b].max()) + a
            m = []
            for s in np.arange(t[deep[0]] + 40, t[deep[-1]] - 50, 15):
                k = slice(np.searchsorted(t, s - 40), np.searchsorted(t, s + 46))
                if k.stop - k.start < 20 or g[k].min() < .25 or g[k][:-1].max() > 4:
                    continue
                i = slice(np.searchsorted(t, s - 15), np.searchsorted(t, s) - 1)
                d = np.interp([s - 20, s, s + 45], t, z)
                m.append((d[1], (d[1] - d[0]) / 20, np.log(g[i].mean()), d[2] - d[1]))
            n += len(m)
            if len(m) < 4:
                continue
            m = np.array(m)
            i, j = np.triu_indices(len(m), 1)
            k = (np.abs(m[i, 0] - m[j, 0]) < 40) & (np.abs(m[i, 1] - m[j, 1]) < .15) & (np.abs(m[i, 2] - m[j, 2]) > .05)
            s = np.sign((m[i, 2] - m[j, 2]) * (m[i, 3] - m[j, 3]))[k]
            good, total = good + (s > 0).sum(), total + len(s)
        if total >= 30 and n >= 60:
            share[tag] = good / total
            pairs += total
    x = np.array(list(share.values()))
    z = np.array([(rng.choice([-1, 1], len(x)) * (x - .5)).mean() for _ in range(40000)])
    print(f"{word}: {len(x)} tags, {pairs} pairs, the one with the longer gap goes deeper in {100 * x.mean():.1f}%, over half on {(x > .5).sum()}, one-sided p {np.mean(z >= x.mean() - .5):.4f}")
