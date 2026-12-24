"""Recount the gap-order study directly from the two input tables.

Usage: python -I check.py DATA_DIRECTORY. No scorer imports or fitted values.
"""
import csv
import hashlib
import sys
from collections import defaultdict, namedtuple
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from itertools import product
from math import fsum, log
from pathlib import Path
from statistics import mean

FILES = (
    ("retagged.csv", 41, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    ("sperm-whale-dialogues.csv", 29, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
)
GROUPS = "106a 114b 119b 061b 078a 085a 090b+091b 097a+100b 103a 115b 133a+134a"
BLOCK = {"sw" + tag: g for g in GROUPS.split() for tag in g.split("+")}
US = 1_000_000
H = 2 * US
END = dict(zip(list(BLOCK)[:7], [30655, 23390, 31620, 26830, 35600, 34260, 32485]))
Cue = namedtuple("Cue", "rec s t role shape prior")


def ticks(x):
    return int((Decimal(x) * US).to_integral_value(rounding=ROUND_HALF_UP))


def load(root, spec, common=False):
    name, limit, digest = spec
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected file: {name}")
    by_rec, gaps = defaultdict(dict), {}
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            rec, n, role = row["REC"], int(row["nClicks"]), int(row["Whale"])
            s, d = ticks(row["TsTo"]), ticks(row["Duration"])
            if rec[:6] not in BLOCK or role <= 0 or d < 0:
                continue
            if common and rec.startswith("sw103a"):
                continue
            by_rec[rec][i] = s, s + d, role
            if 4 <= n <= limit:
                gaps[i] = [ticks(row[f"ICI{k}"] or "0") for k in range(1, n)]
    cues, groups = {}, defaultdict(lambda: ([], []))
    for rec, rows in by_rec.items():
        first, last = min(rows.values())[0], max(rows.values())[0]
        for i, (s, t, a) in sorted(rows.items(), key=lambda item: (item[1][0], item[0])):
            g = gaps.get(i)
            if not g or min(g) <= 0 or abs(sum(g) - (t - s)) > 2000:
                continue
            if rec[:6] in END and t + H > (END[rec[:6]] - 30) * US:
                continue
            if first > s - 3 * US or last < t + H:
                continue
            if any(j != i and x <= t and y >= s for j, (x, y, _) in rows.items()):
                continue
            if abs(g[-2] - g[-1]) < 2000:
                continue
            recent = [r for x, _, r in rows.values() if s - 3 * US <= x < s]
            prior = tuple(min(3, sum((r == a) == own for r in recent)) for own in (True, False))
            cues[i] = Cue(rec, s, t, a, g[:-2] + sorted(g[-2:]), prior)
            groups[rec, a, len(g)][int(g[-1] < g[-2])].append(i)
    return by_rec, cues, groups


def matches(cues, groups, variant):
    edges = []
    for left, right in groups.values():
        for l, p in product(left, right):
            a, b = cues[l], cues[p]
            x, y = a.t - a.s, b.t - b.s
            if abs(a.s - b.s) > 120 * US or 4 * max(x, y) > 5 * min(x, y):
                continue
            gaps = list(zip(a.shape, b.shape))
            check = gaps if variant == "closer" else gaps[-2:]
            if any(20 * max(u, v) > 27 * min(u, v) for u, v in check):
                continue
            if variant == "max" and any(g[-1] <= max(g[:-2]) for g in (a.shape, b.shape)):
                continue
            if variant == "stronger" and any(5 * g[-1] < 6 * g[-2] for g in (a.shape, b.shape)):
                continue
            if variant == "prior" and a.prior != b.prior:
                continue
            d = fsum(abs(log(u) - log(v)) for u, v in gaps) / len(gaps)
            d += abs(a.s - b.s) / (120 * US)
            d += sum(abs(u - v) for u, v in zip(a.prior, b.prior)) / 4
            edges.append((round(d, 10), l, p))
    pairs, used, ends = [], set(), defaultdict(list)
    for _, l, p in sorted(edges):
        if l in used or p in used:
            continue
        a, b = cues[l], cues[p]
        if variant == "disjoint" and (abs(a.t - b.t) < H or
                any(abs(t - e) < H for e in ends[a.rec] for t in (a.t, b.t))):
            continue
        ends[a.rec].extend([a.t, b.t])
        used.update((l, p))
        pairs.append((l, p))
    return pairs


def marks(cue, rows, backward):
    delays = [H + 1, H + 1]  # 0 other, 1 same. Keep exact two-second entries.
    for s, _, role in rows[cue.rec].values():
        dt = cue.s - s if backward else s - cue.t
        if 0 < dt <= H:
            k = int(role == cue.role)
            delays[k] = min(delays[k], dt)
    b, a = delays
    return (int(b < a) + Fraction(int(b == a <= H), 2), min(H, b),
            int(a < b) + Fraction(int(b == a <= H), 2), min(H, a),
            int(min(a, b) > H), int(b <= H), int(a <= H))


def report(data, variant):
    rows, cues, groups = data
    pairs = matches(cues, groups, variant)
    stamp = "".join(f"{l},{p}\n" for l, p in sorted(pairs)).encode("ascii")
    print(variant, "pairs", len(pairs), "sha256", hashlib.sha256(stamp).hexdigest())
    dates = defaultdict(list)
    for pair in pairs:
        left, right = [marks(cues[i], rows, variant == "reverse") for i in pair]
        delta = [Fraction(x - y, -US if j in (1, 3) else 1)
                 for j, (x, y) in enumerate(zip(left, right))]
        dates[cues[pair[0]].rec[:6]].append(delta)
    blocks = defaultdict(list)
    for day, obs in sorted(dates.items()):
        blocks[BLOCK[day]].append(list(map(mean, zip(*obs))))
    print("blocks", len(blocks), "date counts", {d: len(v) for d, v in dates.items()})
    contrasts = [list(map(mean, zip(*items))) for items in blocks.values()]
    for j, values in enumerate(zip(*contrasts)):
        name = "Bfirst Bwait Afirst Await blank Bseen Aseen".split()[j]
        print(name, f"{float(mean(values)):+.9f}", end=" ")
        if j < 2:
            floor = sum(values) - Fraction(len(values), 10**12)
            tail = sum(sum(x * s for x, s in zip(values, signs)) >= floor
                       for signs in product([-1, 1], repeat=len(values)))
            print(f"tail={tail}/{2**len(values)}", end=" ")
            if len(values) > 1:
                loo = [(sum(values) - x) / (len(values)-1) for x in values]
                print(f"leave-one-range={float(min(loo)):+.9f},{float(max(loo)):+.9f}", end=" ")
        print()


if __name__ == "__main__":
    root = Path(sys.argv[1])
    primary = load(root, FILES[0])
    for test in ("S19A", "max", "disjoint", "stronger", "closer", "prior", "reverse"):
        report(primary, test)
    report(load(root, FILES[0], common=True), "S19A-common")
    report(load(root, FILES[1], common=True), "S01-common")
