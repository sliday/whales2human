"""Run from any directory with Python 3.10+ and NumPy."""
import csv
import hashlib
import json
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
DIGESTS = {
    "pairs.jsonl": "40291ddf2435fb0deb6cd982533eb6c6e04b085472b2b05023b17beb770ad8ad",
    "files.tsv": "51cac0dc1eca96630f1591bfdef06734afa3d212b8edb18cfad83a09ea093a9c",
    "rows.tsv": "64e4ab54b1e15321beb09bafaac98eb31c43d50d24ae560570d492efa832d852",
}


def source(suffix):
    path = HERE.parent / ("california-rate-coupling-" + suffix)
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != DIGESTS[suffix]:
        raise ValueError(f"Check {path.name} against 4ba6d7d26")
    return data.decode().splitlines()


def history(clicks, t):
    i, j, k = (bisect_left(clicks, s) for s in (t-12, t-6, t))
    return j-i, k-j


def past(a, b, noise, t):
    return (*history(a, t), *history(b, t),
            median(noise[t-12:t-6]), median(noise[t-6:t]))


def collect():
    files = list(csv.DictReader(source("files.tsv"), delimiter="\t"))
    pairs = list(map(json.loads, source("pairs.jsonl")))
    assert Counter(p["file"] for p in pairs) == Counter(
        {f["file"]: int(f["ordered_pairs"]) for f in files if int(f["ordered_pairs"])})
    cols = ("cA_e", "cA_l", "cB_e", "cB_l", "cB_p")
    ref = {(r["file"], r["pair_id"], int(float(r["t0"]))):
           tuple(int(r[c]) for c in cols)
           for r in csv.DictReader(source("rows.tsv"), delimiter="\t")}
    rows = defaultdict(list)
    mature = defaultdict(list)
    replay = {}
    total = active = 0
    tracks = {}
    for p in pairs:
        a, b, noise = p["tA"], p["tB"], p["noise_db"]
        name, pair = p["file"], p["pair_id"]
        for role, times in zip(pair.split("->"), (a, b)):
            assert tracks.setdefault((name, role), times) == sorted(times)
        for t in range(12, int(p["dur_s"]-13)+1, 2):
            total += 1
            h = past(a, b, noise, t)
            assert h == past([x for x in a if x < t], [x for x in b if x < t],
                             noise[:t], t)
            ae, al, be, bl, ne, nl = h
            if min(ae+al, be+bl) < 2:
                continue
            active += 1
            post = bisect_left(b, t+7) - bisect_left(b, t+1)
            pre, nxt = median(noise[t-12:t]), noise[t+1:t+7]
            assert len(nxt) == 6
            keep = max(nxt)-pre <= 6 and abs(median(nxt)-pre) <= 4
            if keep:
                replay[name, pair, t] = ae, al, be, bl, post
            key = p["date"], name, pair.split("->")[1], t
            row = (ae, al, be, bl, post, ne, nl, keep)
            rows[key].append(row)
            histories = (v[:bisect_left(v, t)] for v in (a, b))
            if all(len(v) >= 15 and v[-1]-v[0] >= 30 for v in histories):
                mature[key].append(row)
    print("files, paired files, tracks, ordered pairs, grid, active, noise retained",
          len(files), len({p["file"] for p in pairs}), len(tracks), len(pairs),
          total, active, len(replay))
    print("published, missing, extra, changed counts", len(ref), len(ref.keys()-replay.keys()),
          len(replay.keys()-ref.keys()), sum(ref[k] != replay[k] for k in ref.keys() & replay.keys()))
    return rows, mature


def design(rows):
    keys = sorted(rows)
    matrix = []
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        values = rows[key]
        groups[key[:-1]].append(i)
        assert len({v[2:] for v in values}) == 1
        _, _, be, bl, bp, ne, nl, _ = values[0]
        e, l, post = np.log((np.array([be, bl, bp])+.5)/6)
        a = np.log((np.array([v[:2] for v in values])+.5)/6)
        matrix.append([1, e, l, abs(l-e), ne, nl, np.log(len(a)), *a.mean(axis=0),
                       abs(a[:, 1]-a[:, 0]).mean(), abs(post-l)])
    m = np.array(matrix)
    shift = m[:, -2].copy()
    for ix in groups.values():
        shift[ix] = np.roll(shift[ix], len(ix)//2)
    return keys, m[:, :-2], m[:, -2], shift, m[:, -1]


def score(rows, verbose):
    keys, base, cue, shifted, y = design(rows)
    dates = np.array([k[0] for k in keys])
    counts = Counter(dates)
    w = np.array([counts[d]**-.5 for d in dates])
    pred = np.zeros((len(keys), 3))
    for year in ("2016", "2018"):
        test = np.char.startswith(dates, year)
        train = ~test
        assert len(set(dates[test])) >= 2
        for j, x in enumerate((base, np.c_[base, cue], np.c_[base, shifted])):
            beta = np.linalg.lstsq(x[train]*w[train, None], y[train]*w[train], rcond=None)[0]
            pred[test, j] = x[test] @ beta
            if j == 1:
                print("test", year, "slope", round(float(beta[-1]), 7))
    loss = (pred-y[:, None])**2
    days = sorted(counts)
    means = np.array([loss[dates == d].mean(axis=0) for d in days])
    print("date rows screened-out baseline augmented rotated gain")
    for d, (b, a, r) in zip(days, means):
        print(d, counts[d], sum(not rows[k][0][-1] for k in keys if k[0] == d),
              f"{b:.7f} {a:.7f} {r:.7f} {b-a:+.7f}")
    for label in ("2016", "2018", ""):
        b, a, r = means[[d.startswith(label) for d in days]].mean(axis=0)
        print(label or "all", f"{b:.8f} {a:.8f} {r:.8f} gains {b-a:+.8f} {b-r:+.8f}")
    g = means[:, 0] - means[:, 1]
    omit = (g.sum()-g)/(len(g)-1)
    print("omit range", f"{omit.min():+.8f} {omit.max():+.8f}")
    if verbose:
        print("worst augmented minus baseline squared error by test year")
        for year in ("2016", "2018"):
            i = max((i for i, d in enumerate(dates) if d.startswith(year)),
                    key=lambda i: loss[i, 1]-loss[i, 0])
            print(*keys[i], "cue,target,base,aug", *map(lambda z: f"{z:.5f}",
                                                        (cue[i], y[i], *pred[i, :2])))


if __name__ == "__main__":
    data, mature = collect()
    kept = {k: v for k, v in data.items() if v[0][-1]}
    print("recipient times, retained", len(data), len(kept))
    score(data, True)
    print("retrospective noise filter")
    score(kept, False)
    print("supplement: minimum prior track support, pairs and recipient times",
          sum(map(len, mature.values())), len(mature))
    score(mature, False)
