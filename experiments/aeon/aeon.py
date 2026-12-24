"""Do two findings from the ADEON recorders hold at the recorders of AEON, 2020 to 2024? plan.md

    python3 aeon.py index wil/aeon_wil_amar371 WORK      list of files. Then scan.py screen, far.py pick, scan.py detect and far.py track of ../adeon as before
    python3 aeon.py score tracks.csv.gz pace.csv            tracks.csv.gz from far.py write, pace.csv from pace.py table

Whales, bearings, drifts and paces come from the programs of ../adeon without a change. New here: a station-day counts by its number of pairs up to five in the
score of pace, as in the test off California, and whole weeks are drawn for every interval, because whales may stay for days."""
import csv
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
import far as F
import pace as P

FULL, REPS = 5, 4000
WEEKS = 10                                             # with fewer weeks no verdict


def index(deployment, work):
    import scan

    out, token = [], None
    while True:
        q = dict(prefix=f"aeon/audio/{deployment.split('/')[0]}/{deployment.split('/')[1]}.1-2-3-4.16000/audio/", maxResults=1000, fields="nextPageToken,items(name,size)")
        if token:
            q["pageToken"] = token
        with scan.urllib.request.urlopen(scan.API + "?" + scan.urllib.parse.urlencode(q), timeout=60) as f:
            r = json.load(f)
        out += [[x["name"], int(x["size"])] for x in r.get("items", []) if int(x["size"]) > 5e6]
        token = r.get("nextPageToken")
        if not token:
            break
    work.mkdir(parents=True)
    (work / "index.json").write_text(json.dumps(dict(deployment=deployment + ".1-2-3-4.16", files=sorted(out))))
    print(len(out), "files")


def weeks(day):
    return np.array([(date.fromisoformat(f"{d[-8:-4]}-{d[-4:-2]}-{d[-2:]}") - date(2017, 1, 2)).days // 7 for d in day])


def interval(day, N, M, seed=0):
    """N and M per station-day. Whole weeks are drawn"""
    u, i = np.unique(weeks(day), return_inverse=True)
    N, M = np.bincount(i, N), np.bincount(i, M)
    k = np.random.default_rng(seed).integers(0, len(u), (REPS, len(u)))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.nanpercentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5]), len(u)


def verdict(s, c, w, chance):
    p = (1 + (chance >= s).sum()) / (len(chance) + 1) if chance is not None else np.nan
    if chance is not None:
        print(f"    {'whales of other days':44s} {chance.mean():+.2f}  95% below {np.percentile(chance, 95):+.2f}, p {p:.4f}")
    print(f"    -> {'no verdict' if w < WEEKS else 'HELD' if c[0] > 0 and not p > 0.025 else 'not confirmed'}")


def line(name, s, c, pairs, days, w):
    print(f"  {name:46s} {s:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {pairs} pairs, {days} station-days, {w} weeks")


# ------------------------------------------------------------------ course


def course(files):
    day, x = F.pairs(files)
    if len(day) < 3:
        return print(f"  course: {len(day)} pairs")

    def one(name, c, a, b, day):
        n, m = c * a * b, abs(c * a * b)
        u, i = np.unique(day, return_inverse=True)
        c, w = interval(u, np.bincount(i, n), np.bincount(i, m))
        line(name, n.sum() / m.sum(), c, len(n), len(u), w)
        return n.sum() / m.sum(), c, w

    c, a, b, x1, x2 = x.T
    s, q, w = one("1. shared course", c, a, b, day)
    verdict(s, q, w, F.strangers(files))
    one("    drifts alone, no angle", np.ones(len(a)), a, b, day)
    for name, k in (("same side", c > 0), ("opposite sides", c < 0)):
        if k.sum() > 2:
            one("    " + name, c[k], a[k], b[k], day[k])
    u, n = np.unique(day, return_counts=True)
    k = ~np.isin(day, u[np.argsort(-n)][:2])
    one("    without the two fullest days", c[k], a[k], b[k], day[k])


# ------------------------------------------------------------------ pace


def terms(day, a, b):
    u, i = np.unique(day, return_inverse=True)
    n = np.bincount(i)
    w = np.minimum(n, FULL) / n
    return u, w * np.bincount(i, a * b), w * np.bincount(i, (a * a + b * b) / 2)


def alike(name, d, z, p):
    if len(p) < 3:
        return print(f"  {name}: {len(p)} pairs")
    u, N, M = terms(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
    c, w = interval(u, N, M)
    line(name, N.sum() / M.sum(), c, len(p), len(u), w)
    return N.sum() / M.sum(), c, w


def strangers(d, z, p, reps=2000, seed=0):
    """One whale of every pair is replaced by a whale with company at the same recorder, at least three days before or after"""
    rng = np.random.default_rng(seed)
    pool = [np.flatnonzero((d["season"] == d["season"][i]) & (abs(d["hour"] - d["hour"][i]) >= P.AWAY) & np.isfinite(z)) for i, _ in p]
    keep = np.array([len(m) > 0 for m in pool])
    q, pool, out = p[keep], [m for m in pool if len(m)], np.zeros(reps)
    for r in range(reps):
        a, b = z[q[np.arange(len(q)), rng.integers(2, size=len(q))]], z[[m[rng.integers(len(m))] for m in pool]]
        _, N, M = terms(d["station_day"][q[:, 0]], a, b)
        out[r] = N.sum() / M.sum()
    return out


def without(d, p, *columns):
    """Take straight lines in the columns out of the logarithm of pace, for whales with company, every station-day weighing the same"""
    y, k = np.log(d["pace"]), np.unique(p)
    i = np.unique(d["station_day"][k], return_inverse=True)[1]
    r = np.sqrt(1 / np.bincount(i)[i])[:, None]
    X = np.c_[np.ones(len(k)), np.array([c[k] - c[k].mean() for c in columns]).T]
    out = y.copy()
    out[k] = y[k] - X @ np.linalg.lstsq(X * r, y[k] * r[:, 0], rcond=None)[0]
    return P.centred(d, p, out)


def ahead(d, p):
    """Pace in the second half of a recording from the own pace and the neighbours' in the first half. Weights frozen on ADEON"""
    early, late, near = np.log(d["early"]), np.log(d["late"]), {}
    for i, j in p:
        near.setdefault(i, []).append(j)
        near.setdefault(j, []).append(i)
    mean = np.log(d["pace"]) - P.centred(d, p, cut=9)
    k = [i for i, js in sorted(near.items()) if np.isfinite(late[i] + early[i]) and np.isfinite(early[js]).any()]
    if len(k) < 10:
        return print(f"  3. forecast: {len(k)} whales")
    x = np.clip([(late[i] - mean[i], early[i] - mean[i], np.nanmean(early[near[i]]) - mean[i]) for i in k], -P.CUT, P.CUT)
    u, i = np.unique(d["station_day"][k], return_inverse=True)
    n = np.bincount(i)
    w = (np.minimum(n, FULL) / n)[i]
    for name, a, b in (("3. forecast: neighbours beyond the own pace", x[:, 0] - P.OWN * x[:, 1], x[:, 0] - x[:, 1:] @ np.array(P.BOTH)),
                       ("    neighbours alone against the middle", x[:, 0], x[:, 0] - P.ALONE * x[:, 2])):
        e0, e1 = np.bincount(i, w * a * a), np.bincount(i, w * b * b)
        c, v = interval(u, e0 - e1, e0)
        print(f"  {name:46s} {1 - e1.sum() / e0.sum():+.1%} squared error less  95% [{c[0]:+.1%}, {c[1]:+.1%}]  {len(k)} whales, {len(u)} station-days, {v} weeks")
        if name[0] == "3":
            verdict(1 - e1.sum() / e0.sum(), c, v, None)


def pace(d):
    p = P.pairs(d)
    if len(p) < 3:
        return print(f"  pace: {len(p)} pairs")
    z = P.centred(d, p)
    count = np.log([(d["recording"] == r).sum() for r in d["recording"]])
    y = without(d, p, count)
    s, c, w = alike("2. shared pace, number of whales taken out", d, y, p)
    verdict(s, c, w, strangers(d, y, p))
    alike("    as it is", d, z, p)
    alike("    number, noise, loudness, clock taken out", d, without(d, p, count, d["noise"], d["snr"], np.sin(np.pi * d["hour"] / 12), np.cos(np.pi * d["hour"] / 12)), p)
    q = p[(d["pace"][p] > 0.45).all(1)]
    alike("    both slower than 0.45 s", d, P.centred(d, q), q)
    gap = abs(P.turn(d["bearing"][p[:, 0]] - d["bearing"][p[:, 1]]))
    alike("    12 to 45 degrees apart", d, z, p[gap < 45])
    alike("    45 to 180 degrees apart", d, z, p[gap >= 45])
    ahead(d, p)


if __name__ == "__main__":
    if sys.argv[1] == "index":
        index(sys.argv[2], Path(sys.argv[3]))
    else:
        found, d = F.read(sys.argv[2]), P.read([sys.argv[3]])
        for site in sorted({k[1][:-8] for k in found[0]}):
            files = [{k: v for k, v in f.items() if k[1][:-8] == site} for f in found]
            print(f"{site}: {len(files[0])} recordings with whales, {sum(len(v) > 1 for v in files[0].values())} with two or more, {len({k[1] for k in files[0]})} station-days")
            course(files[0])
            print("    vertical wrong by 10 degrees, six ways:", " ".join(f"{F.agree(day, *x[:, :3].T, 10)[0]:+.2f}" for day, x in map(F.pairs, files[1:]) if len(day)))
            m = np.array([x[:-8] == site for x in d["station_day"]])
            pace({k: v[m] for k, v in d.items()})
