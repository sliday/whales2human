"""Checks asked for in the review of #2087 by @siriusfreak, all after the score.  python -I review.py FOLDER CHART
Nothing here changes the score. The rules of each check are written out on the result page."""
import copy
import csv
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sea_floor as sf  # noqa: E402
from sea_floor import chart, fd, goc, sl  # noqa: E402

day = lambda d: str(np.datetime64(d, "D"))[5:]


def fixed(L, depth, floor, slope):
    """agreement, and agreement with the floor taken out by a slope given from outside"""
    days = sorted({t for _, a, b in L for t in (a, b)})
    keep = {t: np.isfinite(floor[t]) for t in days}
    x = {t: depth[t][k] - depth[t][k].mean() for t, k in keep.items()}
    y = {t: floor[t][k] - floor[t][k].mean() for t, k in keep.items()}
    M = {q: w[np.ix_(keep[q[1]], keep[q[2]])] for q, w in L.items()}
    M = {q: w for q, w in M.items() if min(w.any(0).sum(), w.any(1).sum()) >= 3}
    return tuple(sl.agree(M, {t: v[None] for t, v in z.items()})[0] for z in (x, {t: x[t] - slope * y[t] for t in x}))


def straight(S, days, D):
    """D with a straight line in time taken out of each whale and date, fitted on the hunts that have a floor"""
    out = {}
    for t in days:
        k, h = np.isfinite(S.floor[t]), (S.mid[t] - S.mid[t].mean()) / 3600
        out[t] = D[t] - np.polyval(np.polyfit(h[k], D[t][k], 1), h) if k.sum() >= 3 else D[t]
    return out


def says(name, S, L, depth, floor, rng):
    f, s, a0, a1, pf, pd = sf.line(name, S, L, depth, floor, rng)
    print("%46s takes out %3.0f%% | alone the rule would say %s" % ("", 100 * (1 - a1 / a0), sf.verdict(pf, a0, a1, pd)))


def trial(a):
    kind, tau, off, wrong, seed = a
    rng = np.random.default_rng(seed)
    Z = sf.world(sf.SEA, sf.PAIRS, kind, tau, rng, off=off, wrong=wrong)
    f, s, a0, a1, _, pf, _, pd = sf.test(sf.SEA, sf.PAIRS, Z, sf.SEA.floor, rng, 199)
    return sf.verdict(pf, a0, a1, pd), a0, 1 - a1 / a0, f


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    S = sf.Sea(folder, sys.argv[2])
    L = fd.arm(S.H, S.rows, 0, 3, sf.march)
    rng = np.random.default_rng(sl.SEED)
    days = sorted({t for _, a, b in L for t in (a, b)})
    dates = sorted({q[0] for q in L})
    most, has = S.most(folder), {t: np.isfinite(S.floor[t]) for t in days}
    cat = lambda D, pick=days: np.concatenate([D[t][has[t]] for t in pick])

    print("1. ONE DATE LEFT OUT, AND EACH DATE ALONE. One slope for the hunts that are scored. 1,999 shifted floors, so p moves by about .01 between runs")
    says("all three dates", S, L, S.depth, S.floor, rng)
    for d in dates:
        says("without " + day(d), S, {q: m for q, m in L.items() if q[0] != d}, S.depth, S.floor, rng)
    for d in dates:
        says("only " + day(d), S, {q: m for q, m in L.items() if q[0] == d}, S.depth, S.floor, rng)
    d28 = dates[1]
    one = {q: m for q, m in L.items() if q[0] == d28}
    high = {t: np.where(S.floor[t] - most[t] >= sf.NEAR_FLOOR, S.floor[t], np.nan) for t in days}
    says("only %s, without the hunts at the floor" % day(d28), S, one, S.depth, high, rng)
    f, s, a0, a1 = sf.take_out(one, straight(S, days, S.depth), {t: np.where(has[t], straight(S, days, S.floor)[t], np.nan) for t in days})
    print("only %s, a straight line in time taken out of depth and floor of each whale: follow %+.2f, agreement %+.2f, floor out %+.2f, takes out %.0f%% (no chance drawn)" % (day(d28), f, a0, a1, 100 * (1 - a1 / a0)))

    print("\n2. THE DATE TABLE WITH THE ONE SLOPE OF THE SCORE. The table on the page fits a slope for each date")
    slope = sf.take_out(L, S.depth, S.floor)[1]
    for d in dates:
        own = sf.take_out({q: m for q, m in L.items() if q[0] == d}, S.depth, S.floor)
        a0, a1 = fixed({q: m for q, m in L.items() if q[0] == d}, S.depth, S.floor, slope)
        print("%s: slope of the date %+.2f: %+.2f to %+.2f, takes out %3.0f%% | slope of the score %+.2f: %+.2f to %+.2f, takes out %3.0f%%" % (
            day(d), own[1], own[2], own[3], 100 * (1 - own[3] / own[2]), slope, a0, a1, 100 * (1 - a1 / a0)))

    print("\n3. HOW MANY HUNTS ARE AT THE FLOOR?")
    room = cat(S.floor) - cat(most)
    print("of %d hunts the greatest depth of the dive ends: more than 100 m below the chart %d, 0 to 100 m below %d, 0 to 100 m above %d, more than 100 m above %d" % (
        len(room), (room < -100).sum(), ((room >= -100) & (room < 0)).sum(), ((room >= 0) & (room < 100)).sum(), (room >= 100).sum()))
    print("within 100 m of the charted floor, above or below: %d. The %d of the page also count the %d that end more than 100 m below the chart" % (
        (np.abs(room) < 100).sum(), (room < 100).sum(), (room < -100).sum()))

    print("\n4. THE SAME PLACE AT ANOTHER HOUR: WHICH DATES, WHICH HUNTS, HOW SURE")
    who = np.concatenate([[i] * has[t].sum() for i, t in enumerate(days)])
    la, lo = (np.concatenate([sf.where(S.P[t[0]], S.mid[t])[k][has[t]] for t in days]) for k in (0, 1))
    start, end, dep = (np.concatenate([S.H[t][has[t], k] for t in days]) for k in (0, 1, 2))
    km = np.hypot((la[:, None] - la[None]) * 111.2, (lo[:, None] - lo[None]) * 111.2 * np.cos(np.radians(la[:, None])))
    over = np.minimum(end[:, None], end[None]) - np.maximum(start[:, None], start[None])
    apart = np.abs(start[:, None] - start[None]) / 3600
    whale = np.array([goc.MARCH.index(days[i][0]) for i in who])
    other, upper = whale[:, None] != whale[None], np.triu(np.ones_like(km, bool), 1)
    T = sl.turned({i: dep[who == i] for i in range(len(days))}, rng, 1999)
    turned = np.empty((1999, len(dep)))
    for i in range(len(days)):
        turned[:, who == i] = T[i]
    later = (over <= 0) & (apart >= 1) & (apart < 6)
    for name, m in (("under 0.5 km, same time, two whales", (km < .5) & (over >= 300) & other),
                    ("under 0.5 km, 1 to 6 h apart, two whales", (km < .5) & later & other),
                    ("over 3 km, same time, two whales", (km >= 3) & (over >= 300) & other),
                    ("over 3 km, 1 to 6 h apart, two whales", (km >= 3) & later & other),
                    ("over 3 km, 1 to 6 h apart, any whales", (km >= 3) & later)):
        a, b = np.nonzero(m & upper)
        diff = np.abs(dep[a] - dep[b])
        null = np.median(np.abs(turned[:, a] - turned[:, b]), 1)
        boot = np.median(diff[rng.integers(0, len(a), (9999, len(a)))], 1)
        used = Counter(np.r_[a, b].tolist()).most_common(2)
        print("%-42s %4d pairs of hunts: %3.0f m in the median (pairs drawn again: 95%% %3.0f to %3.0f m), chance %3.0f m, p %.4f" % (
            name, len(a), np.median(diff), *np.quantile(boot, (.025, .975)), null.mean(), (1 + (null <= np.median(diff) + 1e-9).sum()) / 2000))
        if len(a) < 100:
            by = Counter(tuple(sorted((day(days[who[i]][1]), day(days[who[j]][1])))) for i, j in zip(a, b))
            print("%-42s dates of the two hunts: %s | %d hunts in all, the two most used: %s" % ("", ", ".join("%s and %s %d" % (*k, n) for k, n in sorted(by.items())), len(set(a) | set(b)),
                  ", ".join("one of %s in %d pairs" % (days[who[i]][0], n) for i, n in used)))

    print("\n5. HOW GOOD ARE THE PLACES? Fixes of the four whales from the start of their records to the end of the last scored date")
    stop = (dates[-1] + 1) * 86400 - goc.LOCAL
    G = {w: [] for w in goc.WHALES}
    for r in csv.DictReader(open(folder / "gps.csv", newline="")):
        w = r["individual-local-identifier"]
        if w in G and r["location-lat"] and r["location-long"]:
            G[w].append((goc.seconds(r["timestamp"]), float(r["location-lat"]), float(r["location-long"]), float(r["gps:hdop"] or "nan"), float(r["gps:satellite-count"] or "nan")))
    G = {w: np.array(sorted(g)) for w, g in G.items()}
    F = np.concatenate([G[w][(G[w][:, 0] >= goc.FROM[w]) & (G[w][:, 0] < stop)] for w in goc.MARCH])
    print("%d fixes: HDOP median %.1f, over 10 in %d, over 20 in %d. Satellites: 4 in %d, 5 in %d, 6 or more in %d. None is marked as an outlier in the file and none is left out by the plan" % (
        len(F), np.nanmedian(F[:, 3]), (F[:, 3] > 10).sum(), (F[:, 3] > 20).sum(), (F[:, 4] == 4).sum(), (F[:, 4] == 5).sum(), (F[:, 4] >= 6).sum()))
    miss, deep = [], []
    for w in goc.MARCH:
        g = G[w][(G[w][:, 0] >= goc.FROM[w]) & (G[w][:, 0] < stop)]
        for i in range(1, len(g) - 1):
            if g[i + 1, 0] - g[i - 1, 0] <= 4 * 3600:
                u = (g[i, 0] - g[i - 1, 0]) / (g[i + 1, 0] - g[i - 1, 0])
                y, x = g[i - 1, 1] + u * (g[i + 1, 1] - g[i - 1, 1]), g[i - 1, 2] + u * (g[i + 1, 2] - g[i - 1, 2])
                miss.append(np.hypot((y - g[i, 1]) * 111.2, (x - g[i, 2]) * 111.2 * np.cos(np.radians(y))))
                deep.append(abs(float(chart.floor(S.chart, np.array([y]), np.array([x]))[0] - chart.floor(S.chart, g[i:i + 1, 1], g[i:i + 1, 2])[0])))
    miss, deep = np.array(miss), np.array(deep)
    print("a fix left out and found again on the line between its neighbours, %d fixes: off by %.2f km in the median, a tenth by more than %.2f km. The charted floor there differs by %.0f m in the median, a tenth by more than %.0f m" % (
        len(miss), np.median(miss), np.quantile(miss, .9), np.nanmedian(deep), np.nanquantile(deep, .9)))
    for cut in (10., 20.):
        S2 = copy.copy(S)
        S2.P = {w: g[~(g[:, 3] > cut), :3] for w, g in G.items()}
        S2.floor = {t: S2.under(t[0], m) for t, m in S2.mid.items()}
        S2.rows = fd.links(S2.H, S2.P)
        L2 = fd.arm(S2.H, S2.rows, 0, 3, sf.march)
        says("only fixes with HDOP up to %d: %d matches" % (cut, sum(w.sum() for w in L2.values())), S2, L2, S2.depth, S2.floor, rng)

    print("\n6. CAN THE RULE TELL HALF A FLOOR FROM NO FLOOR? Made-up seas as in the plan, 200 each, 199 shifted floors, memory 1 h")
    print("real result for comparison: agreement +0.57, follow +0.45, the floor takes out 17%")
    with ProcessPoolExecutor(6, initializer=sf.ready, initargs=(S, L)) as ex:
        for kind, off, wrong in (("company", 0., 0), ("both", .5, 0), ("both", 1., 100), ("both", 1., 150), ("floor", 1., 100), ("floor", 1., 150)):
            r = list(ex.map(trial, [(kind, 3600, off, wrong, s) for s in range(200)], chunksize=10))
            v = np.array([x[1:] for x in r])
            print("%-7s place off %.1f km, chart wrong %3d m: agreement %+.2f, follow %+.2f, floor takes out %3.0f%% (17%% or less in %2.0f%% of seas) | rule: %s" % (
                kind, off, wrong, v[:, 0].mean(), v[:, 2].mean(), 100 * v[:, 1].mean(), 100 * (v[:, 1] <= .17).mean(), ", ".join("%s %.0f%%" % (k, n / 2) for k, n in Counter(x[0] for x in r).most_common())), flush=True)
