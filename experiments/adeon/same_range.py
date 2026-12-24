"""Is the shared depth only a matter of range? Asked for in review, written after the scores.

    python3 same_range.py                                     same-minute depths, from vertical-minutes.csv and heading-pairs.csv
    python3 same_range.py season                              the same for 2017-2018, from season-minutes.csv and season-pairs.csv
    python3 same_range.py first                               the same for the exploratory season 2018-2019, from first-minutes.csv and first-pairs.csv
    python3 same_range.py write-first tracks.pkl [...]        makes those two tables
    python3 same_range.py tracks.pkl [tracks.pkl ...]         the same from tracks, and the strict forecast with both ranges in it

Both whales of a pair are replaced by whales from two other days at the same range from the lander, within 10%. If depth goes with range,
for example because deep whales are heard further away, such strangers share a depth too."""
import sys

import numpy as np

import depth_checks
import vertical
import vertical_tables
from earlier import partial
from formation import DEPTH
from heading import line
from strict import swap


def strangers(files, near=0.10, least=5):
    """day, product of standardised depths of a real pair, mean product of strangers at the same two ranges"""
    scale, pool, pairs = vertical.standard(files), [], []
    for f in files:
        mean, sd = scale[f["station"]]
        z = [[(m[1] - mean) / sd for m in w] for w in f["minutes"]]
        far = [x["far"] for x in f["whales"]]
        pool += [(f["station"], f["day"], r, v) for w, r in zip(z, far) for v in w if np.isfinite(v)]
        pairs += [(f["station"], f["day"], far[i], far[j], a * b) for i, j in np.argwhere(np.triu(f["apart"]))
                  for a, b in zip(z[i], z[j]) if np.isfinite(a * b)]
    site, day, far, z = (np.array(c) for c in zip(*pool))
    out = []
    for s, d, ra, rb, real in pairs:
        a, b = ((site == s) & (day != d) & (abs(np.log(far / r)) < near) for r in (ra, rb))
        if min(a.sum(), b.sum()) < least:
            continue
        # mean over all couples, less the couples whose two members come from one day
        one = [(z[a & (day == q)].sum() * z[b & (day == q)].sum(), (a & (day == q)).sum() * (b & (day == q)).sum()) for q in set(day[a])]
        total, n = z[a].sum() * z[b].sum() - sum(o[0] for o in one), a.sum() * b.sum() - sum(o[1] for o in one)
        if n:
            out.append((d, real, total / n))
    return np.array([r[0] for r in out]), np.array([r[1:] for r in out], float), len(pairs)


def report(files):
    day, z, n = strangers(files)
    print(f"{len(z)} of {n} pair-minutes have strangers at the same range")
    top = max(sorted(set(day)), key=lambda d: (day == d).sum())
    heavy = "ble20200615" if "ble20200615" in day else top
    for name, m in (("all", np.ones(len(day), bool)), (f"without {heavy}", day != heavy)):
        for label, v in (("real pairs", z[:, 0]), ("strangers", z[:, 1]), ("real - strangers", z[:, 0] - z[:, 1])):
            line(f"{label}, {name}", day[m], v[m], np.ones(m.sum()))


def forecast(files):
    day, z = depth_checks.forecasts(files, True)
    far = []
    for n, t, b in z[:, :3]:
        f = files[int(n)]
        r = [depth_checks.range_before(x, t, True) for x in f["whales"]]
        last = [depth_checks.move(x, DEPTH[f["station"]], t - 60 - depth_checks.GAP, t - depth_checks.GAP, q)[0] if q else np.nan for x, q in zip(f["whales"], r)]
        near = [a for a in range(len(r)) if f["apart"][a, int(b)] and np.isfinite(last[a])]
        far.append((float(r[int(b)](t - 36.0)) / 1000, np.mean([float(r[a](t - 36.0)) for a in near]) / 1000))
    far, x, y, deep = np.array(far), z[:, 3:9], z[:, 10], z[:, 12] - z[:, 6]
    for name, own in (("as published", x), ("and both ranges", np.c_[x, far]), ("and their squares", np.c_[x, far, far ** 2])):
        partial(name, day, own, y, deep)
        swap(day, z[:, 0].astype(int), own, y, deep, lambda new: z[new, 12] - z[:, 6])


def write_first(files):
    vertical_tables.MINUTES = vertical_tables.HERE / "first-minutes.csv"
    vertical_tables.write(files)
    with open(vertical_tables.HERE / "first-pairs.csv", "w") as f:
        f.write("recording,whale_a,whale_b\n")
        for g in files:
            for i, j in np.argwhere(np.triu(g["apart"])):
                f.write(f"{g['name'].split('/')[-1]},{i},{j}\n")


if __name__ == "__main__":
    np.seterr(all="ignore")
    if sys.argv[1:2] == ["write-first"]:
        write_first(vertical.load(sys.argv[2:]))
    elif sys.argv[1:] in (["season"], ["first"]):
        vertical_tables.MINUTES, vertical_tables.PAIRS = (vertical_tables.HERE / f"{sys.argv[1]}-{x}.csv" for x in ("minutes", "pairs"))
        report(vertical_tables.load())
    elif sys.argv[1:]:
        tracks = vertical.load(sys.argv[1:])
        report(tracks)
        print("strict forecast, partial r of the neighbours' depth")
        forecast(tracks)
    else:
        report(vertical_tables.load())
