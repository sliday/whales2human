"""Second program for the Pacific result: standard library only, its own reading, cells and shuffle.
Usage: python3 -I check.py S02.csv
"""
import csv, datetime, random, re, sys
from collections import defaultdict

calls = defaultdict(list)
for line, r in enumerate(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline=""))):
    if len(r["date"]) != 10 or r["clan_name"] in ("", "NA", "#N/A"): continue
    m = re.fullmatch(r"(.*?)(\d+)", r["coda_number"])
    calls[r["clan_name"], r["date"], r["grpvar"], m[1] if m else r["coda_number"]].append((int(m[2]) if m else 10**9, line, r["coda_type"], int(r["nclicks"])))


def runs(gap):
    out = []
    for (clan, date, *_), v in calls.items():
        day, seq = datetime.date.fromisoformat(date).toordinal(), []
        for i, (_, _, k, n) in enumerate(sorted(v)):
            if k in ("", "NA", "#N/A"): seq.append(None); continue
            if not seq or seq[-1] is None or seq[-1][0] != k: seq.append((k, n, i))
        for x, y, z in zip(seq, seq[1:], seq[2:]):
            if x and y and z and x[0] != z[0] and min(abs(x[1] - y[1]), abs(y[1] - z[1]), abs(x[1] - z[1])) >= gap: out.append((clan, day, x[0], y[0], z[0], y[2] // 20))
    return out


def score(R, last):
    seen = defaultdict(lambda: defaultdict(int)); n = 0
    for (clan, day, a, b, _, _), c in zip(R, last): seen[clan, a, b, c][day] += 1
    for v in seen.values():
        k = list(v)
        n += sum(v[p] * v[q] for p in k for q in k if q - p > 30)
    return n


def shuffled(R, rng):
    """Deal the last codas of a cell again, then trade away every A B A that made."""
    cell = defaultdict(list); last = [r[4] for r in R]
    for i, r in enumerate(R): cell[r[0], r[1], r[3], r[5]].append(i)
    for v in cell.values():
        if len(v) < 2: continue
        for _ in range(200):
            w = [last[i] for i in v]; rng.shuffle(w)
            for i, (at, c) in enumerate(zip(v, w)):
                if c == R[at][2]:
                    for j in rng.sample(range(len(v)), len(v)):
                        if w[j] != R[at][2] and c != R[v[j]][2]: w[i], w[j] = w[j], c; break
            if all(c != R[at][2] for at, c in zip(v, w)):
                for at, c in zip(v, w): last[at] = c
                break
    return last


for gap in (0, 2):
    R, rng = runs(gap), random.Random(7); real = score(R, [r[4] for r in R]); null = sorted(score(R, shuffled(R, rng)) for _ in range(300))
    print(f"types at least {gap} clicks apart: {len(R)} runs, returns {real}, shuffled {sum(null) / 300:.1f} ({null[7]} to {null[292]}), p {(1 + sum(x >= real for x in null)) / 301:.4f}")
