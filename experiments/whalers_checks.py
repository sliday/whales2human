"""Second quantity and planned checks of whalers-plan.md. python experiments/whalers_checks.py INPUTS artefact | models | models-all | fits | rest | after"""
import collections
import datetime
import itertools
import sys

import numpy as np
from scipy.optimize import least_squares

import whalers as W

np.seterr(over="ignore")
root, part = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(20261224)
days = W.lags(W.load(root)[0])
clean = [d for d in days if not d["only"]]


def show(name, p, y=None, draws=5000, extra=(), unit="v", col=1):
    X, y = W.matrix(p, extra), np.array([d["struck"] for d in p]) if y is None else y
    b = W.fit(X, y)
    lo, hi = W.interval(W.boot(X, y, np.array([d[unit] for d in p]), draws, rng, b)[0])
    e = X[:, 1] > 0
    print(f"{name}: b {b[1]:+.3f} [{lo:+.3f}, {hi:+.3f}], ratio {np.exp(b[1]):.2f}; early {e.sum()} days of {len({d['v'] for d in p if d['early']})} voyages, late {(~e).sum()} of {len({d['v'] for d in p if not d['early']})}")
    return b


def years(gone):
    """MATLAB datevec of a span of days: year 0 has 366."""
    n = int(gone) + 0
    return 0 if n < 367 else datetime.date.fromordinal(n - 366).year


def yearly(dd):
    n, s = np.zeros(26), np.zeros(26)
    for d in dd:
        k = years(d["t"] - d["first"])
        if k < 26:
            n[k] += 1
            s[k] += d["struck"]
    return n, s


G, U = 21.75, 10.5


SCALES = np.geomspace(.05, 1000, 400)


def rate(n):
    """Sightings of one whale per day, as in the paper's code: mean days a year, all logbooks held to be 1 in 10, 170,000 whales."""
    return n[n > 0].mean() * 10 * G / (365 * 170000)


def linear(y, w, a, b):
    """Weighted least squares of y on two columns: coefficients and weighted sum of squares."""
    X, r = np.column_stack([a, b]), np.sqrt(w)
    q = np.linalg.lstsq(X * r[:, None], y * r, rcond=None)[0]
    return q, (w * (y - X @ q) ** 2).sum()


def curves(n, s, sr=None, quick=False):
    """The paper's models. Returns name -> (parameters, AIC). All but H2 are linear once the scale is given, so no starting values."""
    k = np.flatnonzero(n > 0)
    x, y, w, m = k.astype(float), s[k] / n[k], np.sqrt(n[k]), len(k)
    sr = rate(n) if sr is None else sr
    fits = {}
    E = np.exp(-x[:, None] / SCALES)
    r = np.sqrt(w)
    u, v, z = r / np.linalg.norm(r), (r[:, None] * E), r * y
    v, z = v - np.outer(u, u @ v), z - u * (u @ z)
    size = (v * v).sum(0)
    gain = np.where(size > 1e-10, (z @ v) ** 2 / np.maximum(size, 1e-10), 0)
    c = SCALES[gain.argmax()]
    (base, top), cost = linear(y, w, np.ones(m), np.exp(-x / c))
    if not quick:
        best = least_squares(lambda q: r * (y - q[0] - q[1] * np.exp(-x / q[2])), [base, top, c], x_scale=[1, 1, c])
        (base, top, c), cost = best.x, 2 * best.cost
    fits["exponential"] = np.array([top / (base + top), top, c]), cost
    for name, speed in (("H3 within a unit", 1), ("HX between units", G / U)):
        e = np.exp(-sr * 365 * x * speed)
        fits[name] = linear(y, w, G * e, G * (1 - e))
    if not quick:
        def vulnerable(b):
            a, c = b[1] * (1 - sr) ** (365 * x), (1 - b[1]) * (1 - sr * b[0]) ** (365 * x)
            return G * (a + b[0] * c) / (a + c)
        best = min((least_squares(lambda b: r * (y - vulnerable(b)), st, x_scale=np.abs(st)) for st in ([.02, .02], [.016, .005], [.02, .2], [.005, .05])), key=lambda f: f.cost)
        fits["H2 vulnerable, f1 = 1"] = best.x, 2 * best.cost
    return {name: (q, m * np.log(2 * np.pi) + m + m * np.log(cost / m) - np.log(w).sum() + 2 * len(q)) for name, (q, cost) in fits.items()}


if part == "artefact":
    print("1 the paper's rates by yearly lag: days, struck a day | without sightings-only voyages")
    (n, s), (n2, s2) = yearly(days), yearly(clean)
    for k in range(26):
        print(f"   {k:2d}  {n[k]:4.0f} {s[k] / n[k]:5.2f}  | {n2[k]:4.0f} {s2[k] / max(n2[k], 1):5.2f}")
    for name, (a, b) in dict(all=(n, s), without=(n2, s2)).items():
        for m, (q, aic) in curves(a, b).items():
            print(f"   {name}, {m}: AIC {aic:.2f},", f"fall {100 * q[0]:.0f}%, scale {q[2]:.2f} years" if m == "exponential" else "parameters " + " ".join(f"{v:.3f}" for v in q))
    print("second quantity: b with all voyages minus b without the sightings-only ones")
    p = W.arms(days)
    X, y = W.matrix(p), np.array([d["struck"] for d in p])
    keep, unit = np.array([not d["only"] for d in p]), np.array([d["v"] for d in p])
    names, at = np.unique(unit, return_inverse=True)
    b, c = W.fit(X, y), W.fit(X[keep], y[keep])
    out = []
    for _ in range(5000):
        w = np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[at].astype(float)
        if w[keep] @ X[keep, 1] > 0:
            u, v = w > 0, (w > 0) & keep
            out.append(W.fit(X[u], y[u], w[u], b)[1] - W.fit(X[v], y[v], w[v], c)[1])
    e = X[:, 1] > 0
    print(f"   all {b[1]:+.3f}, without {c[1]:+.3f}, difference {b[1] - c[1]:+.3f} [%+.3f, %+.3f]" % W.interval(np.array(out)))
    print(f"   raw log ratio: all {np.log(y[e].mean() / y[~e].mean()):+.3f}, without {np.log(y[e & keep].mean() / y[~e & keep].mean()):+.3f}")

if part.startswith("models"):
    paired = part == "models-all"
    use = days if paired else clean
    names = sorted({d["v"] for d in use})
    group = collections.defaultdict(list)
    for d in use:
        group[d["v"]].append(d)
    table = [yearly(group[v]) for v in names]
    a, b = np.array([t[0] for t in table]), np.array([t[1] for t in table])
    whole = np.array([not group[v][0]["only"] for v in names])
    runs = {"without sightings-only voyages": []}
    if paired:
        runs = {"all voyages": [], "without, sighting rate from what is left": [], "without, sighting rate from all voyages": []}
    for _ in range(2000):
        w = np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))
        for name, got in runs.items():
            v = w if name == "all voyages" else w * whole
            q = curves(v @ a, v @ b, rate(w @ a) if name.endswith("from all voyages") else None, quick=True)
            got.append((q["exponential"][0][0], q["exponential"][0][2], q["H3 within a unit"][1] - q["HX between units"][1]))
    print("9 voyages drawn 2,000 times" if not paired else "added after the score: the same with all voyages, as in the paper, and without on the same draws")
    for name, got in runs.items():
        f, c, d = np.array(got).T
        c = np.where(f > 0, c, np.nan)
        mid, lo, hi = np.nanquantile(c, [.5, .025, .975])
        print(f"   {name}: no fall in {100 * np.isnan(c).mean():.1f}%, else scale in years, median and 95%: {mid:.2f} [{lo:.2f}, {hi:.2f}] (0.05 and 1000: no limit)")
        print(f"      HX beats H3 by more than 2 AIC in {100 * (d > 2).mean():.1f}%, by more than 4 in {100 * (d > 4).mean():.1f}%, H3 beats HX by more than 2 in {100 * (d < -2).mean():.1f}%")
    if paired:
        c, e = np.array(runs["all voyages"]), np.array(runs["without, sighting rate from what is left"])
        ok = (c[:, 0] > 0) & (e[:, 0] > 0)
        print(f"   scale longer without them in {100 * (e[ok, 1] > c[ok, 1]).mean():.0f}% of the draws with a fall in both")

if part == "fits":
    every = W.load(root)[0]
    print("added after the score: other choices for the models, AIC")
    say = lambda name, f: print(f"   {name}: exponential {f['exponential'][1]:.2f} (scale {f['exponential'][0][2]:.2f} years), H3 {f['H3 within a unit'][1]:.2f}, HX {f['HX between units'][1]:.2f}, H2 {f['H2 vulnerable, f1 = 1'][1]:.2f}")
    n, s = yearly(clean)
    say("without, sighting rate from what is left", curves(n, s))
    say("without, sighting rate from all voyages", curves(n, s, rate(yearly(days)[0])))
    for km in (500, 2000):
        for name, only in (("all", True), ("without", False)):
            say(f"grounds of {km} km, {name}", curves(*yearly([d for d in W.lags(every, km) if only or not d["only"]])))
    group = collections.defaultdict(list)
    for r in W.rows(root):
        if r["Species"] == "Sperm":
            group[r["VIDYearSSeq"], float(r["Jul"])].append(W.num(r["NStruck"]))
    third = collections.defaultdict(float)
    for (key, t), v in group.items():
        if len(v) > 2:
            third[key.split(":")[0], t] += sum(v[2:])
    theirs = [dict(d, struck=d["struck"] - third.get((d["v"], d["t"]), 0)) for d in days]
    print(f"   struck in all: {sum(d['struck'] for d in days):.0f}, without the third row of a day {sum(d['struck'] for d in theirs):.0f} ({sum(d['struck'] != e['struck'] for d, e in zip(days, theirs))} days)")
    n, s = yearly(theirs)
    f = curves(n, s)
    print("   all voyages without those rows, AIC and AIC less the number of parameters (paper: -17.55, -12.14, -16.71, -9.95):")
    print("     ", "; ".join(f"{k} {a:.2f}, {a - len(q):.2f}" for k, (q, a) in f.items()))
    x = np.flatnonzero(n > 0)
    y, w, sr = s[x] / n[x], np.sqrt(n[x]), rate(n)
    fitted = {"exponential": lambda q: q[1] * ((1 - q[0]) / q[0] + np.exp(-x / q[2])), "H3 within a unit": lambda q: G * (q[0] * np.exp(-sr * 365 * x) + q[1] * (1 - np.exp(-sr * 365 * x))), "HX between units": lambda q: G * (q[0] * np.exp(-sr * 365 * x * G / U) + q[1] * (1 - np.exp(-sr * 365 * x * G / U)))}
    total = (w * (y - np.average(y, weights=w)) ** 2).sum() / (len(x) - 1)
    print("   adjusted R2 (paper: .42, .28, .40):", ", ".join(f"{k} {1 - (w * (y - g(f[k][0])) ** 2).sum() / (len(x) - len(f[k][0])) / total:.2f}" for k, g in fitted.items()))

if part == "rest":
    p = W.arms(clean)
    any_, tried = np.array([float(d["struck"] > 0) for d in p]), np.array([d["tried"] for d in p])
    X, unit = W.matrix(p), np.array([d["v"] for d in p])
    names, at = np.unique(unit, return_inverse=True)

    def logit(w):
        b = np.zeros(X.shape[1])
        for _ in range(40):
            q = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
            step = np.linalg.solve(X.T @ (X * (w * q * (1 - q))[:, None]) + 1e-6 * np.eye(len(b)), X.T @ (w * (any_ - q)))
            b += step
            if np.abs(step).max() < 1e-7:
                break
        return b[1]
    bs = [logit(np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[at].astype(float)) for _ in range(2000)]
    e = X[:, 1] > 0
    print(f"2 days with a strike: early {any_[e].mean():.3f}, late {any_[~e].mean():.3f}, log odds ratio {logit(np.ones(len(p))):+.3f} [%+.3f, %+.3f]" % W.interval(np.array(bs)))
    show("2 tried out", p, tried)

    la, lo, doy, y = (np.array([d[k] for d in p]) for k in ("lat", "lon", "doy", "struck"))
    a, o = np.radians(la), np.radians(lo)
    h = np.sin((a[e][:, None] - a[~e]) / 2) ** 2 + np.cos(a[e])[:, None] * np.cos(a[~e]) * np.sin((o[e][:, None] - o[~e]) / 2) ** 2
    gap = np.abs(doy[e][:, None] - doy[~e])
    near = ((np.degrees(2 * np.arcsin(np.sqrt(h))) * 60 * 1.852 < 500) & (np.minimum(gap, 365.25 - gap) <= 30)).astype(float)

    def matched(w):
        we, wl = w[e], near * w[~e]
        n = wl.sum(1)
        m = (n > 0) & (we > 0)
        if not m.any() or we[m] @ y[e][m] == 0 or we[m] @ ((wl[m] @ y[~e]) / n[m]) == 0:
            return np.nan
        return np.log((we[m] @ y[e][m]) / (we[m] @ ((wl[m] @ y[~e]) / n[m])))
    bs = np.array([matched(np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[at].astype(float)) for _ in range(2000)])
    m = near.sum(1) > 0
    print(f"3 matched on place and season: log ratio {matched(np.ones(len(p))):+.3f} [%+.3f, %+.3f]" % W.interval(bs[np.isfinite(bs)]), f"{m.sum()} of {e.sum()} early days of {len(set(unit[e][m]))} voyages, {int((near.sum(0) > 0).sum())} late days")

    show("4 Census voyages only", [d for d in p if d["coml"]])
    show("4 without voyages with strikes on under 10% of days with whales", [d for d in p if d["share"] >= .1])
    more = [d for d in W.lags(W.load(root, ("Sperm", "Whale"))[0], base=days) if not d["only"]]
    q = W.arms(more)
    show("5 days with unnamed whales added", q)
    k = {(d["v"], d["t"]) for d in p}
    for arm in (1, 0):
        r = [d for d in q if d["early"] == arm]
        print(f"   {'early' if arm else 'late'}: {sum((d['v'], d['t']) not in k for d in r)} of {len(r)} days name no species")
    show("6 calendar years drawn", p, unit="year")
    low = []
    ev = [v for v, _ in collections.Counter(unit[e]).most_common()]
    for u, v in itertools.combinations(ev, 2):
        m = (unit != u) & (unit != v)
        low.append((W.fit(X[m], y[m])[1], u, v))
    low.sort()
    print("6 pairs of early voyages left out: b from %+.3f (without %s and %s) to %+.3f (without %s and %s)" % (*low[0], *low[-1]))
    show("6 without grounds first sighted in 1822", [d for d in p if (datetime.date(1599, 12, 31) + datetime.timedelta(int(d["first"]))).year != 1822])
    for name, a, b in (("early under 1 year", 1, 5), ("early under 5 years", 5, 5), ("late from 10 years", 2.4, 10)):
        show("7 " + name, W.arms(clean, a, b))
    for km in (500, 2000):
        show(f"7 grounds of {km} km", W.arms([d for d in W.lags(days, km) if not d["only"]]))
    q = [dict(d, early=float(np.exp(-d["lag"] / 2.4))) for d in clean if d["lag"] < W.END]
    X7, y7, u7 = W.matrix(q), np.array([d["struck"] for d in q]), np.array([d["v"] for d in q])
    b = W.fit(X7, y7)
    print(f"7 exp(-lag/2.4) on {len(q)} days: b {b[1]:+.3f} [%+.3f, %+.3f]" % W.interval(W.boot(X7, y7, u7, 5000, rng, b)[0]))
    q = [dict(d, yr=(d["year"] - 1840) / 10) for d in p]
    b = show("8 calendar year held fixed", q, extra=("yr",))
    lag, yr = np.array([d["lag"] for d in q]), np.array([d["year"] for d in q])
    print(f"   year term {b[-1]:+.3f} per 10 years; correlation of year with lag {np.corrcoef(lag, yr)[0, 1]:.2f}, with the early flag {np.corrcoef(e, yr)[0, 1]:.2f}")

if part == "after":
    p = W.arms(clean)
    e, y, unit = np.array([d["early"] for d in p]) > 0, np.array([d["struck"] for d in p]), np.array([d["v"] for d in p])
    print("added: the same ship early and late (days, struck a day)")
    a = b = 0
    for v in sorted(set(unit[e]) & set(unit[~e])):
        i, j = e & (unit == v), ~e & (unit == v)
        print(f"   {v}: early {i.sum()}, {y[i].mean():.2f}; late {j.sum()}, {y[j].mean():.2f}")
        a, b = a + y[i].sum(), b + i.sum() * (y[i].sum() + y[j].sum()) / (i.sum() + j.sum())
    print(f"   struck early {a:.0f}, expected {b:.1f} if each ship had one rate")
    print("added: struck a day by lag, sightings-only voyages left out, voyages drawn 5,000 times")
    for lo, hi in ((0, 1), (1, 2.4), (2.4, 5), (5, 8), (8, 11), (11, 16), (16, 26)):
        q = [d for d in clean if lo <= d["lag"] < hi]
        g = collections.defaultdict(lambda: [0, 0])
        for d in q:
            g[d["v"]][0] += d["struck"]
            g[d["v"]][1] += 1
        g = np.array(list(g.values()))
        k = rng.integers(len(g), size=(5000, len(g)))
        print(f"   {lo} to {hi} years: {len(q)} days, {len(g)} voyages, {g[:, 0].sum() / g[:, 1].sum():.2f} [%.2f, %.2f]" % W.interval(g[k, 0].sum(1) / g[k, 1].sum(1)))
    print("added: early under 2.4 years against 2.4 to 5, and 2.4 to 5 against 5 to 26")
    show("   0 to 2.4 against 2.4 to 5", [dict(d, early=float(d["lag"] < 2.4)) for d in clean if d["lag"] < 5])
    show("   2.4 to 5 against 5 to 26", [dict(d, early=float(d["lag"] < 5)) for d in clean if 2.4 <= d["lag"] < 26])
    print("added: encounters by species and compilation, share with a strike")
    n = collections.Counter()
    meets, hits = W.load(root)[2:]
    for r in W.rows(root):
        if r["Enc"] != "NoEnc":
            v = r["VIDYearSSeq"].split(":")[0]
            kind = "sightings-only" if meets[v] >= 10 and hits[v] == 0 else r["Source"]
            n[kind, r["Species"], r["Enc"]] += 1
    for kind in ("sightings-only", "Maury", "CoML"):
        print("  ", kind, ", ".join(f"{s} {n[kind, s, 'Strike']}/{n[kind, s, 'Strike'] + n[kind, s, 'Sight']}" for s in ("Sperm", "Right", "Bowhead", "Whale")))
    share = sorted(hits[v] / meets[v] for v in meets if meets[v] >= 10)
    print("   voyages with 10 or more encounters:", len(share), "| share with a strike 0 in", sum(s == 0 for s in share), "| next smallest", ", ".join(f"{s:.3f}" for s in [s for s in share if s > 0][:5]))
    print("added: the calendar years of the sightings-only days, share of the paper's days")
    c, o = collections.Counter(), collections.Counter()
    for d in days:
        c[d["year"] // 5 * 5] += 1
        o[d["year"] // 5 * 5] += d["only"]
    print("  ", ", ".join(f"{k}: {o[k]}/{c[k]}" for k in sorted(c)))
