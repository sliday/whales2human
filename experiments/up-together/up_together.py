"""Do companions come up together only because they went down together?

    python3 -I up_together.py plan     cases by the gap between their starts, and chance. No two ends are compared
    python3 -I up_together.py power    made-up whales that meet, and made-up whales that only look as if they did
    python3 -I up_together.py score    the frozen score, once

Reads dives.csv beside it (made by dives.py). Needs numpy. The rules are written out in plan.md."""
import csv
import datetime as dt
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

MARCH = ("4400837", "4405841", "4405843", "4405963")     # tagged 27 March 2007, close together
APRIL = ("4400829", "4405883", "4405910", "4405922")     # tagged 2 April 2007, mostly kilometres apart
NEAR, APART, BLOCK = 2.0, 5.0, 6                         # min, min, dives
DEALS, LEVEL = 9999, .025


def clock(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() / 60


WINDOW = {MARCH: ("2007-03-27T18:50:00Z", "2007-03-27T21:50:00Z", "2007-03-30T00:00:00Z", "2007-03-30T03:00:00Z"),
          APRIL: ("2007-04-02T22:41:00Z", "2007-04-03T01:41:00Z", "2007-04-10T06:00:00Z", "2007-04-10T06:36:00Z")}


def load(group):
    """whale -> rows of leaves, back in minutes; and the two moments between which a coming up counts"""
    first, lo, hi, last = map(clock, WINDOW[group])
    d = {w: [] for w in group}
    for r in csv.DictReader(open(Path(__file__).with_name("dives.csv"))):
        if r["whale"] in d and first <= clock(r["leaves"]) < last:
            d[r["whale"]].append((clock(r["leaves"]), clock(r["back"])))
    return {w: np.array(v) for w, v in d.items()}, lo, hi


def deal(d, rng, block=BLOCK):
    """Every whale keeps its starts. Its dive times change places inside runs of `block` neighbouring dives."""
    out = {}
    for w, v in d.items():
        n = len(v)
        run = (np.arange(n) + rng.integers(block)) // block if block else np.zeros(n)
        out[w] = np.c_[v[:, 0], v[:, 0] + (v[:, 1] - v[:, 0])[np.lexsort((rng.random(n), run))]]
    return out


def joint(d, lo, hi, near=NEAR, apart=APART, pairs=None):
    """Comings up within `near` minutes of the companion's nearest one: begun within `apart` minutes, begun further apart"""
    n = np.zeros(2, int)
    for a, b in pairs or combinations(sorted(d), 2):
        x = d[a][(d[a][:, 1] >= lo) & (d[a][:, 1] < hi)]
        if len(x) and len(d[b]):
            gap = abs(x[:, None, 1] - d[b][None, :, 1])
            j = gap.argmin(1)
            hit = gap[np.arange(len(x)), j] <= near
            s = abs(x[:, 0] - d[b][j, 0])[hit]
            n += [(s <= apart).sum(), (s > apart).sum()]
    return n


def ends(d, lo, hi, within=5.0):
    """The set of T-1434: dives that are each other's nearest start, within 5 min. Median minutes between their ends"""
    out = []
    for a, b in combinations(sorted(d), 2):
        g = abs(d[a][:, None, 0] - d[b][None, :, 0])
        for i in np.flatnonzero((d[a][:, 0] >= lo) & (d[a][:, 0] < hi)):
            j = g[i].argmin()
            if g[i, j] < within and g[:, j].argmin() == i:
                out.append(abs(d[a][i, 1] - d[b][j, 1]))
    return np.median(out), len(out)


def tail(real, null, low=False):
    return (1 + ((null <= real + 1e-9) if low else (null >= real)).sum()) / (1 + len(null))


def verdict(p_near, p_apart, apart, floor):
    if p_apart <= LEVEL:
        return "THEY MEET"
    if p_near <= LEVEL and apart < floor:
        return "ONLY DIVES BEGUN TOGETHER"
    return "UNDECIDED"


# ---------------------------------------------------------------- made-up whales
def slid(d, rng):
    return {w: v + rng.uniform(-40, 40) for w, v in d.items()}


def meet(d, rng, q, reach=10.0, unit=False):
    """With chance q the later of two ends less than `reach` minutes apart moves next to the earlier one, however the dives began.
    unit: only for dives begun within 5 minutes."""
    d = {w: v.copy() for w, v in d.items()}
    for a, b in combinations(sorted(d), 2):
        for i in range(len(d[a])):
            j = abs(d[b][:, 1] - d[a][i, 1]).argmin()
            g = d[b][j, 1] - d[a][i, 1]
            if abs(g) < reach and rng.random() < q and (not unit or abs(d[a][i, 0] - d[b][j, 0]) <= APART):
                w, k = (b, j) if g > 0 else (a, i)
                d[w][k, 1] = max(d[w][k, 0] + 8, d[w][k, 1] - abs(g) * rng.uniform(.8, 1))
    return d


def alike(d, rng, share):
    """Dives begun within 15 minutes meet the same food: a share of the difference from the usual length is common"""
    d = {w: v.copy() for w, v in d.items()}
    usual = {w: np.median(v[:, 1] - v[:, 0]) for w, v in d.items()}
    for a, b in combinations(sorted(d), 2):
        for i, (s, e) in enumerate(d[b]):
            j = abs(d[a][:, 0] - s).argmin()
            if abs(d[a][j, 0] - s) <= 15:
                d[b][i, 1] = s + max(8, usual[b] + (1 - share) * (e - s - usual[b]) + share * (d[a][j, 1] - d[a][j, 0] - usual[a]))
    return d


def leave(d, rng, q, reach=6.0):
    """Whales that take no notice of each other below, but at the surface wait for one another: with chance q a whale that would leave up to
    `reach` minutes before a companion leaves with it. Its later dives move along."""
    d = slid(d, rng)
    todo = sorted((v[i, 0], w, i) for w, v in d.items() for i in range(1, len(v)))
    for _, w, i in todo:
        t = d[w][i, 0]
        others = [v[k, 0] - t for x, v in d.items() if x != w for k in np.flatnonzero((v[:, 0] > t) & (v[:, 0] <= t + reach) & (np.r_[-1e9, v[:-1, 1]] <= t))]
        if others and rng.random() < q:
            d[w][i:] += min(others)
    return d


def floor_of(d, lo, hi, total, rng, runs=400):
    """If the whole excess came from whales that meet, how few cases begun apart would still be seen in 95% of tries? The strength of the
    meeting is set so that the number of all joint comings up is the one published before this plan."""
    best = min(np.arange(.02, .5, .02), key=lambda q: abs(np.mean([joint(meet(deal(d, rng), rng, q), lo, hi).sum() for _ in range(40)]) - total))
    n = np.array([joint(meet(deal(d, rng), rng, best), lo, hi) for _ in range(runs)])
    return np.percentile(n[:, 1], 5), best, n.mean(0)


PUBLISHED = 50                                          # T-1669: 19 + 31 comings up within 120 s, sensor zeros corrected


def power(d, lo, hi, runs=200, deals=300):
    rng = np.random.default_rng(1)
    floor, best, mean = floor_of(d, lo, hi, PUBLISHED, rng)
    print(f"whales that meet with chance {best:.2f} give {mean[0]:.1f} begun together and {mean[1]:.1f} begun apart, floor {floor:.0f}")
    worlds = [("no link, whole records slid", lambda: slid(d, rng)), ("starts kept, times dealt", lambda: deal(d, rng)),
              (f"they meet, {best:.2f}", lambda: meet(deal(d, rng), rng, best)), ("they meet, 0.30", lambda: meet(deal(d, rng), rng, .3)),
              ("only dives begun together, 0.5", lambda: meet(deal(d, rng), rng, .5, unit=True)), ("only dives begun together, 0.8", lambda: meet(deal(d, rng), rng, .8, unit=True)),
              ("same food, half", lambda: alike(deal(d, rng), rng, .5)), ("same food, 0.8", lambda: alike(deal(d, rng), rng, .8)),
              ("wait at the surface, 0.5", lambda: leave(d, rng, .5)), ("wait at the surface, 0.9", lambda: leave(d, rng, .9))]
    for name, world in worlds:
        got, seen = [], []
        for _ in range(runs):
            w = world()
            r, null = joint(w, lo, hi), np.array([joint(deal(w, rng), lo, hi) for _ in range(deals)])
            got.append(verdict(tail(r[0], null[:, 0]), tail(r[1], null[:, 1]), r[1], floor))
            seen.append(np.r_[r, null.mean(0)])
        m = np.mean(seen, 0)
        print(f"{name:32s} together {m[0]:4.1f} by chance {m[2]:4.1f}, apart {m[1]:4.1f} by chance {m[3]:4.1f}   "
              + ", ".join(f"{v} {got.count(v) / runs:.0%}" for v in ("THEY MEET", "ONLY DIVES BEGUN TOGETHER", "UNDECIDED")), flush=True)


def report(name, d, lo, hi, rng, deals=DEALS, **o):
    block = o.pop("block", BLOCK)
    r, null = joint(d, lo, hi, **o), np.array([joint(deal(d, rng, block), lo, hi, **o) for _ in range(deals)])
    p = [tail(r[k], null[:, k]) for k in (0, 1)]
    print(f"{name:34s} together {r[0]:3d} by chance {null[:, 0].mean():5.1f} p {p[0]:.4f}   apart {r[1]:3d} by chance {null[:, 1].mean():5.1f} "
          f"({np.percentile(null[:, 1], 2.5):.0f} to {np.percentile(null[:, 1], 97.5):.0f}) p {p[1]:.4f}   all {r.sum():3d} by chance {null.sum(1).mean():5.1f} p {tail(r.sum(), null.sum(1)):.4f}", flush=True)
    return r, p


def score():
    rng = np.random.default_rng(20261223)
    d, lo, hi = load(MARCH)
    floor, *_ = floor_of(d, lo, hi, PUBLISHED, np.random.default_rng(1))
    r, p = report("March, from hour 3 (decides)", d, lo, hi, rng)
    print(f"floor {floor:.0f}\nVERDICT {verdict(*p, r[1], floor)}")
    (m, n), null = ends(d, lo, hi), np.array([ends(deal(d, rng), lo, hi)[0] for _ in range(4999)])
    q = tail(m, null, True)
    print(f"set of T-1434: {n} pairs begun within 5 min, ends {m:.1f} min apart, by chance {np.median(null):.1f}, p {q:.4f} -> {'they end together' if q <= .05 else 'not shown'}")
    print("planned checks, no vote")
    for h in (6, 9, 12):
        report(f"from hour {h}", d, lo + 60 * (h - 3), hi, rng, 1999)
    for near in (1, 3, 5):
        report(f"within {near} min", d, lo, hi, rng, 1999, near=near)
    for apart in (3, 10):
        report(f"apart means over {apart} min", d, lo, hi, rng, 1999, apart=apart)
    for block in (4, 10, 0):
        report(f"dealt in runs of {block or 'the whole record'}", d, lo, hi, rng, 1999, block=block)
    for a, b in combinations(MARCH, 2):
        report(f"only {a} and {b}", d, lo, hi, rng, 1999, pairs=[(a, b)])
    report("without 4405841 and 4405963", d, lo, hi, rng, 1999, pairs=[x for x in combinations(MARCH, 2) if x != ("4405841", "4405963")])
    report("April, mostly kilometres apart", *load(APRIL), rng, 1999)


def plan():
    for name, group in (("March", MARCH), ("April", APRIL)):
        d, lo, hi = load(group)
        rng = np.random.default_rng(0)
        null = np.array([joint(deal(d, rng), lo, hi) for _ in range(999)])
        up = {w: int(((v[:, 1] >= lo) & (v[:, 1] < hi)).sum()) for w, v in d.items()}
        spread = {w: "%.0f (%.0f to %.0f)" % tuple(np.percentile(v[:, 1] - v[:, 0], (50, 25, 75))) for w, v in d.items()}
        print(f"{name}: comings up that count {up}, dive times in min {spread}\n  by chance {null[:, 0].mean():.1f} within {NEAR:.0f} min of a companion's from dives begun within {APART:.0f} min, "
              f"{null[:, 1].mean():.1f} (sd {null[:, 1].std():.1f}) from dives begun further apart; pairs begun within 5 min: {ends(d, lo, hi)[1]}")


if __name__ == "__main__":
    {"plan": plan, "power": lambda: power(*load(MARCH)), "score": score}[sys.argv[1]]()
