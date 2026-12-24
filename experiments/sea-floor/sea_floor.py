"""Does the sea floor under a group of whales explain why their hunting depths drift together?

python -I sea_floor.py FOLDER CHART --plan   counts and power on made-up depths, never the true ones
python -I sea_floor.py FOLDER CHART          the score and the checks
FOLDER holds accessory.csv.zip and gps.csv of S-GOC, CHART is the box of ETOPO 2022. Definitions are in plan.md. Needs NumPy.
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "far-drift"), str(here.parent / "shared-layer")]
import chart  # noqa: E402
import far_drift as fd  # noqa: E402
import goc  # noqa: E402
import shared_layer as sl  # noqa: E402

march = lambda a, b: a in goc.MARCH and b in goc.MARCH
NEAR_FLOOR = 100.  # metres: a dive whose greatest depth comes this near the charted floor is "at the floor"


def where(p, t, gap=4 * 3600):
    """latitude and longitude at t on a straight line between fixes at most four hours apart, NaN without them (the rule of goc.km)"""
    t = np.asarray(t, float)
    j = np.clip(np.searchsorted(p[:, 0], t), 1, len(p) - 1)
    ok = (t > p[0, 0]) & (t <= p[-1, 0]) & (p[j, 0] - p[j - 1, 0] <= gap)
    return tuple(np.where(ok, np.interp(t, p[:, 0], p[:, k]), np.nan) for k in (1, 2))


class Sea:
    """hunts, places and the floor under them"""

    def __init__(self, folder, box):
        self.H, self.P = goc.whole(folder)
        self.chart = chart.load(box)
        self.mid = {t: h[:, :2].mean(1) for t, h in self.H.items()}
        self.depth = {t: h[:, 2] for t, h in self.H.items()}
        self.floor = {t: self.under(t[0], m) for t, m in self.mid.items()}
        self.rows = fd.links(self.H, self.P)

    def under(self, whale, t):
        return chart.floor(self.chart, *where(self.P[whale], t))

    def most(self, folder):
        """greatest depth of the dive of each hunt"""
        out = {}
        for w, (t, z) in goc.depths(Path(folder)).items():
            for (v, d), h in self.H.items():
                if v == w:
                    out[v, d] = np.array([z[a:b + 1].max() for a, b in zip(np.searchsorted(t, h[:, 0]), np.searchsorted(t, h[:, 1]))])
        return out


def take_out(L, depth, floor, each=False):
    """follow score, slope, agreement and agreement with the floor taken out, on the hunts that have a floor.
    L are the pairs, depth and floor one array per whale and date. `each` fits a slope per whale and date instead of one for all."""
    days = sorted({t for _, a, b in L for t in (a, b)})
    keep = {t: np.isfinite(floor[t]) for t in days}
    keep = {t: k for t, k in keep.items() if k.sum() >= 3}
    x = {t: depth[t][k] - depth[t][k].mean() for t, k in keep.items()}
    y = {t: floor[t][k] - floor[t][k].mean() for t, k in keep.items()}
    xy, xx, yy = ({t: (p[t] * q[t]).sum() for t in x} for p, q in ((x, y), (x, x), (y, y)))
    den = sum(np.sqrt(xx[t] * yy[t]) for t in x)
    follow = sum(xy.values()) / den if den > 0 else 0.
    slope = sum(xy.values()) / sum(yy.values()) if sum(yy.values()) > 0 else 0.
    left = {t: x[t] - (xy[t] / yy[t] if yy[t] > 0 else 0.) * y[t] if each else x[t] - slope * y[t] for t in x}
    M = {q: w[np.ix_(keep[q[1]], keep[q[2]])] for q, w in L.items() if q[1] in keep and q[2] in keep}
    M = {q: w for q, w in M.items() if min(w.any(0).sum(), w.any(1).sum()) >= 3}
    if not M:
        return follow, slope, np.nan, np.nan
    a0, a1 = (sl.agree(M, {t: v[None] for t, v in z.items()})[0] for z in (x, left))
    return follow, slope, a0, a1


def spans(S, L):
    """for each date, the first and the last middle of a hunt among the whales of the pairs"""
    out = {}
    for t in {t for _, a, b in L for t in (a, b)}:
        lo, hi = out.get(t[1], (np.inf, -np.inf))
        out[t[1]] = min(lo, S.mid[t].min()), max(hi, S.mid[t].max())
    return out


def shifted(S, L, span, rng):
    """the floor under the same tracks at another hour of the date: one shift for all whales of a date, turning round within the date"""
    by = {d: rng.uniform(0, hi - lo) for d, (lo, hi) in sorted(span.items())}
    return {t: S.under(t[0], span[t[1]][0] + (S.mid[t] - span[t[1]][0] + by[t[1]]) % (span[t[1]][1] - span[t[1]][0]))
            for t in sorted({t for _, a, b in L for t in (a, b)})}


def test(S, L, depth, floor, rng, n=sl.DRAWS, each=False):
    """the four numbers, then chance from shifted floors: mean follow, p of follow, mean drop, p of the drop"""
    f, s, a0, a1 = take_out(L, depth, floor, each)
    span = spans(S, L)
    null = np.array([take_out(L, depth, shifted(S, L, span, rng), each) for _ in range(n)])
    nf, nd = np.nan_to_num(null[:, 0], nan=-9), np.nan_to_num(null[:, 2] - null[:, 3], nan=-9)
    return f, s, a0, a1, nf[nf > -9].mean(), (1 + (nf >= f - 1e-12).sum()) / (n + 1), nd[nd > -9].mean(), (1 + (nd >= a0 - a1 - 1e-12).sum()) / (n + 1)


def verdict(p_follow, a0, a1, p_drop):
    if p_follow <= .05 and a1 <= a0 / 2 and p_drop <= .05:
        return "THE SEA FLOOR"
    return "NOT THE SEA FLOOR" if a1 >= .75 * a0 else "UNDECIDED"


def world(S, L, kind, tau, rng, share=.6, off=.5, wrong=0.):
    """made-up hunting depths at the real hunt times. `company`: one drift for the group, nothing from the floor.
    `floor`: the floor at the true place less 100 m plus the whale's own drift. `both`: half of the common part from each.
    The true place is `off` km (standard deviation, north and east) from the place we use, and the true floor differs from the chart
    by one drift for the whole group with a standard deviation of `wrong` metres and a memory of an hour."""
    days = sorted({t for _, a, b in L for t in (a, b)})
    HK = {t: S.H[t] for t in days}
    if kind == "company":
        return {t: 400 + 60 * z for t, z in fd.made_up(HK, share, tau, rng).items()}
    err = fd.made_up(HK, 1., 3600, rng)
    true = {}
    for t in days:
        la, lo = where(S.P[t[0]], S.mid[t])
        b = chart.floor(S.chart, la + rng.normal(0, off / 111.2, len(la)), lo + rng.normal(0, off / 111.2, len(lo)) / np.cos(np.radians(la)))
        true[t] = np.where(np.isfinite(b), b, S.floor[t]) + wrong * err[t]
    dev = np.concatenate([(v - np.nanmean(v))[np.isfinite(v)] for v in true.values()])
    sd = np.sqrt((dev ** 2).mean())
    if kind == "floor":
        rest = fd.made_up(HK, 0., tau, rng)
        return {t: np.nan_to_num(true[t], nan=1000.) - 100 + np.sqrt((1 - share) / share) * sd * rest[t] for t in days}
    rest = fd.made_up(HK, (share / 2) / (1 - share / 2), tau, rng)  # the other half of the common part, and each whale's own
    return {t: np.nan_to_num(true[t], nan=1000.) - 100 + np.sqrt((1 - share / 2) / (share / 2)) * sd * rest[t] for t in days}


def ready(S, L):
    global SEA, PAIRS
    SEA, PAIRS = S, L


def trial(a):
    (kind, tau, off, wrong, seed), S, L = a, SEA, PAIRS
    rng = np.random.default_rng(seed)
    f, s, a0, a1, _, pf, _, pd = test(S, L, world(S, L, kind, tau, rng, off=off, wrong=wrong), S.floor, rng, 199)
    return verdict(pf, a0, a1, pd), a0, a1, f


def plan(S, L):
    print("\nPOWER, 200 made-up seas each, 199 shifted floors in each. The common part is .6 of the variance.")
    print("Place off: how far the true place of a hunt is from the place we use. Chart wrong: an error of the chart shared by the group.")
    with ProcessPoolExecutor(6, initializer=ready, initargs=(S, L)) as ex:
        for kind, tau, off, wrong in (("company", 3600, 0, 0), ("company", 10800, 0, 0), ("floor", 3600, .5, 0), ("floor", 10800, .5, 0), ("floor", 3600, 1., 0),
                                      ("floor", 3600, .5, 50), ("floor", 3600, 1., 100), ("both", 3600, .5, 0), ("both", 10800, .5, 0)):
            r = list(ex.map(trial, [(kind, tau, off, wrong, s) for s in range(200)], chunksize=10))
            v = Counter(x[0] for x in r)
            print("%-7s memory %d h, place off %.1f km, chart wrong %3d m: agreement %+.2f, floor out %+.2f, follow %+.2f | rule says %s" % (
                kind, tau // 3600, off, wrong, *(np.nanmean([x[k] for x in r]) for k in (1, 2, 3)), ", ".join("%s %.0f%%" % (k, n / 2) for k, n in v.most_common())), flush=True)


def line(name, S, L, depth, floor, rng, n=1999, each=False):
    f, s, a0, a1, nf, pf, nd, pd = test(S, L, depth, floor, rng, n, each)
    print("%-46s follow %+.2f (chance %+.2f) p %.4f | slope %+.2f | agreement %+.2f, floor out %+.2f, drop %+.2f (chance %+.2f) p %.4f" % (
        name, f, nf, pf, s, a0, a1, a0 - a1, nd, pd), flush=True)
    return f, s, a0, a1, pf, pd


def score(S, L, folder, rng):
    days = sorted({t for _, a, b in L for t in (a, b)})
    most = S.most(folder)
    cat = lambda D, m=None: np.concatenate([D[t][np.isfinite(S.floor[t]) if m is None else m[t]] for t in days])
    b, d, g = cat(S.floor), cat(S.depth), cat(most)
    print("\nROOM under the hunts of the group, %d hunts with a floor" % len(b))
    print("charted floor: median %.0f m, from %.0f to %.0f. Hunting depth: median %.0f m. Greatest depth of the dive: median %.0f m" % (np.median(b), b.min(), b.max(), np.median(d), np.median(g)))
    print("room from the greatest depth to the floor: median %.0f m, a quarter under %.0f m" % (np.median(b - g), np.quantile(b - g, .25)))
    print("at the floor (within %d m of it, or below the chart): %d of %d hunts, %.0f%%. Below the chart: %d" % (NEAR_FLOOR, (b - g < NEAR_FLOOR).sum(), len(b), 100 * (b - g < NEAR_FLOOR).mean(), (b - g < 0).sum()))
    inside = lambda D: np.sqrt(np.concatenate([(D[t][np.isfinite(S.floor[t])] - D[t][np.isfinite(S.floor[t])].mean()) ** 2 for t in days]).mean())
    print("within one whale and date the floor changes by %.0f m (standard deviation), the hunting depth by %.0f m" % (inside(S.floor), inside(S.depth)))

    print("\nTHE SCORE")
    a, _, p = sl.test(L, S.depth, rng)
    print("agreement of the group on all hunts %+.2f, p %.4f by turning the depths round" % (a, p))
    f, s, a0, a1, pf, pd = line("the March group, under 3 km", S, L, S.depth, S.floor, rng, sl.DRAWS)
    print("the floor takes out %.0f%% of the agreement" % (100 * (1 - a1 / a0)))
    print("By the plan:", verdict(pf, a0, a1, pd) if p <= .05 else "NOTHING TO EXPLAIN")

    print("\nCHECKS")
    Z = {t: S.depth[t][np.isfinite(S.floor[t])] for t in days}
    B = {t: S.floor[t][np.isfinite(S.floor[t])] for t in days}
    got = sum(((Z[t] - Z[t].mean()) * (B[t] - B[t].mean())).sum() for t in days) / sum(np.sqrt(((Z[t] - Z[t].mean()) ** 2).sum() * ((B[t] - B[t].mean()) ** 2).sum()) for t in days)
    T = sl.turned(Z, rng, 4999)
    null = sum(((T[t] - T[t].mean(1, keepdims=True)) * (B[t] - B[t].mean())).sum(1) for t in days) / sum(np.sqrt(((T[t] - T[t].mean(1, keepdims=True)) ** 2).sum(1) * ((B[t] - B[t].mean()) ** 2).sum()) for t in days)
    print("follow %+.2f, p %.4f with the depths of each whale turned round, the chance of T-1401" % (got, (1 + (null >= got - 1e-12).sum()) / 5000))
    line("a slope for each whale and date", S, L, S.depth, S.floor, rng, each=True)
    line("greatest depth in place of hunting depth", S, L, most, S.floor, rng)
    for name, k in (("floor at the fix before the hunt", -1), ("floor at the fix after the hunt", 0)):
        at = {}
        for t in days:
            p = S.P[t[0]]
            j = np.clip(np.searchsorted(p[:, 0], S.mid[t]), 1, len(p) - 1)
            at[t] = np.where(np.isfinite(S.floor[t]), chart.floor(S.chart, p[j + k, 1], p[j + k, 2]), np.nan)
        line(name, S, L, S.depth, at, rng)
    hour = {}
    for t in days:
        p = S.P[t[0]]
        j = np.clip(np.searchsorted(p[:, 0], S.mid[t]), 1, len(p) - 1)
        hour[t] = np.where(p[j, 0] - p[j - 1, 0] <= 3600, S.floor[t], np.nan)
    line("only fixes at most an hour apart", S, L, S.depth, hour, rng)
    high = {t: np.where(S.floor[t] - most[t] >= NEAR_FLOOR, S.floor[t], np.nan) for t in days}
    line("without the hunts at the floor", S, L, S.depth, high, rng)
    for w in goc.MARCH:
        line("without whale " + w, S, {q: m for q, m in L.items() if w not in (q[1][0], q[2][0])}, S.depth, S.floor, rng)
    for d in sorted({q[0] for q in L}):
        line("only %s" % np.datetime64(d, "D"), S, {q: m for q, m in L.items() if q[0] == d}, S.depth, S.floor, rng)
    print("each whale and date: " + ", ".join("%s %s %+.2f" % (t[0][-3:], str(np.datetime64(t[1], "D"))[5:], np.corrcoef(Z[t], B[t])[0, 1]) for t in days if len(Z[t]) >= 3))
    april = fd.arm(S.H, S.rows, 0, 3, lambda a, b: a in goc.APRIL and b in goc.APRIL)
    line("the April whales, under 3 km", S, april, S.depth, S.floor, rng)
    line("all pairs under 3 km", S, fd.arm(S.H, S.rows, 0, 3), S.depth, S.floor, rng)
    line("the March group, 3 to 20 km", S, fd.arm(S.H, S.rows, 3, 20, march), S.depth, S.floor, rng)


if __name__ == "__main__":
    S = Sea(sys.argv[1], sys.argv[2])
    L = fd.arm(S.H, S.rows, 0, 3, march)
    days = sorted({t for _, a, b in L for t in (a, b)})
    print("the March group, under 3 km: %d pairs and dates, %d dates, %d matches, %d whales and dates, %d hunts, %d with a floor" % (
        len(L), len({q[0] for q in L}), sum(w.sum() for w in L.values()), len(days), sum(len(S.mid[t]) for t in days), sum(np.isfinite(S.floor[t]).sum() for t in days)))
    plan(S, L) if "--plan" in sys.argv else score(S, L, sys.argv[1], np.random.default_rng(sl.SEED))
