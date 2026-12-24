"""Second program for rare-types: standard library only, no shared code, brute force, gaps compared as whole 0.01 ms.

  python -I rare_types_check.py pacific_coda_data.csv

Stops unless the table is S02 version 2. Prints its checksum, then for each rare type the best parent and click with the number of
codas matched, for missed and added clicks, and the most rare rows that wrong counts in 5% of all codas could be.
"""
import collections
import csv
import hashlib
import io
import sys

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"  # pacific_coda_data.csv, S02 version 2

data = open(sys.argv[1], "rb").read()
digest = hashlib.sha256(data).hexdigest()
if digest != SHA:
    sys.exit(f"not pacific_coda_data.csv version 2: SHA-256 {digest}, expected {SHA}")
print("SHA-256 verified:", digest)

codas, every = collections.defaultdict(list), 0
for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")):
    every += 1
    n = int(r["nclicks"])
    if 3 <= n <= 10:
        times = [0]
        for i in range(1, n):
            times.append(times[-1] + round(float(r[f"ICI{i}"]) * 100000))
        label = r["coda_type"]
        whole = all(b > a for a, b in zip(times, times[1:]))
        codas[n].append((label if whole and label.startswith(str(n)) else "", (r["date"], r["grpvar"]), times, whole))

size = {n: collections.Counter(c[0] for c in v if c[0]) for n, v in codas.items()}
common = {t for n in size for t, k in size[n].items() if k >= .05 * len(codas[n])}


def gaps(times):
    return [b - a for a, b in zip(times, times[1:])]


def without(times, i):
    return gaps(times[:i] + times[i + 1:])


def equal(marked, full):
    return all(9 * m <= 10 * f <= 11 * m for m, f in zip(marked, full))


total = collections.Counter()
for n in range(4, 10):
    for t in sorted(t for t in size[n] if t not in common):
        mine = [c for c in codas[n] if c[0] == t]
        line = f"{t:>4s} {len(mine):4d}"
        for kind, m in (("missed", n + 1), ("added", n - 1)):
            days = collections.defaultdict(list)
            for c in codas[m]:
                if c[0] in common:
                    for i in range(m if kind == "missed" else 1):
                        days[c[1]].append((c[0], i, without(c[2], i) if kind == "missed" else gaps(c[2])))
            hit, any_ = collections.Counter(), 0
            for c in mine:
                found = set()
                for p, i, g in days[c[1]]:
                    if kind == "missed":
                        if (p, i) not in found and equal(gaps(c[2]), g):
                            found.add((p, i))
                    else:
                        for j in range(n):
                            if (p, j) not in found and equal(g, without(c[2], j)):
                                found.add((p, j))
                hit.update(found)
                any_ += bool(found)
            (p, i), k = max(hit.items(), key=lambda x: x[1]) if hit else (("none", 0), 0)
            total[kind] += any_
            line += f" | {kind} {p:>4s} click {i + 1} {k:4d}, any {any_:4d}"
        print(line, flush=True)
print("matched by any:", dict(total))
rare = sum(k for n in range(4, 10) for t, k in size[n].items() if t not in common)
print(f"wrong counts in 5% of all {every} codas: at most {every // 20} of {rare} rare rows ({every // 20 / rare:.1%})")
