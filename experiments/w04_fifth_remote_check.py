"""Separate recount of w04_fifth_remote.py, sharing no code with it. Needs xlrd.
  python -I experiments/w04_fifth_remote_check.py REMOTE_DIR
Part 1 repeats the planned counts and odds ratio in whole milliseconds. Part 2 was
written after the score and says what carries it."""
import collections, hashlib, itertools, math, pathlib, random, sys
from fractions import Fraction
import xlrd

here, folder = pathlib.Path(__file__).resolve().parent, pathlib.Path(sys.argv[1])
seen, calls, spans = [], [], collections.defaultdict(list)
for line in sorted((here / "paired-opening.sha256").read_text().split("\n"), key=lambda s: s[66:]):
    if not line.strip().endswith(".xls"):
        continue
    digest, name = line.split()
    path = folder / pathlib.PurePosixPath(name).name
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        sys.exit(f"{path.name} is not the listed file")
    sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
    for i in range(sheet.nrows):
        t = [round(1000 * c) for c in sheet.row_values(i) if c != ""]
        g = tuple(b - a for a, b in zip(t, t[1:]))
        if any(len(h) == len(g) and all(abs(a - b) < 2 for a, b in zip(g, h)) for h in seen):
            continue
        seen.append(g)
        spans[path.stem].append((t[0], t[-1], i))
        if len(g) > 3 and min(g[:2]) >= 220 and 15 <= g[2] < 160:
            calls.append((path.stem, i, g))


def key(c):
    return c[0].rstrip("abc")


def sharp(c):
    return Fraction(c[2][2] * 2, c[2][0] + c[2][1]) < Fraction(1, 3)


def quick(c):
    return c[2][3] < 130


def long(c):
    return len(c[2]) > 5


def alone(c):
    a, b = next((s, e) for s, e, i in spans[c[0]] if i == c[1])
    return not any(i != c[1] and s < b and a < e for s, e, i in spans[c[0]])


def odds(cs):
    up = down = Fraction(0)
    for _, v in itertools.groupby(sorted(cs, key=lambda c: (sharp(c), c[2][2] // 20)), lambda c: (sharp(c), c[2][2] // 20)):
        v = list(v)
        n = collections.Counter((quick(c), long(c)) for c in v)
        up += Fraction(n[True, True] * n[False, False], len(v))
        down += Fraction(n[True, False] * n[False, True], len(v))
    return float(up / down) if down else math.inf


def table(cs):
    return "  ".join(f"{a}/{b} {sum(long(c) for c in v)}/{len(v)}" for a, x in (("sharp", 1), ("mild", 0))
                     for b, y in (("quick", 1), ("slow", 0)) for v in [[c for c in cs if sharp(c) == x and quick(c) == y]])


def interval(cs, seed=5):
    d = collections.defaultdict(list)
    for c in cs:
        d[key(c)].append(c)
    d, r = list(d.values()), random.Random(seed)
    v = sorted(odds([c for k in r.choices(d, k=len(d)) for c in k]) for _ in range(2000))
    return f"[{v[50]:.1f}, {v[1949]:.1f}]"


print(len(seen), "kept rows;", len(calls), "calls with a fifth click;", table(calls))
print(f"odds ratio {odds(calls):.1f} {interval(calls)}; without one recording at least",
      "%.1f" % min(odds([c for c in calls if key(c) != k]) for k in {key(c) for c in calls}))
print("\nAfter the score")
for name, cs in (("sharp only", [c for c in calls if sharp(c)]), ("mild only", [c for c in calls if not sharp(c)]),
                 ("no gap under 15 ms", [c for c in calls if min(c[2]) >= 15]),
                 ("no overlap", [c for c in calls if alone(c)])):
    print(f"{name}: {len(cs)} calls, {len({key(c) for c in cs})} recordings; odds ratio {odds(cs):.1f} {interval(cs)}; {table(cs)}")
low = [float(interval(calls, k)[1:].split(",")[0]) for k in range(1, 21)]
print("lower end of the interval above 1 with", sum(x > 1 for x in low), "of 20 starts")
print("gap 4 under 15 ms:", [f"{c[0]}:{c[1]}" for c in calls if c[2][3] < 15])
v = [c for c in calls if min(c[2]) >= 15]
print("no gap under 15 ms, without one recording at least",
      "%.1f" % min(odds([c for c in v if key(c) != k]) for k in {key(c) for c in v}))
for c in calls:
    if sharp(c) or long(c):
        print(" ", "sharp" if sharp(c) else "mild ", f"{c[0]}:{c[1]}", *c[2], "" if alone(c) else "(overlaps)")
p = sum(math.comb(20, a) * math.comb(9, 9 - a) / math.comb(29, 9) for a in range(3))
print(f"slow fifth after a sharp opening: 7/9 here, 2/20 in #1342, exact two-sample p, one-sided {p:.5f}")
for cut in (110, 120, 130, 140, 150):
    s = [c for c in calls if sharp(c)]
    print(cut, "ms: sharp quick", sum(long(c) for c in s if c[2][3] < cut), "/", sum(c[2][3] < cut for c in s))

if len(sys.argv) > 2:
    # The same team's May 2018 sheets (S04): those behind W04's launch row, without sw143a_Coda_8.
    pins = {pathlib.PurePosixPath(n).name: d for d, n in
            (x.split() for x in (here / "inputs.sha256").read_text().splitlines() if x.strip())}
    may, rest = [], []
    for path in sorted(pathlib.Path(sys.argv[2]).glob("sw14*.xls")):
        if path.stem == "sw143a_Coda_8" or path.name not in pins:
            continue
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != pins[path.name]:
            sys.exit(f"{path.name} is not the listed file")
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
        roles = any(sheet.cell_value(i, 1) != "" for i in range(1, sheet.nrows))  # sheets without were left out at launch
        for i in range(1, sheet.nrows):
            t = [c for c in sheet.row_values(i)[4:] if isinstance(c, float)]
            g = tuple(Fraction(round(100000 * (b - a)), 100) for a, b in zip(t, t[1:]))  # 159.68 ms is below 160
            if len(g) > 3 and min(g[:2]) >= 220 and 15 <= g[2] < 160 and min(g) > 0:
                (may if roles else rest).append((path.stem, i, g))
    print("\nMay 2018, same team:", len(may), "calls on", len({c[0][:5] for c in may}), "dates;", table(may))
    print("with the sheets without caller roles:", len(may + rest), "calls;", table(may + rest))
