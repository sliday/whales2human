"""Independent form-first comparison with rational durations on the published CSV."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import hashlib
import sys


source = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(source).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise ValueError("Unexpected input")
rows = list(csv.DictReader(source.decode("utf-8-sig").splitlines()))
views = Counter(r["Tag"] for r in rows)
dates = defaultdict(list)
for t in sorted(views):
    dates[t[:5]].append(t)
choice = {max(tags, key=views.get) for tags in dates.values()}-{"sw133b"}
assert len(choice) == 13


def samples(panel):
    pool = []
    for r in rows:
        tag = r["Tag"]
        if tag not in choice or (panel == "single" and len(dates[tag[:5]]) > 1):
            continue
        n = int(r["nClicks"])
        file, label = r["REC"], r["guy_coda_type"]
        if not file or not label or not r["Unit"] or n not in range(3, 11):
            continue
        q = tuple(round(F(r["ICI"+str(k)])*10000000) for k in range(1, n))
        if min(q) > 0:
            pool.append(((tag, q), r["Unit"], file, (label, n), int(r["Whale"] or 0), r["Focal"]))
    counts = Counter(k[0] for k in pool)
    cells = defaultdict(lambda: defaultdict(list))
    for token, group, file, form, who, flag in pool:
        if counts[token] != 1 or not flag or who <= 0:
            continue
        focal = int(who == 1)
        if focal != F(flag) or (panel == "second" and who > 2):
            continue
        cells[token[0], group, focal, form][file].append(sum(token[1]))
    return cells


def tally(data, method, guard):
    directions = {0: defaultdict(dict), 1: defaultdict(dict)}
    for (t, u, side, form), blocks in data.items():
        center = {}
        for f, seq in blocks.items():
            a = sorted(seq)
            mid = len(a)//2
            center[f] = F(a[mid]+a[-1-mid], 2) if method == "median" else F(sum(a), len(a))
        for x, y in combinations(sorted(center), 2):
            sign = (center[x] > center[y])-(center[x] < center[y])
            directions[side][t, u, x, y][form] = sign
    out = defaultdict(lambda: defaultdict(list))
    for key, anchor in sorted(directions[1].items()):
        t, u, a, b = key
        for x in sorted(anchor):
            for y, sign in sorted(directions[0].get(key, {}).items()):
                if x == y or (guard and x[-1] == y[-1]):
                    continue
                p = F(1+sign*anchor[x], 2)
                out["cross"][key].append(p)
                inside = None
                if y in anchor:
                    inside = F(1+anchor[y]*anchor[x], 2)
                    out["matched"][key].append(p)
                    out["within"][key].append(inside)
                    out["cross-minus-within"][key].append(p-inside)
                if "--cases" in sys.argv:
                    def fmt(q):
                        if q is None:
                            return "-"
                        return int(q) if q.denominator == 1 else float(q)
                    print("case", t, a, b, x, y, fmt(p), fmt(inside))
    for label, pairs in out.items():
        dates = defaultdict(list)
        for key, sample in pairs.items():
            dates[key[0]].append(mean(sample))
        daily = list(map(mean, dates.values()))
        all_scores = [v for sample in pairs.values() for v in sample]
        print(label, len(dates), len(pairs), len(all_scores),
              *(f"{float(v):.9f}" for v in (mean(daily), mean(map(mean, pairs.values())), mean(all_scores))))


for panel in ("all", "second", "single"):
    table = samples(panel)
    for method in ("median", "mean"):
        for guard in (False, True):
            print(panel, method, int(guard))
            tally(table, method, guard)
