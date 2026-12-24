"""Replay paired-dive-plan.md. Optional --rows prints each complete forecast."""
import hashlib
import sys
from collections import Counter, namedtuple
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

import numpy as np
import rdata

DATES = {"241": (29, 30765.4, 34995.4), "248": (5, 16434, 23020)}
Issue = namedtuple("Issue", "b t dive depth speed h other drift lost y prior")


def read(root):
    for line in Path(__file__).with_name("pressure-time.sha256").read_text().splitlines():
        digest, name = line.split()
        with (root/name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)
    table = rdata.read_rda(root/"S160W/Supplementary_data.Rdata")["mtab"]
    raw = {f'"sw19_{d}{b}"': [] for d in DATES for b in "ab"}
    with (root/"S429C/clall.txt").open() as f:
        next(f)
        for line in f:
            _, s, tag, z = line.split()
            if tag in raw and np.isfinite(float(z)) and np.isfinite(float(s)):
                raw[tag].append(float(s))
    for d, (day, *origins) in DATES.items():
        zero = datetime(2019, 8 if day == 29 else 9, day, tzinfo=timezone.utc).timestamp()
        pressure, clicks = {}, []
        for b, origin in zip("ab", origins):
            tag = "sw19_" + d + b
            a = table[table.ind == tag]
            p = {t-zero: z for t, z in zip(a.datetime, a.depth_first) if np.isfinite(z)}
            assert len(p) == np.isfinite(a.depth_first).sum()
            pressure[b] = p
            clicks.append(np.unique(raw[f'"{tag}"']) + origin)
            print(tag, "depths/missing/unique marks", len(p), len(a)-len(p), len(clicks[-1]))
        yield d, pressure, clicks


def classify(t, clicks):
    halves = []
    for end in (t-40, t-10):
        a, b = [x[slice(*x.searchsorted([end-30, end], side="right"))] for x in clicks]
        if any(len(x) < 8 or not .2 <= np.median(np.diff(x)) <= 2 for x in (a, b)):
            return "inactive", ()
        delta = b[None, :-4] - a[:-4, None]
        ok = (delta >= -3) & (delta < 3)
        for i in range(4):
            x, y = [np.diff(z)[i:i+len(z)-4] for z in (a, b)]
            ok &= (x[:, None] > .2) & (abs(x[:, None]-y) < .002)
        halves.append((ok.any(), int((ok.sum(axis=1) > 1).sum())))
    label = ("continue" if halves[1][0] else "lost") if halves[0][0] else "no_first"
    return label, tuple(n for _, n in halves)


def select(p, clicks):
    rows = []
    for b, other in (("a", "b"), ("b", "a")):
        B, A = p[b], p[other]
        times = np.array(sorted(A))
        counts = Counter()
        for t in sorted(B):
            if B[t] > 20 and B.get(t-60, 0) <= 20:
                dive = (b, t)
            k = times.searchsorted(t, side="right")-1
            if k < 0 or t-times[k] >= 60:
                counts["no_A"] += 1
                continue
            u = times[k]
            if any(t-60*j not in B for j in range(7)) or u-60 not in A or u-120 not in A:
                counts["history"] += 1
                continue
            if min(A[u], B[t]) <= 20:
                counts["shallow"] += 1
                continue
            label, amb = classify(t, clicks)
            assert (label, amb) == classify(t, [x[x <= t-10] for x in clicks])
            counts[label] += 1
            counts["ambiguous_starts"] += sum(amb)
            if label in ("inactive", "no_first"):
                continue
            v = [B[t-60*j]-B[t-60*(j+1)] for j in range(6)]
            h = lambda j: (abs(v[j]-v[j+1])+abs(v[j+1]-v[j+2]))/2
            if t+60 not in B:
                counts["missing_"+label] += 1
                continue
            rows.append(Issue(b, t, dive, B[t], v[0], h(0), A[u], A[u]-A[u-60],
                              label == "lost", abs(B[t+60]-B[t]-v[0]), abs(v[2]-v[3])-h(3)))
        print(b, dict(counts))
    return rows


def matches(rows):
    lost = [r for r in rows if r.lost]
    cont = [r for r in rows if not r.lost]
    edges = {r: sorted((s for s in cont if r.dive == s.dive and abs(r.t-s.t) <= 600
                        and all(abs(x-y) <= limit for x, y, limit in
                                zip(r[3:8], s[3:8], (100, 15, 10, 100, 15)))),
                       key=lambda s: (abs(r.t-s.t), s.t)) for r in lost}
    greedy, maximum = {}, {}

    def augment(r, seen):
        for s in edges[r]:
            if s not in seen:
                seen.add(s)
                if s not in maximum or augment(maximum[s], seen):
                    maximum[s] = r
                    return True
        return False

    for r in lost:
        for s in edges[r]:
            if s not in greedy:
                greedy[s] = r
                break
        augment(r, set())
    return greedy, maximum


def gain(e, flag):
    return abs(e)-abs(e-5*flag)


def overlap(rows):
    """Post hoc counts of edges before one-to-one pairing, without scoring."""
    limits = (600, 100, 15, 10, 100, 15)
    edges = []
    for r in rows:
        for s in rows:
            if r.lost and not s.lost and r.dive == s.dive:
                differences = [abs(r.t-s.t)] + [abs(a-b) for a, b in zip(r[3:8], s[3:8])]
                edges.append([v <= limit for v, limit in zip(differences, limits)])
    print('same dive then successive constraints',
          [sum(all(e[:i]) for e in edges) for i in range(7)])
    print('omit one constraint at a time',
          [sum(all(e[:i]+e[i+1:]) for e in edges) for i in range(6)])


def report(rows, verbose):
    pairs, best = matches(rows)
    diff = [r.y-r.h-(s.y-s.h) for s, r in pairs.items()]
    dives = sorted({r.dive for r in rows})
    loose = 0
    rotation = {}
    for b in "ab":
        group = [r for r in rows if r.b == b]
        for i, r in enumerate(group):
            rotation[r] = group[i-1].lost
    gains = [gain(r.y-r.h, r.lost) for r in rows]
    if verbose:
        for r, g in zip(rows, gains):
            print(r.b, r.t, r.dive[1], int(r.lost), r.y, r.h, abs(r.y-r.h), abs(r.y-r.h-5*r.lost), g)
    for d in dives:
        group = [r for r in rows if r.dive == d]
        n = sum(r.lost for r in group)
        loose += min(n, len(group)-n)
        print("dive", *d, len(group), n, *(sum(s.dive == d for s in m) for m in (pairs, best)),
              min(n, len(group)-n))
    lost = sum(r.lost for r in rows)
    print("N lost dives affected pairs paired-dives maximum loose contrast", len(rows), lost,
          len(dives), len({r.dive for r in rows if r.lost}), len(pairs),
          len({s.dive for s in pairs}), len(best), loose, mean(diff) if diff else None)
    if not rows:
        return
    base = mean(abs(r.y-r.h) for r in rows)
    G = mean(gains)
    assert abs(G-(base-mean(abs(r.y-r.h-5*r.lost) for r in rows))) < 1e-10
    print("MAEs G ceiling all rotated prior", base, base-G, G, 5*lost/len(rows),
          mean(gain(r.y-r.h, True) for r in rows), mean(gain(r.y-r.h, rotation[r]) for r in rows),
          mean(gain(r.prior, r.lost) for r in rows))
    print("signs", Counter(int(np.sign(g)) for g in gains))
    if len(dives) > 1:
        deleted = [mean(g for r, g in zip(rows, gains) if r.dive != d) for d in dives]
        print("deletion", min(deleted), max(deleted))


if __name__ == "__main__":
    for d, p, (a, b) in read(Path(sys.argv[1])):
        for shift in (0, -3, 3):
            print(d, shift)
            rows = select(p, [a, b+shift])
            labels = {(r.b, r.t): r.lost for r in rows}
            if not shift:
                original = labels
                overlap(rows)
            print("removed added flipped", len(original.keys()-labels.keys()),
                  len(labels.keys()-original.keys()), sum(original[k] != labels[k]
                  for k in original.keys() & labels.keys()))
            report(rows, "--rows" in sys.argv)
