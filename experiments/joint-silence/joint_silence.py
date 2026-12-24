"""When one hunting whale falls silent, does another one fall silent soon after? See plan.md.

    python3 joint_silence.py count DATA SITE [SITE ...]    numbers and power. Real ends are never compared
    python3 joint_silence.py score DATA SITE [SITE ...]    the planned score and the planned side checks

DATA: folder with whales-SITE.csv, pairs-SITE.csv and inputs.csv of #2560."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

import numpy as np

NEAR, SHARED, APART = 300.0, 300.0, 0.08      # s between two ends, s heard at once, distance in sine
EDGE, AFTER, SAME = 60.0, 600.0, 0.05         # s from the start of a file, s of recording after an end, sine of a resumed track
REPEAT, TWIN = 0.2, 0.25                      # echo limits of #2560
DEALS, DRAWS = 4000, 4000


def start(name):
    return datetime.strptime(name, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp()


def load(data, sites, clean=True):
    """per file: day, first, last, sine of the tracks that qualify. And why the others do not"""
    begin = defaultdict(list)
    for q in csv.DictReader(open(f"{data}/inputs.csv")):
        folder, name = q["file"].rsplit("/", 1)
        begin[folder.split("_ngomexpam_")[1].split("/")[0]].append(start(name[5:-5]))
    begin = {k: np.sort(v) for k, v in begin.items()}
    out, why = [], Counter()
    for s in sites:
        key = {"canyon2018": "shru_2018_canyon", "rest2018": "shru_2018_canyon", "canyon2019": "shru_2019_canyon", "slope2019": "shru_2019_slope"}[s]
        files, echo = defaultdict(list), set()
        W = {q["whale"]: (float(q["first"]), float(q["last"]), float(q["sine"]), q["file"]) for q in csv.DictReader(open(f"{data}/whales-{s}.csv"))}
        for q in csv.DictReader(open(f"{data}/pairs-{s}.csv")):
            if float(q["repeats"]) > REPEAT or float(q["twin"]) > TWIN:          # one whale and its echo: the shorter track goes
                echo.add(min((q["whale"], q["other"]), key=lambda k: (W[k][1] - W[k][0], -int(k))))
        for k, w in W.items():
            files[w[3]].append((k, *w[:3]))
        for f, T in sorted(files.items()):
            a = start(f)
            later = begin[key][begin[key] > a + 1]
            end = min(later[0] if len(later) else 1e18, a + 13740)
            keep = []
            for k, x, y, z in T:
                why["tracks"] += 1
                if k in echo:
                    why["echo"] += 1
                elif x < a + EDGE:
                    why["already clicking when the file begins"] += 1
                elif y > end - AFTER:
                    why["less than ten minutes of file after the end"] += 1
                elif clean and any(y < u <= y + AFTER and abs(v - z) < SAME for m, u, _, v in T if m != k and m not in echo):
                    why["another track begins at that angle within ten minutes"] += 1
                else:
                    why["kept"] += 1
                    keep.append((x, y, z))
            if len(keep) > 1:
                x, y, z = np.array(sorted(keep)).T
                out.append((datetime.fromtimestamp(a, timezone.utc).strftime("%Y%m%d"), x, y, z))
    return out, why


def pairs(x, y, z, near=NEAR, apart=APART, band=None):
    """y: ends, one row for each deal. Pairs heard at once, and those of them whose ends lie near each other"""
    i, j = np.triu_indices(len(x), 1)
    m = abs(z[i] - z[j]) >= apart
    if band:
        m &= (abs(x[i] - x[j]) >= band[0]) & (abs(x[i] - x[j]) < band[1])
    i, j = i[m], j[m]
    a, b = y[:, i], y[:, j]
    ok = np.minimum(a, b) - np.maximum(x[i], x[j]) >= SHARED
    return ok.sum(1), (ok & (abs(a - b) <= near)).sum(1)


def deal(x, y, n, rng):
    """the lengths of the hunts of one file, dealt anew over their beginnings"""
    d = np.repeat((y - x)[None], n, 0)
    return x + rng.permuted(d, axis=1)


def tables(F, ends, seed=1, deals=DEALS, **k):
    """days, then pairs and near pairs by day: as they are (ends) and dealt"""
    rng = np.random.default_rng(seed)
    days = sorted({f[0] for f in F})
    O, D = np.zeros((len(days), 2)), np.zeros((len(days), 2, deals))
    for (day, x, y, z), e in zip(F, ends):
        q = days.index(day)
        O[q] += np.array(pairs(x, e[None], z, **k))[:, 0]
        D[q] += pairs(x, deal(x, e, deals, rng), z, **k)
    return days, O, D


def result(O, D, draws=DRAWS):
    """near pairs in 100 beyond dealt hunts, 95% over days, p of the deals, pairs, near pairs, near pairs expected, days"""
    m = O[:, 0] + D[:, 0].mean(1) > 0
    O, D = O[m], D[m]
    E = D.mean(2)
    share = lambda v: v[..., 1] / np.maximum(v[..., 0], 1e-9)
    e = 100 * (share(O.sum(0)) - share(E.sum(0)))
    n = len(O)
    c = np.random.default_rng(0).multinomial(n, np.ones(n) / n, size=draws).astype(float)
    lo, hi = np.percentile(100 * (share(c @ O) - share(c @ E)), [2.5, 97.5])
    s = share(D.sum(0).T)
    p = (1 + (s >= share(O.sum(0)) - 1e-12).sum()) / (1 + len(s))
    return e, lo, hi, p, int(O[:, 0].sum()), int(O[:, 1].sum()), O[:, 0].sum() * share(E.sum(0)), int((O[:, 0] > 0).sum())


def plant(F, follow, rng):
    """dealt hunts in which some whales, still clicking when another one stops, stop within three minutes of it"""
    out = []
    for _, x, y, z in F:
        e = deal(x, y, 1, rng)[0]
        for i in np.argsort(e):
            for j in range(len(x)):
                if e[j] > e[i] and e[i] - max(x[i], x[j]) >= SHARED and abs(z[i] - z[j]) >= APART and rng.random() < follow:
                    e[j] = min(e[j], e[i] + rng.uniform(0, 180))
        out.append(e)
    return out


def text(r):
    return f"{r[0]:+.1f} in 100 ({r[1]:+.1f} to {r[2]:+.1f}), p {r[3]:.3f}, near ends {r[5]} of {r[4]} pairs, {r[6]:.1f} expected, {r[7]} days"


def count(F, why):
    print(dict(why))
    rng = np.random.default_rng(5)
    print(f"{sum(len(f[1]) for f in F)} tracks in {len(F)} files with two or more, {len({f[0] for f in F})} days")
    _, _, D = tables(F, [f[2] for f in F], deals=500)
    d = D.mean(2)
    print(f"dealt hunts: {d[:, 0].sum():.0f} pairs, {d[:, 1].sum():.1f} with near ends, the heaviest day has {d[:, 0].max() / d[:, 0].sum():.0%} of the pairs")
    for follow in (0.0, 0.05, 0.1, 0.2, 0.3):
        R = np.array([result(*tables(F, plant(F, follow, rng), seed=k, deals=400)[1:], draws=400)[:4] for k in range(100)])
        print(f"{follow:.0%} follow: together {np.mean((R[:, 3] <= .05) & (R[:, 1] > 0)):.0%}, upper end below 10 in 100 {np.mean(R[:, 2] < 10):.0%}, middle {np.median(R[:, 0]):+.1f}, width {np.median(R[:, 2] - R[:, 1]):.1f}")


def score(F, data, sites):
    ends = [f[2] for f in F]
    days, O, D = tables(F, ends)
    print("planned:", text(result(O, D)))
    h = O[:, 0].argmax()
    print(f"without the day with most pairs ({days[h]}):", text(result(np.delete(O, h, 0), np.delete(D, h, 0))))
    for name, k in (("ends within 2 minutes", dict(near=120.0)), ("ends within 10 minutes", dict(near=600.0)), ("begun under 3 minutes apart", dict(band=(0, 180))), ("begun 3 to 15 minutes apart", dict(band=(180, 900))), ("begun 15 minutes apart or more", dict(band=(900, 1e9))), ("angles 0.2 apart or more", dict(apart=0.2))):
        print(name + ":", text(result(*tables(F, ends, **k)[1:])))
    G, _ = load(data, sites, clean=False)
    print("resumed tracks left in:", text(result(*tables(G, [f[2] for f in G])[1:])))
    print("day, pairs, near ends, expected")
    for d, o, e in zip(days, O, D.mean(2)):
        if o[0]:
            print(f"  {d} {o[0]:.0f} {o[1]:.0f} {o[0] * e[1] / max(e[0], 1e-9):.1f}")


if __name__ == "__main__":
    mode, data, sites = sys.argv[1], sys.argv[2], sys.argv[3:]
    F, why = load(data, sites)
    count(F, why) if mode == "count" else score(F, data, sites)
