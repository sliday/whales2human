#!/usr/bin/env python3
"""A second program for the runs, the draws and the likeness: plain loops, its own dates and its own chance numbers.
It makes the forecast days itself from the tables. The day values of depth and course come from runs.py. Run: python3 -I recount.py"""
import collections, csv, datetime, importlib.util, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
A = HERE.parent / "adeon"


def when(d):
    return datetime.datetime.strptime(d[3:11], "%Y%m%d").toordinal()


def bundles(days, gap):
    out = collections.defaultdict(list)
    for d in days:
        out[d[:3]].append(d)
    res = []
    for ds in out.values():
        ds.sort(key=when)
        now = [ds[0]]
        for d in ds[1:]:
            if when(d) - when(now[-1]) > gap:
                res.append(now)
                now = []
            now.append(d)
        res.append(now)
    return res


def drawn(days, gap, rng, draws=10_000):
    parts = [(sum(days[d][0] for d in b), sum(days[d][1] for d in b)) for b in bundles(days, gap)]
    v = []
    for _ in range(draws):
        k = rng.choices(parts, k=len(parts))
        v.append(sum(a for a, _ in k) / sum(b for _, b in k))
    v.sort()
    return len(parts), v[int(.025 * draws)], v[int(.975 * draws)]


def solve(m, r):
    m = [row[:] + [x] for row, x in zip(m, r)]
    for i in range(len(m)):
        m[i] = [x / m[i][i] for x in m[i]]
        for j in range(len(m)):
            if j != i:
                m[j] = [x - m[j][i] * y for x, y in zip(m[j], m[i])]
    return [row[-1] for row in m]


def rest(xs, y):
    b = solve([[sum(p * q for p, q in zip(u, v)) for v in xs] for u in xs], [sum(p * q for p, q in zip(u, y)) for u in xs])
    return [v - sum(c * x[i] for c, x in zip(b, xs)) for i, v in enumerate(y)]


def forecast_days(columns):
    rows = [r for n in ("season-forecasts.csv", "later-forecasts.csv") for r in csv.DictReader(open(A / n, newline=""))]
    cut = lambda v: max(-2.5, min(2.5, v))
    xs = [[cut(float(r[c])) for r in rows] for c in columns]
    near = [cut(float(r["neighbours_x"]) * float(r["axis_x"]) + float(r["neighbours_y"]) * float(r["axis_y"])) for r in rows]
    a, b = rest(xs, [cut(float(r["next"])) for r in rows]), rest(xs, near)
    by = collections.defaultdict(list)
    for r, p, q in zip(rows, a, b):
        by[r["station_day"]].append((p * q, q * q))
    return {d: (sum(p for p, _ in v) / len(v), sum(q for _, q in v) / len(v)) for d, v in by.items() if len(v) >= 5}


def likeness(days, rng, draws=4000):
    mean = sum(a for a, _ in days.values()) / sum(b for _, b in days.values())
    group = collections.defaultdict(list)
    for d in days:
        year = int(d[3:7]) + (int(d[7:9]) >= 11)
        group[d[:3], year].append(d)
    e = {}
    for ds in group.values():
        v = [days[d][0] - mean * days[d][1] for d in ds]
        e.update({d: x - sum(v) / len(v) for d, x in zip(ds, v)})
    pairs = [(a, b) for a in days for b in days if a < b and a[:3] == b[:3] and abs(when(a) - when(b)) <= 2]
    square = sum(x * x for x in e.values()) / len(e)
    value = lambda e: sum(e[a] * e[b] for a, b in pairs) / len(pairs) / square
    got, more = value(e), 0
    for _ in range(draws):
        f = {}
        for ds in group.values():
            f.update(zip(ds, rng.sample([e[d] for d in ds], len(ds))))
        more += value(f) >= got - 1e-12
    return len(pairs), got, more / draws


spec = importlib.util.spec_from_file_location("runs", HERE / "runs.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
found = {k: v[1] for k, v in R.findings().items()}
found["DAYS ALIKE forecast beside own"] = forecast_days(("own_last", "own_mean"))
found["DAYS ALIKE forecast and older"] = forecast_days(("own_last", "own_mean", "older"))
rng = random.Random(2718)
for name, days in found.items():
    n, lo, hi = drawn(days, 2, rng)
    text = f"{name:32s}{sum(a for a, _ in days.values()) / sum(b for _, b in days.values()):+.3f}  {n} runs ({lo:+.3f} to {hi:+.3f})"
    if name.startswith("DAYS"):
        text += "  likeness of {} pairs {:+.3f}, p {:.3f}".format(*likeness(days, rng))
    print(text)
