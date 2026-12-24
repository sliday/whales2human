"""T-1107, panel of even dates: how likely is each of the 63 draws to look flat in 999 samples? Exact counts, no random draws.

python3 -IB experiments/random-start/t1107.py DominicaCodas.csv
A table of three units is fixed by its row sums and by which unit each type of degree two leaves out, so all tables are counted.
"""
import contextlib
import importlib.util
import io
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

spec = importlib.util.spec_from_file_location("coda_1107", Path(__file__).resolve().parents[1] / "coda_1107.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def law(rows, cols):
    """Number of tables by the number of nested pairs."""
    t, q = cols.count(3), cols.count(2)
    out = Counter()
    for i in range(q + 1):
        for j in range(q - i + 1):
            x = i, j, q - i - j
            y = tuple(v - t - q + n for v, n in zip(rows, x))
            if min(y) >= 0:
                hits = sum(rows[a] > rows[b] == t + x[3 - a - b] for a, b in combinations(range(3), 2))
                out[hits] += comb(q, i) * comb(q - i, j) * comb(sum(y), y[0]) * comb(y[1] + y[2], y[1])
    return out


chance, same = {}, {}
with contextlib.redirect_stdout(io.StringIO()):
    records = list(m.read(Path(sys.argv[1])))
for variant, year, panel, units in ((v, y, p, u) for v in ("screen",) for _, y, p, u in m.seasons(records, v)):
    if str(year) != "2010" or "even" not in str(panel):
        continue
    for draw in range(1, 64):
        picked = m.select(panel, units, draw)[1]
        rows = tuple(sorted(map(len, picked), reverse=True))
        cols = tuple(sorted(Counter(s for g in picked for s in g).values(), reverse=True))
        if len(rows) != 3 or not any(a != b for a, b in combinations(rows, 2)):
            continue
        tables = law(rows, cols)
        total = sum(tables.values())
        if len(tables) > 1:
            flat = 0.0 if total <= 2000 else float(sum(Fraction(n, total) ** 999 for n in tables.values()))
            chance[draw] = flat
            same.setdefault((rows, cols), []).append(draw)      # equal margins reuse one null sample
            if flat > 1e-4:
                print(f"draw {draw}: {total} tables, by nested pairs {dict(sorted(tables.items()))}, flat in {flat:.3f} of starts")
print(len(chance), "draws can vary")
p = [1.0]
for draws in same.values():
    n, f = len(draws), chance[draws[0]]
    p = [(p[k] * f if k < len(p) else 0) + (p[k - n] * (1 - f) if k >= n else 0) for k in range(len(p) + n)]
print(f"expected varying {sum(1 - f for f in chance.values()):.1f}; 32 or more in {sum(p[32:]):.3f} of starts; draws with equal margins move together, the others apart")
