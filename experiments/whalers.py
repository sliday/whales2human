"""Program of whalers-plan.md. python experiments/whalers.py INPUTS counts | control WORLD | score"""
import collections
import csv
import datetime
import hashlib
import pathlib
import re
import sys
import zipfile
from xml.etree import ElementTree

import numpy as np

HERE = pathlib.Path(__file__).parent
B_FULL, B_HALF = .75, .37
EARLY, LATE, END = 2.4, 5, 26


def checked(root, name, listing="whalers.sha256"):
    want = {n: h for h, n in (line.split() for line in (HERE / listing).read_text().splitlines())}
    path = pathlib.Path(root) / name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != want.get(name):
        sys.exit(f"refused, missing or not the listed version: {name}")
    return path


def rows(root):
    """Sheet 1 of the workbook as dictionaries, standard library only."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(checked(root, "W21/si_002.xlsx")) as z:
        shared = ["".join(t.text or "" for t in s.iter(ns + "t")) for s in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).findall(ns + "si")]
        head, out = None, []
        for _, el in ElementTree.iterparse(z.open("xl/worksheets/sheet1.xml")):
            if el.tag != ns + "row":
                continue
            r = {}
            for c in el.findall(ns + "c"):
                v = c.find(ns + "v")
                if v is not None:
                    r[re.match("[A-Z]+", c.get("r")).group()] = shared[int(v.text)] if c.get("t") == "s" else v.text
            el.clear()
            if head is None:
                head = r
            else:
                out.append({head[k]: v for k, v in r.items() if k in head})
    return out


def num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return 0.
    return x if x == x else 0.


def load(root, species=("Sperm",)):
    """Rules 1 to 7: one record per kept sighting day, lags not yet attached; also the number of kept voyage-days."""
    every = collections.defaultdict(list)
    meets, hits = collections.Counter(), collections.Counter()
    for r in rows(root):
        every[r["VIDYearSSeq"]].append(r)
        v = r["VIDYearSSeq"].split(":")[0]
        meets[v] += r["Enc"] != "NoEnc"
        hits[v] += r["Enc"] == "Strike"
    kept, days = 0, []
    for key, rr in every.items():
        rr.sort(key=lambda r: float(r["Jul"]))
        j = [float(r["Jul"]) for r in rr]
        group = collections.defaultdict(list)
        for r, t in zip(rr, j):
            group[t].append(r)
        have = set(j)
        for t, g in group.items():
            first = g[0]
            if first["Activity"] != "Unspecified" or (len(g) == 1 and t - 1 not in have and t + 1 not in have):
                continue
            kept += 1
            s = [r for r in g if r["Species"] in species]
            lat = float(first["Lat"])
            if s and 10 < lat < 50:
                v = key.split(":")[0]
                days.append(dict(v=v, lat=lat, lon=(360 - float(first["Lon"])) % 360, t=t, year=int(float(first["Year"])), doy=(float(first["Month"]) - 1) * 30.4 + float(first["Day"]),
                                 coml=float(first["Source"] == "CoML"), struck=sum(num(r["NStruck"]) for r in s), tried=sum(num(r["NTried"]) for r in s),
                                 only=meets[v] >= 10 and hits[v] == 0, share=hits[v] / max(meets[v], 1)))
    return days, kept, meets, hits


def lags(days, km=1000, base=None):
    """Years since the earliest sperm sighting within km, among base (default: the same days)."""
    base = days if base is None else base
    la, lo, t = (np.array([d[k] for d in base]) for k in ("lat", "lon", "t"))
    la, lo = np.radians(la), np.radians(lo)
    out = []
    for d in days:
        a, o = np.radians(d["lat"]), np.radians(d["lon"])
        h = np.sin((la - a) / 2) ** 2 + np.cos(a) * np.cos(la) * np.sin((lo - o) / 2) ** 2
        near = np.degrees(2 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))) * 60 * 1.852 < km
        first = min(t[near].min(), d["t"])
        out.append(dict(d, first=first, lag=(d["t"] - first) / 365.25))
    return out


def arms(days, early=EARLY, late=LATE):
    return [dict(d, early=float(d["lag"] < early)) for d in days if d["lag"] < early or late <= d["lag"] < END]


def matrix(days, extra=()):
    c = {k: np.array([d[k] for d in days], float) for k in ("early", "lat", "lon", "doy", "coml", *extra)}
    y, x, w = (c["lat"] - 30) / 10, (c["lon"] - 190) / 10, 2 * np.pi * c["doy"] / 365.25
    X = np.column_stack([np.ones(len(days)), c["early"], y, y * y, x, x * x, np.sin(w), np.cos(w), c["coml"], *(c[k] for k in extra)])
    return X[:, [0, 1, *(i for i in range(2, X.shape[1]) if np.ptp(X[:, i]) > 0)]]


def fit(X, y, w=None, start=None):
    """Poisson regression with log link by Newton steps; w are whole-number weights."""
    w = np.ones(len(y)) if w is None else w
    b = np.zeros(X.shape[1]) if start is None else start.copy()
    if start is None:
        b[0] = np.log(max((w @ y) / w.sum(), 1e-6))
    for _ in range(60):
        mu = w * np.exp(np.clip(X @ b, -20, 5))
        step = np.linalg.solve(X.T @ (X * mu[:, None]) + 1e-8 * np.eye(len(b)), X.T @ (w * y - mu))
        big = np.abs(step).max()
        b += step / max(1, big / 2)
        if big < 1e-7:
            break
    return b


def boot(X, y, unit, draws, rng, start):
    """Estimates with units drawn with replacement; draws without an early day are skipped and counted."""
    names, at = np.unique(unit, return_inverse=True)
    early = np.bincount(at, X[:, 1]) > 0
    out, skipped = [], 0
    for _ in range(draws):
        n = np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))
        if not n[early].any():
            skipped += 1
            continue
        w = n[at].astype(float)
        keep = w > 0
        out.append(fit(X[keep], y[keep], w[keep], start)[1])
    return np.array(out), skipped


def interval(b):
    return tuple(float(v) for v in np.quantile(b, [.025, .975]))


def verdict(b, lo, hi, loo):
    if b >= B_HALF and lo > 0:
        return "the decline holds" if min(loo) > 0 else "undetermined: hangs on one voyage"
    if hi < B_FULL and lo <= 0:
        return "not at the published size"
    return "undetermined: a smaller decline" if lo > 0 else "undetermined: too wide"


def primary(root):
    days = lags(load(root)[0])
    return arms([d for d in days if not d["only"]])


def counts(root):
    days, kept, meets, hits = load(root)
    only = [v for v in meets if meets[v] >= 10 and hits[v] == 0]
    print("voyages", len(meets), "| kept voyage-days", kept, "| sperm sighting days 10 to 50 N", len(days), "of", len({d["v"] for d in days}), "voyages")
    print("sightings-only voyages", len(only), "| their encounters", min(meets[v] for v in only), "to", max(meets[v] for v in only), "| other voyages without a strike", sum(hits[v] == 0 for v in meets) - len(only))
    days = lags(days)
    for name, dd in (("all", days), ("without sightings-only", [d for d in days if not d["only"]])):
        for arm, f in (("early", lambda g: g < EARLY), ("between", lambda g: EARLY <= g < LATE), ("late", lambda g: LATE <= g < END), ("later", lambda g: g >= END)):
            q = [d for d in dd if f(d["lag"])]
            print(f"  {name}, {arm}: {len(q)} days, {len({d['v'] for d in q})} voyages")
    p = primary(root)
    e = [d for d in p if d["early"]]
    print("primary table", len(p), "days,", len({d["v"] for d in p}), "voyages, in both arms", len({d["v"] for d in e} & {d["v"] for d in p if not d["early"]}))
    print("early days per voyage", sorted(collections.Counter(d["v"] for d in e).values(), reverse=True), "| by year", dict(sorted(collections.Counter(d["year"] for d in e).items())))
    print("early days in regions first sighted in 1822:", sum((datetime.date(1599, 12, 31) + datetime.timedelta(int(d["first"]))).year == 1822 for d in e))
    X = matrix(p)
    left = X[:, 1] - X[:, [0, *range(2, X.shape[1])]] @ np.linalg.lstsq(X[:, [0, *range(2, X.shape[1])]], X[:, 1], rcond=None)[0]
    share = collections.Counter()
    for d, v in zip(p, left):
        share[d["v"]] += v * v / (left @ left)
    print("leverage, share of the early flag left after place, season and source, largest voyages:", ", ".join(f"{v} {s:.2f}" for v, s in share.most_common(6)))


WORLDS = {"none": 0, "published": B_FULL, "half": B_HALF, "place": 0, "artefact": 0, "artefact-rule7": 0, "lost": 0}


def control(root, world, tables=400, draws=300):
    p = primary(root)
    X, unit = matrix(p), np.array([d["v"] for d in p])
    names, at = np.unique(unit, return_inverse=True)
    early, rng, tell, out = X[:, 1] > 0, np.random.default_rng([20261223, list(WORLDS).index(world)]), collections.Counter(), []
    both = np.bincount(at, early) > 0
    size = np.bincount(at)
    for _ in range(tables):
        mean = .62 * np.exp(WORLDS[world] * X[:, 1]) * rng.gamma(1 / .09, .09, len(names))[at] * rng.gamma(2, .5, len(p))
        if world == "place":
            mean = mean * np.exp(.5 * X[:, 2])
        y, keep = rng.poisson(mean).astype(float), np.ones(len(p), bool)
        if world.startswith("artefact"):
            gone, n = [], 0
            for v in rng.permutation(np.flatnonzero(~both)):
                if n < .29 * (~early).sum():
                    gone.append(v)
                    n += size[v]
            y[np.isin(at, gone)] = 0
        if world == "lost":
            y[np.isin(at, np.flatnonzero(rng.random(len(names)) < .03))] = 0
        if world in ("artefact-rule7", "lost"):
            struck = np.bincount(at, y)
            keep = ~((struck == 0) & (size >= 10))[at]
        Xk, yk, uk = X[keep], y[keep], unit[keep]
        b = fit(Xk, yk)
        bs, _ = boot(Xk, yk, uk, draws, rng, b)
        lo, hi = interval(bs)
        loo = [fit(Xk[uk != v], yk[uk != v], start=b)[1] - 1.96 * bs.std() for v in np.unique(uk[Xk[:, 1] > 0])]
        tell[verdict(b[1], lo, hi, loo).split(":")[0]] += 1
        out.append((b[1], lo <= WORLDS[world] <= hi))
    out = np.array(out)
    print(f"{world} (b = {WORLDS[world]}): mean b {out[:, 0].mean():+.3f}, sd {out[:, 0].std():.3f}, interval covers {out[:, 1].mean():.3f}; " + ", ".join(f"{k} {100 * n / tables:.1f}%" for k, n in tell.most_common()))


def score(root, draws=20000):
    p = primary(root)
    X, y, unit = matrix(p), np.array([d["struck"] for d in p]), np.array([d["v"] for d in p])
    e, rng = X[:, 1] > 0, np.random.default_rng(20261223)
    print(f"struck per sighting day: early {y[e].mean():.3f} ({int(y[e].sum())} in {e.sum()} days), late {y[~e].mean():.3f} ({int(y[~e].sum())} in {(~e).sum()}), log ratio {np.log(y[e].mean() / y[~e].mean()):+.3f}")
    b = fit(X, y)
    bs, skipped = boot(X, y, unit, draws, rng, b)
    lo, hi = interval(bs)
    print(f"b {b[1]:+.4f} [{lo:+.4f}, {hi:+.4f}], ratio {np.exp(b[1]):.2f} [{np.exp(lo):.2f}, {np.exp(hi):.2f}], draws {len(bs)}, skipped {skipped}")
    loo = []
    for v, n in collections.Counter(unit[e]).most_common():
        m = unit != v
        c = fit(X[m], y[m])
        l, h = interval(boot(X[m], y[m], unit[m], 2000, rng, c)[0])
        loo.append(l)
        print(f"  without voyage {v} ({n} early days, {y[e & (unit == v)].mean():.2f} struck a day): b {c[1]:+.3f} [{l:+.3f}, {h:+.3f}]")
    print("verdict:", verdict(b[1], lo, hi, loo))


if __name__ == "__main__":
    dict(counts=counts, control=control, score=score)[sys.argv[2]](sys.argv[1], *sys.argv[3:])
