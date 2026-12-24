"""Is the accent of a clan (T-1709) made by the way recording days get their clan name? See plan.md.

Usage: python3 -I experiments/clan-name-leak/run.py pacific_coda_data.csv --planted [trials worlds] | --real
--planted reads only counts of calls, places and dates from the table and makes up every interval.
Needs NumPy.
"""
import csv
import hashlib
import itertools
import sys

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
N = np.arange(4, 11)
K = 5            # rhythm kinds for each number of clicks
MIN_CALLS, MIN_DAYS, MIN_YEARS, MIN_GROUPS = 3, 5, 2, 6
EVERY = np.array(list(itertools.permutations(range(7))))


def read(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
        sys.exit("unexpected version of the table")
    days, calls = {}, []
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        n = int(r["nclicks"])
        if len(r["date"]) != 10 or r["clan_name"] == "#N/A" or not 4 <= n <= 10:
            continue
        x = [float(r[f"ICI{i}"]) for i in range(1, n)]
        if min(x) <= 0:
            continue
        key = (r["loc"], r["date"])
        if key not in days:
            days[key] = (len(days), r["clan_name"], int(r["date"][:4]))
        calls.append((days[key][0], n, x))
    clans = sorted({v[1] for v in days.values()})
    return dict(day=np.array([c[0] for c in calls]), n=np.array([c[1] for c in calls]),
                x={n: np.array([c[2] for c in calls if c[1] == n]) for n in N},
                year=np.array([v[2] for v in days.values()]), clans=clans,
                name=np.array([clans.index(v[1]) for v in days.values()]))


def kmeans(z, w, k, rng, tries=4, steps=30):
    """Weighted k-means. Returns kinds of all rows."""
    best = None
    for _ in range(tries):
        c = z[rng.choice(len(z), min(k, len(z)), replace=False, p=w / w.sum())]
        for _ in range(steps):
            d = ((z[:, None] - c[None]) ** 2).sum(2)
            lab = d.argmin(1)
            for j in range(len(c)):
                m = lab == j
                if m.any():
                    c[j] = np.average(z[m], axis=0, weights=w[m])
        cost = (w * d.min(1)).sum()
        if best is None or cost < best[0]:
            best = cost, lab
    return best[1]


def features(day, n_of, x, nd, rng, k=K):
    """Per day: use of rhythm kinds (tempo removed), and mean speed at each number of clicks, plain and given the rhythm."""
    use = np.zeros((nd, len(N), k))
    plain, given = np.full((nd, len(N)), np.nan), np.full((nd, len(N)), np.nan)
    for a, n in enumerate(N):
        d, g = day[n_of == n], x[n]
        speed = np.log(g.mean(1))
        z = np.log(g) - np.log(g).mean(1, keepdims=True)
        cnt = np.bincount(d, minlength=nd)
        w = 1 / cnt[d]
        lab = kmeans(z, w, k, rng)
        np.add.at(use, (d, a, lab), 1)
        # speed expected from the rhythm alone: a level for each kind and one common slope on the shape
        one = np.eye(k)[lab]
        zc = z - (one @ ((one * w[:, None]).T @ z / np.maximum((one * w[:, None]).sum(0), 1e-9)[:, None]))
        X = np.hstack([one, zc[:, :-1]])
        beta = np.linalg.solve(X.T @ (X * w[:, None]) + 1e-3 * np.eye(X.shape[1]), X.T @ (speed * w))
        ok = cnt >= MIN_CALLS
        for out, v in ((plain, speed), (given, speed - X @ beta)):
            out[ok, a] = (np.bincount(d, v, nd) / np.maximum(cnt, 1))[ok]
    return use.reshape(nd, -1), plain, given


def rename(use, name, year, ng):
    """Name each day from its rhythms only. The model of a clan comes from days of other years."""
    share = use / np.maximum(use.sum(1, keepdims=True), 1)
    score = np.full((len(name), ng), -np.inf)
    for y in np.unique(year):
        t = year == y
        for g in range(ng):
            m = (name == g) & ~t
            if m.sum() >= 3:
                p = share[m].mean(0) + .01
                score[t, g] = share[t] @ np.log(p / p.sum())
    return score.argmax(1), score


def halves(v, name, block, ng, rng, k):
    """Groups by numbers of clicks for two halves that share no block (a year, or a day as in T-1709). Centered over groups."""
    out = np.full((k, 2, ng, len(N)), np.nan)
    for s in range(k):
        for g in range(ng):
            m = name == g
            ys = rng.permutation(np.unique(block[m]))
            for h in (0, 1):
                q = v[m & np.isin(block, ys[h::2])]
                c = np.isfinite(q).sum(0)
                out[s, h, g] = np.where(c > 0, np.nansum(q, 0) / np.maximum(c, 1), np.nan)
    c = np.isfinite(out).sum(2, keepdims=True)
    return out - np.nansum(out, 2, keepdims=True) / np.maximum(c, 1)


def link(a, b, orders, other=True):
    """T-1709's score: correlation of half A at one number of clicks with half B at another, for every renaming of half B."""
    L = len(N)
    M = (~np.eye(L, dtype=bool) if other else np.eye(L, dtype=bool)).astype(float)
    fa, fb = np.isfinite(a).astype(float), np.isfinite(b).astype(float)
    a, b = np.nan_to_num(a), np.nan_to_num(b)
    num = np.einsum("sgi,ij,shj->sgh", a, M, b, optimize=True)
    aa = np.einsum("sgi,ij,shj->sgh", a ** 2, M, fb, optimize=True)
    bb = np.einsum("sgi,ij,shj->sgh", fa, M, b ** 2, optimize=True)
    r = np.arange(a.shape[1])
    f = lambda t: t[:, r, orders].sum(2)
    return (f(num) / np.sqrt(np.maximum(f(aa) * f(bb), 1e-18))).mean(0)


def test(v, name, year, rng, splits=40, orders=None, by_day=False):
    """r, one-sided p, reach of 95% of the renamed sets, r at the same length, groups used."""
    keep = [g for g in np.unique(name) if ((name == g) & np.isfinite(v).any(1)).sum() >= MIN_DAYS
            and len(np.unique(year[(name == g) & np.isfinite(v).any(1)])) >= MIN_YEARS]
    ng = len(keep)
    if ng < 3:
        return np.nan, 1., np.nan, np.nan, ng
    new = np.full(len(name), -1)
    for i, g in enumerate(keep):
        new[name == g] = i
    t = halves(v, new, np.arange(len(name)) if by_day else year, ng, rng, splits)
    every = np.array(list(itertools.permutations(range(ng)))) if ng <= 7 else np.array([rng.permutation(ng) for _ in range(5000)])
    if orders and len(every) > orders:
        every = np.vstack([np.arange(ng), every[rng.choice(len(every), orders, replace=False)]])
    null = link(t[:, 0], t[:, 1], every)
    r = link(t[:, 0], t[:, 1], np.arange(ng)[None])[0]
    return r, np.mean(null >= r - 1e-12), np.quantile(null, .95) - null.mean(), link(t[:, 0], t[:, 1], np.arange(ng)[None], False)[0], ng


def tie(v, name, use, year, lam=1.):
    """Inside published names: can the rhythms of a day tell its speed? Correlation of the speed of a day with a ridge
    forecast from its rhythms, learned on days of other years. Near 0 if rhythm habits and speed are not tied day by day."""
    c = np.isfinite(v)
    v = np.where(c, v - np.nansum(v, 0) / np.maximum(c.sum(0), 1), 0)
    ok = c.any(1)
    t, u = v.sum(1) / np.maximum(c.sum(1), 1), np.sqrt(use / np.maximum(use.sum(1, keepdims=True), 1))
    t, u, g, y = t[ok], u[ok], name[ok], year[ok]
    for q in np.unique(g):
        m = g == q
        t[m] -= t[m].mean()
        u[m] -= u[m].mean(0)
    f = np.zeros(len(t))
    for q in np.unique(y):
        m = y == q
        f[m] = u[m] @ np.linalg.solve(u[~m].T @ u[~m] + lam * np.eye(u.shape[1]), u[~m].T @ t[~m])
    return np.corrcoef(f, t)[0, 1]


def everything(day, n_of, x, name, year, ng, rng, splits=40, orders=None, k=K):
    use, plain, given = features(day, n_of, x, len(name), rng, k)
    new, score = rename(use, name, year, ng)
    res = dict(agree=np.mean([np.mean(new[name == g] == g) for g in np.unique(name)]))
    for vn, v in (("plain", plain), ("given rhythm", given)):
        for nn, nm in (("published names", name), ("names from rhythm", new)):
            res[vn, nn] = test(v, nm, year, rng, splits, orders)
        res[vn, "tie"] = tie(v, name, use, year)
    res["as T-1709"] = test(plain, name, year, rng, splits, orders, by_day=True)
    return res, new, use, plain, given


def verdict(res):
    """The rule of the plan."""
    r0 = res["given rhythm", "published names"][0]
    r, p, reach, _, ng = res["given rhythm", "names from rhythm"]
    if ng < MIN_GROUPS:
        return "undecided"
    if p < .05 and r >= r0 * 2 / 3:
        return "stands"
    if p >= .05 and r + reach < r0 / 2 and res["agree"] >= .5:
        return "falls"
    return "undecided"


# --- made-up whales -------------------------------------------------------------------------------------------------

def world(real, rng, clans, accent, own, day_sd, tie, year_sd=.03, cut="types"):
    """Made-up intervals on the real grid of days and numbers of calls.
    clans: rhythm habits belong to clans. accent: spread of clan speed common to all lengths. own: spread of clan speed at one length.
    day_sd: spread of a day's speed. tie: share of a day's speed that goes with its rhythm habit.
    cut: 'truth' keeps true names, 'types' names days by grouping them on kinds of calls sorted by rhythm AND speed, as the catalogue does."""
    nd, L, k = len(real["name"]), len(N), 6
    ng = 7
    truth = real["name"]
    shape = {n: rng.normal(0, .35, (k, n - 1)) for n in N}
    even = {n: -np.abs(shape[n] - shape[n].mean(1, keepdims=True)).mean(1) for n in N}
    level = {n: rng.normal(0, .12, k) for n in N}
    habit = rng.normal(0, 1, nd)                                   # a day's taste for even rhythms
    taste = rng.normal(0, 1.5 if clans else 0, (ng, L, k))
    base = rng.normal(0, 1, (L, k))
    ctempo = rng.normal(0, 1, ng)
    ctempo = accent * (ctempo - ctempo.mean()) / ctempo.std()
    cown = rng.normal(0, own, (ng, L))
    tempo = day_sd * (np.sqrt(1 - tie ** 2) * rng.normal(0, 1, nd) + tie * habit)
    ytempo = {(g, y): rng.normal(0, year_sd) for g in range(ng) for y in np.unique(real["year"])}
    tempo = tempo + np.array([ytempo[g, y] for g, y in zip(truth, real["year"])])
    x, types = {}, np.zeros((nd, L, k * 3))
    for a, n in enumerate(N):
        d = real["day"][real["n"] == n]
        z = (even[n] - even[n].mean()) / even[n].std()
        logit = base[a] + taste[truth, a] + 1.0 * habit[:, None] * z + rng.normal(0, .8, (nd, k))
        p = np.exp(logit); p /= p.sum(1, keepdims=True)
        j = (p[d].cumsum(1) > rng.random(len(d))[:, None]).argmax(1)
        s = level[n][j] + tempo[d] + ctempo[truth[d]] + cown[truth[d], a] + rng.normal(0, .06, len(d))
        x[n] = np.exp(np.log(.2) + s[:, None] + shape[n][j] + rng.normal(0, .05, (len(d), n - 1)))
        lv = np.log(x[n].mean(1))
        third = np.zeros(len(d), int)
        for q in range(k):
            m = j == q
            if m.sum() > 5:
                third[m] = np.searchsorted(np.quantile(lv[m], [1 / 3, 2 / 3]), lv[m])
        np.add.at(types, (d, a, j * 3 + third), 1)
    if cut == "truth":
        return x, truth
    t = types.reshape(nd, -1)
    t = np.sqrt(t / t.sum(1, keepdims=True))
    return x, kmeans(t, np.ones(nd), 7, rng, tries=8)


WORLDS = [
    ("no clans at all, days differ in speed by 10%", dict(clans=False, accent=0, own=0, day_sd=.10, tie=0, cut="types")),
    ("no clans at all, days differ in speed by 20%", dict(clans=False, accent=0, own=0, day_sd=.20, tie=0, cut="types")),
    ("no clans at all, and days with even rhythms are fast (tie .3)", dict(clans=False, accent=0, own=0, day_sd=.20, tie=.3, cut="types")),
    ("no clans at all, and days with even rhythms are fast (tie .6)", dict(clans=False, accent=0, own=0, day_sd=.20, tie=.6, cut="types")),
    ("clans in rhythm only, names mix rhythm and speed", dict(clans=True, accent=0, own=.05, day_sd=.20, tie=0, cut="types")),
    ("clans in rhythm only, true names", dict(clans=True, accent=0, own=.05, day_sd=.15, tie=0, cut="truth")),
    ("clans with an accent of 5%, true names", dict(clans=True, accent=.05, own=.05, day_sd=.15, tie=0, cut="truth")),
    ("clans with an accent of 10%, true names", dict(clans=True, accent=.10, own=.05, day_sd=.15, tie=0, cut="truth")),
    ("clans with an accent of 15%, true names", dict(clans=True, accent=.15, own=.05, day_sd=.15, tie=0, cut="truth")),
    ("clans with an accent of 20%, true names", dict(clans=True, accent=.20, own=.05, day_sd=.15, tie=0, cut="truth")),
]


def show(res):
    r, p, reach, same, ng = res["as T-1709"]
    print(f"  T-1709 as it was, halves by day: r {r:+.2f}  one-sided p {p:.4f} | same length {same:+.2f}")
    for vn in ("plain", "given rhythm"):
        for nn in ("published names", "names from rhythm"):
            r, p, reach, same, ng = res[vn, nn]
            print(f"  speed {vn:12} | {nn:17} | r {r:+.2f}  band {r - reach:+.2f} to {r + reach:+.2f}  one-sided p {p:.4f} | same length {same:+.2f} | groups {ng}")
        print(f"  speed {vn:12} | tie of rhythm and speed inside a published name {res[vn, 'tie']:+.2f}")


def main():
    real = read(sys.argv[1])
    nd = len(real["name"])
    if "--planted" in sys.argv:
        at = sys.argv.index("--planted")
        trials, part = (int(sys.argv[at + 1]), sys.argv[at + 2]) if len(sys.argv) > at + 2 else (60, "")
        for i, (label, kw) in enumerate(WORLDS):
            if part and str(i) not in part.split(","):
                continue
            rng = np.random.default_rng(100 + i)
            out = []
            for _ in range(trials):
                x, name = world(real, rng, **kw)
                out.append(everything(real["day"], real["n"], x, name, real["year"], 7, rng, 10, 300)[0])
            print(label)
            print("   names agree %.2f" % np.mean([o["agree"] for o in out]))
            q = np.array([o["as T-1709"] for o in out])
            print(f"   T-1709 as it was, halves by day | r median {np.nanmedian(q[:, 0]):+.2f} | p<.05 {np.mean(q[:, 1] < .05):.2f}")
            for vn in ("plain", "given rhythm"):
                for nn in ("published names", "names from rhythm"):
                    q = np.array([o[vn, nn] for o in out])
                    print(f"   {vn:12} | {nn:17} | r median {np.nanmedian(q[:, 0]):+.2f} ({np.nanquantile(q[:, 0], .1):+.2f} to {np.nanquantile(q[:, 0], .9):+.2f}) | p<.05 {np.mean(q[:, 1] < .05):.2f} | groups {q[:, 4].mean():.1f}")
                q = np.array([o[vn, "tie"] for o in out])
                print(f"   {vn:12} | tie {np.nanmedian(q):+.2f} ({np.nanquantile(q, .1):+.2f} to {np.nanquantile(q, .9):+.2f})")
            vs = [verdict(o) for o in out]
            print("   verdicts", {v: round(vs.count(v) / trials, 2) for v in ("stands", "falls", "undecided")}, flush=True)
        return
    rng = np.random.default_rng(1)
    res, new, use, plain, given = everything(real["day"], real["n"], real["x"], real["name"], real["year"], 7, rng)
    print(f"days {nd}, calls {len(real['day'])}, rhythm names agree with published names (clans equal) {res['agree']:.2f}")
    print("published name -> name from rhythm")
    print("       " + " ".join(f"{c:>5}" for c in real["clans"]))
    for g, c in enumerate(real["clans"]):
        print(f"  {c:5}" + " ".join(f"{np.sum((real['name'] == g) & (new == h)):5d}" for h in range(7)))
    show(res)
    print("VERDICT:", verdict(res))


if __name__ == "__main__":
    main()
