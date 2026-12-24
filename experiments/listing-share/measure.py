"""What share of the codas on a second tag does a tag's own table list, by the depth of its wearer?

measure.py S06 retag.csv     prints counts and rates only, writes shares.csv beside this file

Clock of two tags: codas with equal click counts and intervals within 2 ms; at least four must agree within 0.5 s.
A coda of tag B, moved to the clock of tag A, is "listed" if A has a coda with as many clicks within 1 s.
A coda that two other tags list counts once for A. Band: shallowest depth of A during the coda.
Only time from the first to the last dive of A, see worn() in listing.py. Exchange: codas less than 120 s apart, cut at band edges.
Encounter: dates up to 3 days apart. Limits of the mean share per exchange come from every way to draw the encounters again.
Inputs are checked against inputs.sha256 first.
"""
import csv
import datetime
import re
import sys
from collections import defaultdict
from itertools import permutations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

from listing import manifest, verified, worn

HERE = Path(__file__).resolve().parent
EDGES = (2, 200, 400)
NAMES = ("0-2", "2-200", "200-400", ">400")
FINE = (.5, 1, 2, 5, 50, 200, 400)
FINE_NAMES = ("0-0.5", "0.5-1", "1-2", "2-5", "5-50", "50-200", "200-400", ">400")


def load(folder, table):
    files = verified(folder, table)
    codas, depth = defaultdict(list), {}
    with open(table, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Tag"]:
                gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, 41)]
                codas[r["Tag"][2:]].append((float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"])), gaps))
    for f in files:
        m = loadmat(f, variable_names=["p", "fs"])
        depth[re.match(r"sw\d\d_(\d+[a-z])prh", f.name)[1]] = np.nan_to_num(m["p"].ravel().astype(float)), float(m["fs"].squeeze())
    codas = {t: sorted(v) for t, v in codas.items()}
    return {t: tuple(np.array([c[k] for c in v]) for k in range(4)) for t, v in codas.items()}, depth


def clocks(codas, least):
    """Seconds to add to a time on B to get the time on A."""
    out = {}
    for a, b in permutations(sorted(codas), 2):
        if a[:-1] != b[:-1]:
            continue
        A, B = codas[a], codas[b]
        same = (A[2][:, None] == B[2]) & (np.abs(A[3][:, None] - B[3]).max(2) < .002)
        lag = (A[0][:, None] - B[0])[same]
        agree = np.array([(np.abs(lag - v) < .5).sum() for v in lag])
        if len(lag) and agree.max() >= least:
            out[a, b] = float(np.median(lag[np.abs(lag - lag[agree.argmax()]) < .5]))
    for (a, c), (d, b) in permutations(list(out), 2):
        if c == d and a != b and (a, b) not in out:
            out[a, b] = out[a, c] + out[c, b]
    return out


def rows(codas, depth, clock, slip=0.0, count=True, start=False, least=1.0):
    """One row per coda and ordered pair: A, B, time on A, listed on A, depth of A, depth of B."""
    out = []
    for (a, b), off in sorted(clock.items()):
        if a not in depth:
            continue
        p, fs = depth[a]
        first, last = worn(p, fs, least)
        for s, d, n in zip(codas[b][0] + off, codas[b][1], codas[b][2]):
            if not first <= s <= last or (s + d) * fs >= len(p) - 1:
                continue
            z = p[int(s * fs)] if start else p[int(s * fs):int(np.ceil((s + d) * fs)) + 1].min()
            near = np.abs(codas[a][0] - s - slip) <= 1
            q, gs = depth.get(b, (None, 0))
            zb = q[min(int((s - off) * gs), len(q) - 1)] if q is not None else np.nan
            out.append((a, b, s, bool((near & ((codas[a][2] == n) | (not count))).any()), z, zb))
    return out


def once(rs):
    """A coda that two other tags list counts once for the listening tag."""
    out = []
    for r in sorted(rs, key=lambda r: (r[0], r[2])):
        if not (out and out[-1][0] == r[0] and out[-1][1] != r[1] and r[2] - out[-1][2] < .5):
            out.append(r)
    return out


def exchanges(rs, edges=EDGES):
    """{(tag, band): [share listed in each exchange]}"""
    group, n, last = defaultdict(list), 0, None
    for r in sorted(rs, key=lambda r: (r[0], r[2])):
        n += last is None or last[0] != r[0] or r[2] - last[2] > 120
        last = r
        group[r[0], int(np.searchsorted(edges, r[4], "right")), n].append(r[3])
    out = defaultdict(list)
    for (a, k, _), v in group.items():
        out[a, k].append(np.mean(v))
    return out


def encounters():
    """{tag: number of its encounter}, from the year and day in the file names. Dates up to 3 days apart are one encounter."""
    names = [re.match(r"sw(\d\d)_(\d+)([a-z])prh", name) for _, name in manifest() if name.endswith(".mat")]
    day = {m[2] + m[3]: datetime.date(2000 + int(m[1]), 1, 1) + datetime.timedelta(int(m[2]) - 1) for m in names}
    out, n, last = {}, 0, None
    for tag in sorted(day, key=day.get):
        n += last is None or (day[tag] - last).days > 3
        out[tag], last = n, day[tag]
    return out


def limits(groups):
    """Middle 95% of the mean over exchanges when whole encounters are drawn again: all n**n draws of n encounters.
    If no exchange of any encounter is listed, all draws give 0. The upper limit is then 1 - .025 ** (1 / n), n encounters all empty."""
    n = len(groups)
    if not any(map(sum, groups)):
        return 0.0, 1 - .025 ** (1 / n)
    draws = [np.mean(np.concatenate([groups[i] for i in d])) for d in product(range(n), repeat=n)]
    return tuple(np.quantile(draws, (.025, .975), method="inverted_cdf"))


def summary(rs, edges=EDGES):
    band = np.searchsorted(edges, [r[4] for r in rs], "right")
    hit = np.array([r[3] for r in rs])
    return [(int(hit[band == k].sum()), int((band == k).sum())) for k in range(len(edges) + 1)]


def line(rs, edges=EDGES, names=NAMES):
    return "  ".join(f"{n} m {h}/{m}" for n, (h, m) in zip(names, summary(rs, edges)))


if __name__ == "__main__":
    codas, depth = load(*sys.argv[1:3])
    five, four = clocks(codas, 5), clocks(codas, 4)
    print("ordered pairs with a clock:", ", ".join(f"{a}<{b}" for a, b in sorted(four)))
    pairs = rows(codas, depth, four)
    main = once(pairs)
    cells = exchanges(main)

    print("\nTHE TABLE: each coda once per listening tag")
    spread = []
    out, dates, met = [], sorted({r[0][:-1] for r in main}), encounters()
    for k, (h, n) in enumerate(summary(main)):
        ex = [s for (a, b), v in cells.items() if b == k for s in v]
        most = sum(s >= .5 for s in ex)
        groups = defaultdict(list)
        for (a, b), v in cells.items():
            if b == k:
                groups[met[a]] += v
        lo, hi = limits(list(groups.values()))
        spread.append("  ".join(f"{np.mean(v):.2f} of {len(v)}" for _, v in sorted(groups.items())))
        tags = {a for a, b in cells if b == k}
        date = [(x, y) for x, y in (summary([r for r in main if r[0][:-1] == d])[k] for d in dates) if y >= 10]
        out.append((NAMES[k], h, n, round(h / n, 2), *(round(f(x / y for x, y in date), 2) for f in (min, max)), len(ex), most, sum(0 < s < 1 for s in ex), round(np.mean(ex), 2), round(lo, 2), round(hi, 2), len(tags), len({a[:-1] for a in tags}), len(groups)))
        print("  {:8} m  listed {:4} of {:4} = {:.2f}, by date {:.2f} to {:.2f}  exchanges {:2}, at least half listed {:2}, listed in part {:2}, mean share {:.2f}, limits {:.2f} to {:.2f}  tags {:2}  dates {}  encounters {}".format(*out[-1]))
    with open(HERE / "shares.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("depth_m listed codas share date_low date_high exchanges exchanges_listed exchanges_in_part mean_exchange_share low high tags dates encounters".split())
        w.writerows(out)
    print("  mean share per exchange in each encounter, by date:")
    for name, text in zip(NAMES, spread):
        print(f"    {name:8} m  {text}")
    print("  fine bands:", line(main, FINE, FINE_NAMES))

    print("\nBY LISTENING TAG: codas listed/all (exchanges at least half listed/all)")
    for a in sorted({r[0] for r in main}):
        s = summary([r for r in main if r[0] == a])
        print(f"  {a}  " + "  ".join(f"{NAMES[k]} m {h}/{n} ({sum(x >= .5 for x in cells[a, k])}/{len(cells[a, k])})" for k, (h, n) in enumerate(s)))

    print("\nHELD-OUT DATES: codas listed, forecast from the other dates against seen")
    for d in dates:
        rest, here = summary([r for r in main if r[0][:-1] != d]), summary([r for r in main if r[0][:-1] == d])
        print(f"  {d}  " + "  ".join(f"{NAMES[k]} m {n * rest[k][0] / rest[k][1] if rest[k][1] else float('nan'):.0f} against {h} of {n}" for k, (h, n) in enumerate(here) if n))

    print("\nCHECKS")
    print("  every ordered pair counted:        ", line(pairs))
    print("  as in #1487 (5 shared, no 133b):   ", line([r for r in rows(codas, depth, five) if r[0] != "133b" and "133b" != r[1]]))
    print("  the same with 133b:                ", line(rows(codas, depth, five)))
    print("  and any count, depth at first click:", line(rows(codas, depth, five, count=False, start=True)))
    print("  without 078b as listening tag:     ", line([r for r in main if r[0] != "078b"]))
    print("  any coda within 1 s, any count:    ", line(once(rows(codas, depth, four, count=False))))
    print("  any count, depth at the first click:", line(once(rows(codas, depth, four, count=False, start=True))))
    near = np.array([abs(r[4] - r[5]) < 200 for r in main])
    print("  second wearer within 200 m of depth:", line([r for r, y in zip(main, near) if y]))
    print("  second wearer farther in depth:     ", line([r for r, y in zip(main, near) if not y]))
    for slip in (-60, -20, 20, 60):
        print(f"  luck, tables slipped by {slip:4d} s:     ", line(once(rows(codas, depth, four, slip=slip))))

    print("\nRECORD: first and last second of the dives. Listed are tags where any sample below 20 m would move one of them by a second or more")
    for a, (p, f) in sorted(depth.items()):
        (u, v), (x, y) = worn(p, f, 0), worn(p, f)
        if max(abs(u - x), abs(v - y)) >= 1:
            print(f"  {a}  {u:.1f} to {v:.1f} becomes {x:.1f} to {y:.1f}")
    for least in (0, 5, 30):
        print(f"  dives of {least:2d} s or more:                ", line(once(rows(codas, depth, four, least=least))))
    smooth = {a: (median_filter(p, int(5 * f) | 1, mode="nearest"), f) for a, (p, f) in depth.items()}
    print("  depth smoothed over 5 s on every tag:", line(once(rows(codas, smooth, four))))
    with open(HERE.parent / "behaviour-labels" / "deployments.csv", newline="") as f:
        on = {r["tag"][5:]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
    print("  only while T-1632 has it on a whale: ", line(once([r for r in pairs if on[r[0]][0] <= r[2] <= on[r[0]][1]])))

    print("\nBLIND SPOT: hours of the listening tag with both tags on a whale, and how many of them have the second tag above 2 m or below 400 m, where it lists little itself")
    hours = np.zeros((4, 2))
    for (a, b), off in four.items():
        (p, f), (q, g) = depth[a], depth[b]
        on, too = worn(p, f), worn(q, g)
        t = np.arange(max(on[0], too[0] + off), min(on[1], too[1] + off))
        za, zb = p[(t * f).astype(int)], q[((t - off) * g).astype(int)]
        for k in range(4):
            here = np.searchsorted(EDGES, za, "right") == k
            hours[k] += here.sum() / 3600, (here & ((zb < 2) | (zb >= 400))).sum() / 3600
    print("  " + "  ".join(f"{n} m {u:.1f} of {h:.1f} h ({u / h:.0%})" for n, (h, u) in zip(NAMES, hours)))
