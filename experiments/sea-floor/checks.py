"""Attempts to break the score, all chosen after it.  python -I checks.py FOLDER CHART"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sea_floor as sf  # noqa: E402
from sea_floor import chart, fd, goc, sl  # noqa: E402


def above(S, L, tau, rng, off, wrong, room=200.):
    """a made-up sea where the floor is all there is: each whale hunts 30 m above the true floor plus a room of its own that drifts,
    never below the floor. Place and chart are wrong as in sea_floor.world."""
    days = sorted({t for _, a, b in L for t in (a, b)})
    HK = {t: S.H[t] for t in days}
    err, own = fd.made_up(HK, 1., 3600, rng), fd.made_up(HK, 0., tau, rng)
    out = {}
    for t in days:
        la, lo = sf.where(S.P[t[0]], S.mid[t])
        b = chart.floor(S.chart, la + rng.normal(0, off / 111.2, len(la)), lo + rng.normal(0, off / 111.2, len(lo)) / np.cos(np.radians(la)))
        out[t] = np.nan_to_num(np.where(np.isfinite(b), b, S.floor[t]), nan=1000.) + wrong * err[t] - 30 - room * np.abs(own[t])
    return out


def ready(S, L):
    global SEA, PAIRS
    SEA, PAIRS = S, L


def trial(a):
    (tau, off, wrong, seed), S, L = a, SEA, PAIRS
    rng = np.random.default_rng(seed)
    Z = above(S, L, tau, rng, off, wrong)
    f, s, a0, a1, _, pf, _, pd = sf.test(S, L, Z, S.floor, rng, 199)
    days = sorted({t for _, a, b in L for t in (a, b)})
    k = {t: np.isfinite(S.floor[t]) for t in days}
    room = np.concatenate([S.floor[t][k[t]] - Z[t][k[t]] - 35 for t in days])  # the greatest depth is 35 m below the hunting depth in the median
    return f, a0, 1 - a1 / a0, (room < 0).mean(), np.median(room), (room < -100).mean(), (room < -200).mean(), sf.verdict(pf, a0, a1, pd)


if __name__ == "__main__":
    S = sf.Sea(sys.argv[1], sys.argv[2])
    L = fd.arm(S.H, S.rows, 0, 3, sf.march)
    rng = np.random.default_rng(sl.SEED)
    days = sorted({t for _, a, b in L for t in (a, b)})
    most, has = S.most(sys.argv[1]), {t: np.isfinite(S.floor[t]) for t in days}
    cat = lambda D, pick=days: np.concatenate([D[t][has[t]] for t in pick])

    print("1. HOW WRONG IS THE CHART UNDER THE GROUP?")
    over = cat(most) - cat(S.floor)
    print("the greatest depth of the dive is below the charted floor in %d of %d hunts: by more than 50 m in %d, more than 100 m in %d, more than 200 m in %d, at most by %.0f m" % (
        (over > 0).sum(), len(over), (over > 50).sum(), (over > 100).sum(), (over > 200).sum(), over.max()))
    print("of the hunts below the chart, median %.0f m below" % np.median(over[over > 0]))

    print("\n2. DATE BY DATE AND WHALE BY WHALE")
    sd = lambda D, pick: np.sqrt(np.concatenate([(D[t][has[t]] - D[t][has[t]].mean()) ** 2 for t in pick]).mean())
    for name, groups in (("date", sorted({t[1] for t in days})), ("whale", goc.MARCH)):
        for g in groups:
            pick = [t for t in days if g in t]
            b, m = cat(S.floor, pick), cat(most, pick)
            print("%s %s: %3d hunts, charted floor median %4.0f m (%.0f to %.0f), within a whale and date the floor changes by %3.0f m and the hunting depth by %3.0f m, room median %4.0f m, at the floor %3d (%2.0f%%), below the chart %2d" % (
                name, np.datetime64(g, "D") if name == "date" else g, len(b), np.median(b), b.min(), b.max(), sd(S.floor, pick), sd(S.depth, pick), np.median(b - m), (b - m < 100).sum(), 100 * (b - m < 100).mean(), (b - m < 0).sum()))

    print("\n3. ARE COMPANIONS OVER THE SAME FLOOR?")
    M = {q: w[np.ix_(has[q[1]], has[q[2]])] for q, w in L.items()}
    far = np.array([r[5] for r in S.rows if (r[0], r[1], r[2]) in L and r[5] < 3])
    print("matched whales are %.1f km apart in the median, a tenth over %.1f km" % (np.median(far), np.quantile(far, .9)))
    for name, D in (("the charted floors of two matched whales agree at", S.floor), ("their hunting depths at", S.depth)):
        print("%s %+.2f; by date %s" % (name, sl.agree(M, {t: D[t][has[t]][None] for t in days})[0], ", ".join(
            "%s %+.2f" % (str(np.datetime64(d, "D"))[5:], sl.agree({q: w for q, w in M.items() if q[0] == d}, {t: D[t][has[t]][None] for t in days})[0]) for d in sorted({q[0] for q in M}))))

    print("\n4. THE SAME WHALE AND FLOOR, HUNTS WELL ABOVE THE FLOOR AND HUNTS AT IT")
    for name, cut in (("hunts with 100 m of room or more", lambda r: r >= 100), ("hunts with 200 m of room or more", lambda r: r >= 200), ("hunts at the floor or below the chart", lambda r: r < 100)):
        fl = {t: np.where(cut(S.floor[t] - most[t]), S.floor[t], np.nan) for t in days}
        print("%-38s %3d hunts" % (name, sum(np.isfinite(v).sum() for v in fl.values())), end="  ")
        sf.line("", S, L, S.depth, fl, rng)

    print("\n5. COULD A WRONG CHART HIDE THE FLOOR? Made-up seas where the floor is all there is, 120 each, memory 1 h")
    print("real result for comparison: follow +0.45, the floor takes out 17%, 24% of dives below the chart, 5% by more than 100 m, 2% by more than 200 m, median room 111 m")
    with ProcessPoolExecutor(6, initializer=ready, initargs=(S, L)) as ex:
        for off, wrong in ((.5, 0), (1., 100), (1., 150), (1., 200), (1., 300), (2., 300)):
            r = list(ex.map(trial, [(3600, off, wrong, s) for s in range(120)], chunksize=10))
            v = np.array([x[:7] for x in r])
            print("place off %.1f km, chart wrong %3d m: agreement %+.2f, follow %+.2f, floor takes out %3.0f%%, dives below the chart %2.0f%%, by more than 100 m %2.0f%%, 200 m %2.0f%%, median room %3.0f m | takes out 17%% or less in %2.0f%% of seas | rule: %s" % (
                off, wrong, v[:, 1].mean(), v[:, 0].mean(), 100 * v[:, 2].mean(), 100 * v[:, 3].mean(), 100 * v[:, 5].mean(), 100 * v[:, 6].mean(), v[:, 4].mean(), 100 * (v[:, 2] <= .17).mean(),
                ", ".join("%s %.0f%%" % (k, 100 * n / len(r)) for k, n in sorted({x[7]: sum(y[7] == x[7] for y in r) for x in r}.items(), key=lambda kv: -kv[1]))), flush=True)

    print("\n6. NO CHART NEEDED: THE SAME PLACE AT ANOTHER HOUR. If the floor sets the depth, two hunts at one place are alike whenever they happen")
    who = np.concatenate([[i] * has[t].sum() for i, t in enumerate(days)])
    la, lo = (np.concatenate([sf.where(S.P[t[0]], S.mid[t])[k][has[t]] for t in days]) for k in (0, 1))
    start, end, dep = (np.concatenate([S.H[t][has[t], k] for t in days]) for k in (0, 1, 2))
    bed = cat(S.floor)
    km = np.hypot((la[:, None] - la[None]) * 111.2, (lo[:, None] - lo[None]) * 111.2 * np.cos(np.radians(la[:, None])))
    over = np.minimum(end[:, None], end[None]) - np.maximum(start[:, None], start[None])
    apart = np.abs(start[:, None] - start[None]) / 3600
    whale = np.array([goc.MARCH.index(days[i][0]) for i in who])
    other, upper = whale[:, None] != whale[None], np.triu(np.ones_like(km, bool), 1)
    T = sl.turned({i: dep[who == i] for i in range(len(days))}, rng, 1999)
    turned = np.empty((1999, len(dep)))
    for i in range(len(days)):
        turned[:, who == i] = T[i]
    cells = {"same place (under 0.5 km), same time, two whales": (km < .5) & (over >= 300) & other,
             "same place, 1 to 6 h apart, two whales": (km < .5) & (over <= 0) & (apart >= 1) & (apart < 6) & other,
             "same place, over 6 h apart, two whales": (km < .5) & (apart >= 6) & other,
             "same place, over 6 h apart, one whale": (km < .5) & (apart >= 6) & ~other,
             "same place (under 1 km), over 6 h apart, any whales": (km < 1) & (apart >= 6),
             "over 3 km away, same time, two whales": (km >= 3) & (over >= 300) & other,
             "over 3 km away, over 6 h apart, two whales": (km >= 3) & (apart >= 6) & other}
    for name, m in cells.items():
        a, b = np.nonzero(m & upper)
        if len(a) < 5:
            print("%-52s %4d pairs of hunts, too few" % (name, len(a)))
            continue
        got, null = np.median(np.abs(dep[a] - dep[b])), np.median(np.abs(turned[:, a] - turned[:, b]), 1)
        print("%-52s %5d pairs of hunts, %2d of the 10 whales and dates: depths differ by %3.0f m in the median, chance %3.0f m, p %.4f. Charted floors differ by %3.0f m" % (
            name, len(a), len(set(who[a]) | set(who[b])), got, null.mean(), (1 + (null <= got + 1e-9).sum()) / 2000, np.median(np.abs(bed[a] - bed[b]))), flush=True)

    if len(sys.argv) > 3:
        print("\n7. A SECOND CHART: SRTM15+ v1 (Sandwell, Becker and Smith), the chart the authors of the tags used")
        import copy
        import hashlib
        with open(sys.argv[3], "rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == "51e4bcd7f262b62ae6b55cd2cb18dc7be752bf67e17f9adf59a5fa2a123f21a3"
        a = np.loadtxt(sys.argv[3], delimiter=",", skiprows=2)
        a = a[np.lexsort((a[:, 1], a[:, 0]))]
        lat2, lon2 = np.unique(a[:, 0]), np.unique(a[:, 1])
        S2 = copy.copy(S)
        S2.chart = lat2, lon2, -a[:, 2].reshape(len(lat2), len(lon2))
        S2.floor = {t: S2.under(t[0], m) for t, m in S2.mid.items()}
        b2, m = np.concatenate([S2.floor[t][has[t]] for t in days]), cat(most)
        print("under the %d hunts the two charts differ by %.0f m in the median and by more than 100 m under %d. By the second chart the floor is at %.0f m in the median, %d hunts are at the floor and %d below the chart" % (
            len(m), np.median(np.abs(b2 - cat(S.floor))), (np.abs(b2 - cat(S.floor)) > 100).sum(), np.median(b2), (b2 - m < 100).sum(), (b2 - m < 0).sum()))
        sf.line("the March group, second chart", S2, L, S.depth, S2.floor, rng)
