"""Do whales kilometres apart drift in hunting depth together over the hours, as whales side by side do?

python -I far_drift.py FOLDER --plan   counts and power on made-up depths, never the true ones
python -I far_drift.py FOLDER          the score and the checks
FOLDER holds accessory.csv.zip and gps.csv. Definitions are in plan.md. The score is that of T-1401, unchanged. Needs NumPy.
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "shared-layer")]
import goc  # noqa: E402
import shared_layer as sl  # noqa: E402

ARMS = {"near, under 3 km": (0, 3), "apart, 3 to 20 km": (3, 20), "far, over 20 km": (20, 1e9)}
NEAR, APART, FAR = ARMS
PAIR = "4405883", "4405910"


def links(H, P, least=300, shift=0):
    """[(date, a, b, i, j, km)]: hunts of two whales on one local date that overlap by `least` seconds.
    With `shift`, b's hunts come from that many dates later, moved back to the same clock time."""
    out = []
    for a, b in combinations(goc.WHALES, 2) if not shift else [(x, y) for x in goc.WHALES for y in goc.WHALES if x != y]:
        for w, d in H:
            if w == a and (b, d + shift) in H:
                g, h = H[a, d], H[b, d + shift]
                s = h[:, :2] - 86400 * shift
                over = np.minimum(g[:, None, 1], s[None, :, 1]) - np.maximum(g[:, None, 0], s[None, :, 0])
                for i, j in zip(*np.nonzero(over >= least)):
                    m = (max(g[i, 0], s[j, 0]) + min(g[i, 1], s[j, 1])) / 2
                    out.append((d, (a, d), (b, d + shift), i, j, np.nan if shift else goc.km(P[a], P[b], m)))
    return out


def arm(H, rows, lo=None, hi=None, keep=lambda a, b: True):
    """{(date, whale-day, whale-day): matrix} for pairs with three matched hunts on both sides, as in T-1401"""
    out = {}
    for d, a, b, i, j, far in rows:
        if keep(a[0], b[0]) and (lo is None or lo <= far < hi):
            out.setdefault((d, a, b), np.zeros((len(H[a]), len(H[b]))))[i, j] = 1
    return {k: w for k, w in out.items() if min(w.any(0).sum(), w.any(1).sum()) >= 3}


def gap(N, A, Z, rng, n=4999):
    """near minus apart with dates drawn with replacement, the same dates for both"""
    dates = sorted({k[0] for L in (N, A) for k in L})
    pick, v = rng.multinomial(len(dates), np.ones(len(dates)) / len(dates), size=n), []
    for L in (N, A):
        num, den = (x[:, 0] for x in sl.parts(L, {t: z[None] for t, z in Z.items()}))
        of = np.array([[k[0] == d for k in L] for d in dates], float)
        with np.errstate(invalid="ignore", divide="ignore"):
            v.append((pick @ (of @ num)) / (pick @ (of @ den)))
    d = v[0] - v[1]
    return np.quantile(d[np.isfinite(d)], [.025, .975])


def verdict(pn, pa, lo):
    return "A WIDE LAYER" if pa <= .05 else "BEING TOGETHER" if pn <= .05 and lo > 0 else "UNDECIDED"


def made_up(H, share, tau, rng):
    """one drift for all whales plus each whale's own, both with memory `tau`"""
    t0, t1 = min(h[0, 0] for h in H.values()), max(h[-1, 1] for h in H.values())
    grid = np.arange(t0, t1 + 600, 600.0)
    k = np.exp(-600 / tau)

    def drift():
        e, x = rng.standard_normal(len(grid)), np.empty(len(grid))
        x[0] = e[0]
        for i in range(1, len(grid)):
            x[i] = k * x[i - 1] + np.sqrt(1 - k * k) * e[i]
        return x
    common, own = drift(), {w: drift() for w in goc.WHALES}
    return {t: np.sqrt(share) * np.interp(h[:, :2].mean(1), grid, common) + np.sqrt(1 - share) * np.interp(h[:, :2].mean(1), grid, own[t[0]])
            for t, h in H.items()}


def trial(a):
    H, L, share_near, share_far, tau, seed = a
    rng = np.random.default_rng(seed)
    near, far = made_up(H, share_near, tau, rng), made_up(H, share_far, tau, rng)
    pn, pa, pf = (sl.test(L[k], z, rng, 199)[2] for k, z in ((NEAR, near), (APART, far), (FAR, far)))
    lo = -1
    if pn <= .05 < pa:  # the interval matters only here
        n, m = {("n", *t): z for t, z in near.items()}, {("m", *t): z for t, z in far.items()}
        tag = lambda x, L: {(d, (x, *p), (x, *q)): w for (d, p, q), w in L.items()}
        lo = gap(tag("n", L[NEAR]), tag("m", L[APART]), {**n, **m}, rng, 999)[0]
    return pn <= .05, pa <= .05, pf <= .05, verdict(pn, pa, lo)


def plan(H, L):
    print("\nPOWER, 200 made-up seas each. Share is the part of the variance that whales have in common, in the near arm / in the others")
    with ProcessPoolExecutor(6) as ex:
        for tau in (3600, 10800):
            for sn, sf in ((0, 0), (.3, .3), (.5, .5), (.5, 0), (.7, 0), (.5, .25)):
                r = list(ex.map(trial, [(H, L, sn, sf, tau, s) for s in range(200)], chunksize=10))
                v = Counter(x[3] for x in r)
                print("memory %d h, share %.2f / %.2f: passes near %3.0f%%, apart %3.0f%%, far %3.0f%%  | rule says %s" % (
                    tau // 3600, sn, sf, *(100 * np.mean([x[k] for x in r]) for k in range(3)), ", ".join("%s %.0f%%" % (k, n / 2) for k, n in v.most_common())), flush=True)


def line(name, L, Z, rng, n=sl.DRAWS):
    if not L:
        return print("%-52s no pair has three matched hunts" % name)
    got, null, p = sl.test(L, Z, rng, n)
    a, b = sl.parts(L, {t: z[None] for t, z in Z.items()})
    print("%-52s %2d pair-days %2d dates %3d links  %+.2f (chance %+.2f) p %.4f   each pair-day the same %+.2f" % (
        name, len(L), len({k[0] for k in L}), sum(w.sum() for w in L.values()), got, null, p, (a / b).mean()), flush=True)
    return got, p


def score(H, P, L, rng):
    Z = {t: h[:, 2] for t, h in H.items()}
    print("\nTHE SCORE")
    (gn, pn), (ga, pa), _ = (line(k, L[k], Z, rng) for k in ARMS)
    lo, hi = gap(L[NEAR], L[APART], Z, rng)
    print("near minus apart %+.2f, 95%% by date %+.2f to %+.2f" % (gn - ga, lo, hi))
    print("By the plan:", verdict(pn, pa, lo))

    print("\nIS IT THE TIME OF DAY? The partner comes from another date at the same clock time")
    whales = {k: {(p[0], q[0]) for _, p, q in L[k]} for k in ARMS}
    other = [r for s in range(-10, 11) if s for r in links(H, P, shift=s)]
    for k in ARMS:
        line(k + ", partner of another date", arm(H, other, keep=lambda a, b: (a, b) in whales[k] or (b, a) in whales[k]), Z, rng, 1999)
    line("a whale and itself on another date", arm(H, [r for s in range(1, 14) for r in self_links(H, s)]), Z, rng, 1999)
    hour = {t: ((h[:, :2].mean(1) + goc.LOCAL) % 86400) / 3600 for t, h in H.items()}
    dev = {t: z - z.mean() for t, z in Z.items()}
    for lo, hi in zip(range(0, 24, 4), range(4, 28, 4)):
        m = [np.mean(np.concatenate([dev[t][(hour[t] >= lo) & (hour[t] < hi)] for t in dev if t[0] == w] or [[np.nan]])) for w in goc.WHALES
             if any(((hour[t] >= lo) & (hour[t] < hi)).any() for t in dev if t[0] == w)]
        print("  %2d to %2d h local: %+4.0f m against the mean of the day, %d whales" % (lo, hi, np.mean(m), len(m)))

    print("\nCHECKS")
    rows = links(H, P)
    for k, (a, b) in ARMS.items():
        line("4405883 and 4405910, " + k, arm(H, rows, a, b, lambda x, y: (x, y) == PAIR), Z, rng, 4999)
        line("without that pair, " + k, arm(H, rows, a, b, lambda x, y: (x, y) != PAIR), Z, rng, 4999)
    for name, (a, b) in {"under 1 km": (0, 1), "1 to 5 km": (1, 5), "5 to 20 km": (5, 20)}.items():
        line(name, arm(H, rows, a, b), Z, rng, 4999)
    for least in (60, 1200):
        r = links(H, P, least)
        for k, (a, b) in ARMS.items():
            line("overlap %d min, %s" % (least // 60, k), arm(H, r, a, b), Z, rng, 1999)
    log = {t: np.log(z) for t, z in Z.items()}
    flat = {t: z - np.polyval(np.polyfit(h[:, 0], z, 1), h[:, 0]) if len(z) > 3 else z for (t, h), z in zip(H.items(), Z.values())}
    for name, D in (("log depth", log), ("a straight trend out of each whale-day", flat)):
        for k in ARMS:
            line("%s, %s" % (name, k), L[k], D, rng, 1999)
    for k in ARMS:
        for d in sorted({q[0] for q in L[k]}):
            line("%s, without %s" % (k, np.datetime64(d, "D")), {q: w for q, w in L[k].items() if q[0] != d}, Z, rng, 1999)


def self_links(H, shift):
    out = []
    for w, d in H:
        if (w, d + shift) in H:
            g, s = H[w, d], H[w, d + shift][:, :2] - 86400 * shift
            over = np.minimum(g[:, None, 1], s[None, :, 1]) - np.maximum(g[:, None, 0], s[None, :, 0])
            out += [(d, (w, d), (w, d + shift), i, j, np.nan) for i, j in zip(*np.nonzero(over >= 300))]
    return out


if __name__ == "__main__":
    H, P = goc.whole(sys.argv[1])
    rows = links(H, P)
    L = {k: arm(H, rows, *v) for k, v in ARMS.items()}
    for k, v in L.items():
        print("%-20s %2d pair-days, %2d dates, %3d links: %s" % (k, len(v), len({q[0] for q in v}), sum(w.sum() for w in v.values()),
              ", ".join("%s-%s %d" % (a[-3:], b[-3:], n) for (a, b), n in Counter((p[0], q[0]) for _, p, q in v).most_common())))
    plan(H, L) if "--plan" in sys.argv else score(H, P, L, np.random.default_rng(sl.SEED))
