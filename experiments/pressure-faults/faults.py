"""Faults in the depth records of S06, by the rules of plan.md.

faults.py S06             lists every fault, writes faults.csv beside this file, runs the checks of the plan
In another program:       from faults import mend;  p = mend(p, fs)
Needs NumPy and SciPy. About half a minute.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
COLUMNS = ("tag start_s end_s bad_samples lowest_m highest_m on_whale acceleration field "
           "dives_before dives_after end_moves_s matters acceleration_missing pitch_missing").split()


def runs(mask):
    edge = np.flatnonzero(np.diff(np.r_[False, mask, False].astype(int)))
    return edge.reshape(-1, 2)


def bad(p, fs):
    missing = ~np.isfinite(p)
    q = np.where(missing, 0, p)
    out = missing | (q < -5) | (q > 2000)
    out |= np.abs(q - median_filter(q, int(5 * fs) | 1, mode="reflect")) > 5
    k = round(fs)
    fast = np.flatnonzero(np.abs(q[k:] - q[:-k]) > 10)
    cover = np.zeros(len(p) + 1, int)
    np.add.at(cover, fast, 1)
    np.add.at(cover, fast + k + 1, -1)
    return out | (np.cumsum(cover)[:-1] > 0)


def faults(p, fs):
    """First and last bad sample of every fault."""
    i = np.flatnonzero(bad(p, fs))
    if not len(i):
        return []
    cut = np.flatnonzero(np.diff(i) >= 10 * fs)
    return list(zip(i[np.r_[0, cut + 1]].tolist(), i[np.r_[cut, len(i) - 1]].tolist()))


def mend(p, fs, found=None):
    p = np.asarray(p, float).ravel().copy()
    good, wide = np.ones(len(p), bool), round(fs)
    for a, b in faults(p, fs) if found is None else found:
        good[max(0, a - wide):b + wide + 1] = False
    i = np.arange(len(p))
    p[~good] = np.interp(i[~good], i[good], p[good])
    return p


def dives(p):
    return [(a, b) for a, b in runs(p > 10) if p[a:b].max() > 200]


def last_deep(p, fs):
    i = np.flatnonzero(p > 20)
    return i[-1] / fs if len(i) else 0.0


def length(x):
    return np.sqrt((np.asarray(x, float) ** 2).sum(1))


def plant(p, fs, on, off, found, seed):
    """100 planted faults, scored on ten minutes around each."""
    rng, plants = np.random.default_rng(seed), []
    while len(plants) < 100:
        size, wide = np.exp(rng.uniform(np.log(5), np.log(500))) * rng.choice([-1, 1]), np.exp(rng.uniform(np.log(.1), np.log(10)))
        t = rng.uniform(on, min(off, len(p) / fs) - wide)
        if any(t + wide >= a / fs - 60 and t <= b / fs + 60 for a, b in found):
            continue
        lo = max(0, int((t - 300) * fs))
        a, n = round(t * fs) - lo, max(1, round(wide * fs))
        q = p[lo:lo + int(600 * fs)].copy()
        q[a:a + n] += size
        plants.append((abs(size), wide, any(x < a + n and y >= a for x, y in faults(q, fs))))
    return plants


def one(job):
    number, file, on, off = job
    v = loadmat(file, variable_names=["p", "fs", "Aw", "Mw", "pitch"])
    p, fs = v["p"].ravel().astype(float), float(v["fs"].ravel()[0])
    found, raw, end = faults(p, fs), dives(p), last_deep(p, fs)
    force, field = length(v["Aw"]), length(v["Mw"])
    lost_force, lost_pitch = ~np.isfinite(force), ~np.isfinite(v["pitch"].ravel())
    rows = []
    for a, b in found:
        q = mend(p, fs, [(a, b)])
        seg = p[a:b + 1][np.isfinite(p[a:b + 1])]
        n, moved = len(dives(q)), last_deep(q, fs) - end
        top = [np.nanmax(x[a:b + 1]) / np.nanmedian(x) if np.isfinite(x[a:b + 1]).any() else np.nan for x in (force, field)]
        rows.append([file.name[:9], round(a / fs, 1), round(b / fs, 1), int(bad(p, fs)[a:b + 1].sum()),
                     *(round(float(f(seg)), 1) if len(seg) else "" for f in (np.min, np.max)),
                     "yes" if b / fs >= on and a / fs <= off else "no", round(float(top[0]), 1), round(float(top[1]), 1),
                     len(raw), n, round(moved), "yes" if n != len(raw) or abs(moved) > 60 else "no",
                     int(lost_force[a:b + 1].sum()), int(lost_pitch[a:b + 1].sum())])
    m = mend(p, fs)
    stuck = [(round(a / fs, 1), round((b - a) / fs, 1), float(p[a])) for a, b in runs(np.r_[False, np.diff(p) == 0]) if b - a >= 10 * fs and p[a] > 10]
    after, lost, long = dives(m), [], [(a, b) for a, b in raw if b - a >= 300 * fs]
    for a, b in long:
        if not any(abs(x - a) <= 5 * fs and abs(y - b) <= 5 * fs and abs(m[x:y].max() - p[a:b].max()) <= 5 for x, y in after):
            lost.append((round(a / fs, 1), round(b / fs, 1), round(float(p[a:b].max()), 1)))
    # as planned, seed 1 in every file. Changed after review: also two independent draws for each file
    plants = [plant(p, fs, on, off, found, 1)] + [plant(p, fs, on, off, found, (k, number)) for k in (1, 2)]
    return rows, stuck, len(raw), len(after), len(long), lost, plants, len(p) / fs, (int(lost_force.sum()), int(lost_pitch.sum()))


def main(folder):
    with open(HERE.parent / "behaviour-labels/deployments.csv", newline="") as f:
        worn = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
    files = sorted(Path(folder).glob("sw*prh*.mat"))
    with ProcessPoolExecutor(6) as pool:
        done = list(pool.map(one, [(i, f, *worn[f.name[:9]]) for i, f in enumerate(files)]))
    rows = [r for d in done for r in d[0]]
    with open(HERE / "faults.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([COLUMNS, *rows])
    print(len(files), "files,", round(sum(d[7] for d in done) / 3600), "hours,", len(rows), "faults in", len({r[0] for r in rows}), "files")
    for name, pick in (("on the whale", "yes"), ("off the whale", "no")):
        g = [r for r in rows if r[6] == pick]
        print(f"  {name}: {len(g)} faults in {len({r[0] for r in g})} files; that matter {sum(r[12] == 'yes' for r in g)} in {sorted({r[0] for r in g if r[12] == 'yes'})}")
    print("\n" + "  ".join(COLUMNS))
    for r in rows:
        print("  ".join(map(str, r)))
    print("\nstuck:", [(f.name[:9], d[1]) for f, d in zip(files, done) if d[1]])
    print("dives before and after mending:", {f.name[:9]: (d[2], d[3]) for f, d in zip(files, done) if d[2] != d[3]}, "in all", sum(d[2] for d in done), sum(d[3] for d in done))
    print("dives of 5 min or more:", sum(d[4] for d in done), " changed by mending:", [(f.name[:9], d[5]) for f, d in zip(files, done) if d[5]])
    known = [("sw16_133b", t) for t in (0, 72, 20461, 8405, 16298, 21052)] + [("sw14_114b", 0), ("sw16_133a", 0), ("sw15_078b", 3526), ("sw14_114a", 0), ("sw14_114a", 11974), ("sw16_134a", 25080), ("sw16_134a", 25094)]
    print("known faults missed:", [k for k in known if not any(r[0] == k[0] and r[1] - 1 <= k[1] <= r[2] + 1 for r in rows)])
    print("missing samples of acceleration and of pitch, whole files:", {f.name[:9]: d[8] for f, d in zip(files, done) if any(d[8])},
          "in the faults:", sum(r[13] for r in rows), sum(r[14] for r in rows))
    for name, pick in (("as planned, seed 1 again in every file", [0]), ("independent draws in every file, two seeds (after review)", [1, 2])):
        plants = [x for d in done for k in pick for x in d[6][k]]
        print(f"planted faults, {name}: found", sum(x[2] for x in plants), "of", len(plants), " different sizes and lengths:", len({x[:2] for x in plants}))
        for a, b in ((5, 10), (10, 20), (20, 50), (50, 500)):
            print(f"  {a:3d} to {b:3d} m:", "  ".join(f"{lo}-{hi} s {sum(x[2] for x in g)}/{len(g)}" for lo, hi in ((.1, 1), (1, 2.5), (2.5, 10)) for g in [[x for x in plants if a <= x[0] < b and lo <= x[1] < hi]]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
