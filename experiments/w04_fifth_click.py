"""W04 one click later. After W04's opening, does a quick fifth click tell which
calls will reach seven?

Rule, set on Dominica 2014-2015 (S01): gap 4 below CUT ms. Forecasts are issued at
click five, so only calls that have a fifth click count. Two logistic forecasts
trained on S01 are compared as well: gaps 1-3 only, and gaps 1-4.

--calibrate reads S01 dialogues only. Run with python3 -I. Standard library only.
"""
import argparse
import csv
import hashlib
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w04_transfer import xlsx_rows  # workbook reader already in the repository

CUT = 130
HASH = {"dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "vachon": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
        "older": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
TAGS = ("sw106", "sw114", "sw119", "sw061", "sw078", "sw085", "sw090")


def gated(g):
    return len(g) >= 3 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160


def sharp(g):
    return 6 * g[2] < g[0] + g[1]


def pinned(name, path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH[name]:
        raise SystemExit(f"{path.name} is not the pinned file")
    return data


def table(name, path):
    return csv.DictReader(pinned(name, path).decode("utf-8-sig").splitlines())


def gaps(r, n):
    g = [round(float(r.get(f"ICI{i}") or 0) * 1000, 6) for i in range(1, n + 1)]
    while g and g[-1] == 0:
        g.pop()
    return g


def views(rows):
    """Drop a later equal call from another recorder on the same date."""
    seen, out = defaultdict(list), []
    for date, rec, g in rows:
        same = seen[date, len(g)]
        if any(k != rec and all(abs(a - b) < 2 for a, b in zip(h, g)) for k, h in same):
            continue
        same.append((rec, g))
        out.append((date, g))
    return out


def dialogues(path):
    return views([(r["REC"][:5], r["REC"][:6], g) for r in table("dialogues", path)
                  if r["REC"][:5] in TAGS and gated(g := gaps(r, 28)[:int(r["nClicks"]) - 1]) and min(g) > 0])


def vachon(path):
    pinned("vachon", path)
    rows = []
    for r in xlsx_rows(path, "FULL"):
        y, m, d = (int(float(r[k])) for k in ("Year", "Month", "Day"))
        if 2005 <= y <= 2016 or y == 2023 or (y, m, d) in ((2018, 5, 20), (2018, 5, 23)):
            continue
        g, n = gaps(r, 40), int(float(r["NumClicks"]))
        if len(g) == n - 1 and gated(g) and min(g) > 0:
            rows.append(((f"{y}-{m:02}-{d:02}", (r.get("LocName") or "").strip()), r["REC"], g))
    return [(k[0], g) for k, g in views(rows)]


def older(path):
    out = []
    for r in table("older", path):
        d, m, y = map(int, re.split("[/-]", r["Date"]))
        g = gaps(r, int(r["nClicks"]) - 1)
        if 2005 <= y <= 2012 and gated(g):
            out.append((f"{y}-{m:02}-{d:02}", g))
    return out


def fit(x, y, ridge=1.0):
    """Logistic regression on standardised logs, Newton steps, small ridge."""
    k = len(x[0])
    mean = [sum(v[i] for v in x) / len(x) for i in range(k)]
    sd = [math.sqrt(sum((v[i] - mean[i]) ** 2 for v in x) / len(x)) for i in range(k)]
    z = [[1] + [(v[i] - mean[i]) / sd[i] for i in range(k)] for v in x]
    w = [0.0] * (k + 1)
    for _ in range(30):
        p = [1 / (1 + math.exp(-sum(a * b for a, b in zip(w, v)))) for v in z]
        grad = [sum((yy - q) * v[i] for v, q, yy in zip(z, p, y)) - (ridge * w[i] if i else 0) for i in range(k + 1)]
        a = [[sum(q * (1 - q) * v[i] * v[j] for v, q in zip(z, p)) + (ridge if i == j and i else 0)
              for j in range(k + 1)] + [grad[i]] for i in range(k + 1)]
        for i in range(k + 1):
            for j in range(k + 1):
                if i != j:
                    f = a[j][i] / a[i][i]
                    a[j] = [u - f * t for u, t in zip(a[j], a[i])]
        w = [w[i] + a[i][-1] / a[i][i] for i in range(k + 1)]
    return lambda v: 1 / (1 + math.exp(-(w[0] + sum(c * (t - m) / s for c, t, m, s in zip(w[1:], v, mean, sd)))))


def model(rows, k):
    return fit([[math.log(t) for t in g[:k]] for _, g in rows], [len(g) >= 6 for _, g in rows])


def loss(f, k, g):
    p = f([math.log(t) for t in g[:k]])
    return -math.log(p if len(g) >= 6 else 1 - p)


def adjusted(rows):
    """Mantel-Haenszel odds ratio of a quick fifth click for reaching seven, within
    strata of sharp or mild opening and third gap in 20 ms bins. No correction added."""
    s = defaultdict(lambda: [0, 0, 0, 0])
    for _, g in rows:
        s[sharp(g), int(g[2] // 20)][2 * (g[3] >= CUT) + (len(g) < 6)] += 1
    top = sum(a * d / (a + b + c + d) for a, b, c, d in s.values())
    low = sum(b * c / (a + b + c + d) for a, b, c, d in s.values())
    return top / low if low else math.inf


def interval(rows, f, rng, reps):
    by = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    by = list(by.values())
    v = sorted(f([r for d in rng.choices(by, k=len(by)) for r in d]) for _ in range(reps))
    return v[int(.025 * reps)], v[int(.975 * reps)]


def show(name, rows, f3=None, f4=None, rng=None, reps=2000):
    """Counts, adjusted odds ratio and log-loss gain. Returns the planned verdict."""
    rows = [r for r in rows if len(r[1]) >= 4]
    dates = sorted({d for d, _ in rows})
    print(f"\n{name}: {len(rows)} calls with a fifth click, {sum(len(g) >= 6 for _, g in rows)} reach seven, {len(dates)} dates")
    for label, keep in (("sharp", True), ("mild", False)):
        for speed, quick in (("quick", True), ("slow", False)):
            v = [g for _, g in rows if sharp(g) == keep and (g[3] < CUT) == quick]
            print(f"  {label} then {speed} fifth: {sum(len(g) >= 6 for g in v)}/{len(v)} reach seven,"
                  f" {sum(len(g) >= 5 for g in v)} go on at all")
    ratio = adjusted(rows)
    if f3 is None:
        print(f"  adjusted odds ratio {ratio:.1f}")
        return
    lo, hi = interval(rows, adjusted, rng, reps) if len(dates) > 1 else (math.nan, math.nan)
    gain = lambda v: sum(loss(f3, 3, g) - loss(f4, 4, g) for _, g in v) / len(v)
    glo, ghi = interval(rows, gain, rng, reps) if len(dates) > 1 else (math.nan, math.nan)
    drop = min((gain([r for r in rows if r[0] != d]), d) for d in dates) if len(dates) > 1 else (math.nan, "")
    print(f"  adjusted odds ratio {ratio:.1f} [{lo:.1f}, {hi:.1f}]")
    print(f"  log loss with gaps 1-3 {sum(loss(f3, 3, g) for _, g in rows) / len(rows):.4f}, gain from gap 4"
          f" {gain(rows):+.4f} [{glo:+.4f}, {ghi:+.4f}], without {drop[1]} {drop[0]:+.4f}")
    worst = min((adjusted([r for r in rows if r[0] != d]), d) for d in dates) if len(dates) > 1 else (math.nan, "")
    print(f"  adjusted odds ratio without {worst[1] or 'any date'} {worst[0]:.1f}")
    # The model gain is reported only: development showed that it follows each date's share of long calls.
    good = lo > 1 and worst[0] >= 2
    bad = ratio < 1.5
    print("  verdict:", "single date, descriptive" if len(dates) == 1 else "HOLDS" if good else "FAILS" if bad else "UNRESOLVED")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dialogues", type=Path, required=True)
    for name in ("vachon", "older", "birth", "pacific"):
        p.add_argument("--" + name, type=Path)
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--starts", type=int, help="post hoc: intervals with random starts 1 to N and the shortest fourth gaps, instead of the score")
    a = p.parse_args()
    rng = random.Random(20261222)
    dev = dialogues(a.dialogues)

    def counts(rows):
        s = [g for _, g in rows if sharp(g)]
        m = [g for _, g in rows if not sharp(g)]
        return sum(len(g) >= 6 for g in s), len(s), sum(len(g) >= 6 for g in m), len(m)

    if counts(dev) != (30, 63, 18, 368):
        raise SystemExit("Development counts differ from W04")
    five = [r for r in dev if len(r[1]) >= 4]
    if a.calibrate:
        global CUT
        for CUT in (110, 120, 130, 140):
            print(CUT, "ms: adjusted odds ratio", round(adjusted(five), 1),
                  "sensitivity", round(sum(g[3] < CUT for _, g in five if len(g) >= 6) / 48, 2),
                  "quick among calls that stop at five or six",
                  round(sum(g[3] < CUT for _, g in five if len(g) < 6) / (len(five) - 48), 2))
        CUT = 130
        show("Development", dev)
        # each date scored by models trained on the others
        out = []
        for d in sorted({d for d, _ in five}):
            train = [r for r in five if r[0] != d]
            f3, f4 = model(train, 3), model(train, 4)
            v = [loss(f3, 3, g) - loss(f4, 4, g) for e, g in five if e == d]
            out += v
            print(f"  {d} left out: gain {sum(v) / len(v):+.4f} on {len(v)}")
        print(f"  all dates {sum(out) / len(out):+.4f}")
        return
    f3, f4 = model(five, 3), model(five, 4)
    birth = [("2023-07-08", g) for r in table("birth", a.birth) if gated(g := gaps(r, 39))]
    pac = [(r["date"], g) for r in table("pacific", a.pacific) if gated(g := gaps(r, 30)) and min(g) > 0]
    data = (("PRIMARY other Caribbean dates", vachon(a.vachon) + older(a.older), (12, 35, 17, 983)),
            ("Birth, one encounter", birth, (10, 22, 7, 607)), ("Pacific", pac, (9, 24, 9, 87)))
    for name, rows, want in data:
        if counts(rows) != want:
            raise SystemExit(f"{name}: counts {counts(rows)} differ from the published {want}. Stop.")
    if a.starts:
        primary = [r for r in data[0][1] if len(r[1]) >= 4]
        for name, rows in ("primary", primary), ("dates from 2005 on", [r for r in primary if r[0] >= "2005"]):
            ends = [interval(rows, adjusted, random.Random(k), 2000) for k in range(1, a.starts + 1)]
            low, high = sorted(lo for lo, _ in ends), sorted(hi for _, hi in ends if hi < math.inf)
            print(f"{name}, odds ratio {adjusted(rows):.1f}, {a.starts} random starts: lower end {low[0]:.1f} to {low[-1]:.1f},"
                  f" upper end infinite in {a.starts - len(high)}" + (f", otherwise {high[0]:.0f} to {high[-1]:.0f}" if high else ""))
        for name, rows in ("Development", dev), *((n, r) for n, r, _ in data):
            print(f"{name}: shortest fourth gap", " ".join(f"{t:.2f}" for t in sorted(g[3] for _, g in rows if len(g) >= 4)[:3]), "ms")
        return
    for name, rows, _ in data:
        show(name, rows, f3, f4, rng)


if __name__ == "__main__":
    main()
