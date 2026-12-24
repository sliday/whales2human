"""Second count for elsewhere.py: own readers, screen and brute-force pairs. Then, after the
score: May and remote together, and their difference from 2014 to 2016.

python -I experiments/answer-or-together/elsewhere_check.py DIR      needs xlrd==2.0.2
"""
import csv, glob, itertools, os, random, sys
from collections import Counter, defaultdict

import xlrd

D = sys.argv[1]


def book(path, first_row, first_col):
    sh = xlrd.open_workbook(path).sheet_by_index(0)
    return [sorted(v for v in sh.row_values(i)[first_col:] if isinstance(v, float))
            for i in range(first_row, sh.nrows)]


def twice(a, b):
    """Same coda listed twice: shared click, or an echo at one lag. All lags tried."""
    if any(abs(x - y) <= .001 for x, y in itertools.product(a, b)):
        return True
    a, b = sorted((a, b), key=len)
    return any(sum(any(abs(z + y - x - w) <= .003 for w in b) for z in a) >= max(3, len(a) - 1)
               for x in a for y in b)


def count(codas):
    kept = []
    for c in sorted(c for c in codas if len(c) > 1):
        if not any(c[0] - k[0] <= 2 and twice(k, c) for k in kept[-40:]):
            kept.append(c)
    gaps = [abs(x[0] - y[0]) for i, x in enumerate(kept) for y in kept[i + 1:i + 40]]
    return sum(g < .15 for g in gaps), sum(.15 <= g < .5 for g in gaps)


def add(groups):
    out = defaultdict(lambda: (0, 0))
    for name, codas in groups:
        a, b = count(codas)
        out[name] = (out[name][0] + a, out[name][1] + b)
    return dict(out)


def A(units):
    n, f = map(sum, zip(*units))
    return n / f * .35 / .15


def spread(*sets, stat, k=5000):
    rng = random.Random(7)
    v = sorted(stat(*[[rng.choice(s) for _ in s] for s in sets]) for _ in range(k))
    return f"{v[int(.025 * k)]:.2f} to {v[int(.975 * k)]:.2f}"


def tags():
    rows, best = defaultdict(list), {}
    with open(D + "/S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Focal"]:
                t = [float(r["TsTo"])]
                for i in range(1, min(int(float(r["nClicks"])), 41)):
                    if float(r[f"ICI{i}"] or 0) <= 0:
                        break
                    t.append(t[-1] + float(r[f"ICI{i}"]))
                rows[r["Tag"]].append((float(r["Focal"]) == 1, t))
    # one tag per day number, which gives the 14 dates of the plan
    for t, v in sorted(rows.items()):
        n = sum(w for w, _ in v)
        if n > best.get(t[:5], (0,))[0]:
            best[t[:5]] = (n, t)
    return [(t, [c for _, c in rows[t]]) for _, t in best.values()]


skip = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
name = lambda p: os.path.basename(p)[:-4]
may = add((name(p), book(p, 1, 4)) for p in glob.glob(D + "/S04/*.xls") if name(p) not in skip)
remote = add((name(p)[:10], book(p, 0, 0)) for p in glob.glob(D + "/Remote/*.xls"))
segs = defaultdict(list)
with open(D + "/S05/Haifa_annotations.csv", encoding="utf-8-sig") as f:
    for r in list(csv.reader(f))[1:]:
        g = list(itertools.takewhile(lambda x: x and float(x) > 0, r[4:]))
        segs[r[0]].append(list(itertools.accumulate([float(r[3])] + [float(x) for x in g])))
birth, old = add(segs.items()), add(tags())
for label, u in (("2014-2016", old), ("May 2018", may), ("remote", remote), ("birth", birth)):
    n, f = map(sum, zip(*u.values()))
    print(f"{label}: {len(u)} groups, near {n}, far {f}, ratio {A(u.values()):.2f} "
          f"({spread(list(u.values()), stat=A)})")
both, o = list(may.values()) + list(remote.values()), list(old.values())
print(f"after the score, May and remote together: {A(both):.2f} ({spread(both, stat=A)})")
print(f"after the score, 2014-2016 over May and remote: {A(o) / A(both):.2f} "
      f"({spread(o, both, stat=lambda a, b: A(a) / A(b))})")
print(f"after the score, 2014-2016 over birth: {A(o) / A(birth.values()):.2f} "
      f"({spread(o, list(birth.values()), stat=lambda a, b: A(a) / A(b))})")
rest = [v for k, v in old.items() if k != "sw061b"]
print(f"after the score, 2014-2016 without 2 March 2015: {A(rest):.2f} ({spread(rest, stat=A)})")
