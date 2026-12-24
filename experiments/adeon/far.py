"""Do whales far from a shallow lander drift the same way round? Bearings only: no range, no surface echo, so no calibration of the vertical by echoes.

    python3 far.py pick WORK [WORK ...]                     after scan.py screen: keep hours with 30 low clicks in their first 45 s
    python3 far.py track WORK [WORK ...]                    WORK/clicks of scan.py -> WORK/far.pkl
    python3 far.py write tracks.csv WORK [WORK ...]         one row per whale and half minute
    python3 far.py score tracks.csv [--spent spent.csv] [--until 2019-10-18 ...]    score, strangers, checks

A whale that swims with a common velocity V at bearing b drifts at (V x b) / range. The range is unknown but positive, so for two whales on the
same side of the lander the drifts have the same sign, on opposite sides opposite signs, and at right angles no relation. The score is
sum(cos * z1 * z2) / sum(|cos * z1 * z2|), from -1 to +1, where z is a drift divided by its error, cut at 3."""
import argparse
import csv
import gzip
import json
import pickle
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import lander

HALF, WINDOW, STEP = 3.0, 60.0, 30.0           # half width of a beam (degrees), length and step of a window (s)
CLICKS, STEADY, LINK, LENGTH = 12, 10, 3.0, 5  # clicks and steady intervals per window, largest jump between windows (degrees), windows per track
APART, OVERLAP, CUT = 12.0, 120.0, 3.0         # a pair: degrees apart, seconds together; largest z
KHZ = 4.6                                      # centroid of a sperm whale click stays below


def turn(x):
    return (np.asarray(x) + 180) % 360 - 180


def steady(t):
    """Intervals of 0.35 to 2 s that differ by less than a fifth from the one before. Arrivals closer than 0.12 s count once."""
    t = np.sort(t)
    t = t[np.r_[True, np.diff(t) > 0.12]]
    i = np.diff(t)
    if len(i) < 2:
        return 0
    ok = (i > 0.35) & (i < 2)
    return int((ok[1:] & ok[:-1] & (abs(np.diff(i)) < 0.2 * i[1:])).sum())


def calibrate(tables):
    """Shape of the array from the loud clicks centred below 4.2 kHz. Vertical: the normal of the plane near which far whales lie. Its sign does not matter here."""
    cal = lander.fit_array(tables)
    u = np.concatenate([lander.directions(d, cal, 18)[1][:200] for d in tables])
    w = np.ones(len(u))
    for _ in range(40):
        up = np.linalg.eigh((u * w[:, None]).T @ u)[1][:, 0]
        w = 1 / (1 + ((u @ up) / 0.1) ** 2)
    return dict(cal, up=up, off_horizon=float(np.degrees(np.arcsin(np.median(abs(u @ up))))))


def tracks(d, cal, seconds):
    """Beams with steady clicks, window by window, joined when they move by less than 3 degrees. Rows: middle of the window (s), bearing (degrees)."""
    d, u = lander.directions(d, cal, 11.8)
    keep = d[:, 8] < KHZ
    d, u = d[keep], u[keep]
    if len(d) < 40:
        return []
    t, az = d[:, 0].astype(float), lander.azel(u, cal["up"])[0]
    grid, seen = np.arange(-180, 180, 1.0), []
    for a in np.arange(0, seconds - WINDOW + 1, STEP):
        m = (t >= a) & (t < a + WINDOW)
        if m.sum() < CLICKS:
            continue
        x, tt = az[m], t[m]
        count = (abs(turn(x[:, None] - grid)) < HALF).sum(0)
        while count.max() >= CLICKS:
            g = grid[count.argmax()]
            k = abs(turn(x - g)) < HALF
            if steady(tt[k]) >= STEADY:
                seen.append((a + WINDOW / 2, g + np.median(turn(x[k] - g))))
            count[abs(turn(grid - g)) < 2 * HALF] = 0
    out = []
    for s, b in seen:
        for w in out:
            if 0 < s - w[-1][0] <= 2 * STEP and abs(turn(b - w[-1][1])) < LINK:
                w.append((s, w[-1][1] + float(turn(b - w[-1][1]))))
                break
        else:
            out.append([(s, b)])
    return [np.array(w) for w in out if len(w) >= LENGTH]


def drift(w):
    """Degrees per minute divided by its error. Windows overlap by half, hence the 2."""
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return float(np.clip(b / np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t)), -CUT, CUT)), b


def pairs(files):
    """day, cosine of the angle between two whales, their drifts z, their bearings"""
    out = []
    for (_, day), whales in files.items():
        for i, a in enumerate(whales):
            for b in whales[:i]:
                lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                if hi - lo < OVERLAP:
                    continue
                p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                gap = float(turn(p[:, 1].mean() - q[:, 1].mean()))
                if len(p) >= 4 and len(q) >= 4 and abs(gap) >= APART:
                    out.append((day, np.cos(np.radians(gap)), drift(p)[0], drift(q)[0], p[:, 1].mean(), q[:, 1].mean()))
    return np.array([x[0] for x in out]), np.array([x[1:] for x in out], float).reshape(-1, 5)


def agree(day, c, a, b, reps=4000, seed=0):
    n, m = c * a * b, abs(c * a * b)
    u, i = np.unique(day, return_inverse=True)
    N, M = np.bincount(i, n), np.bincount(i, m)
    k = np.random.default_rng(seed).integers(0, len(u), (reps, len(u)))
    with np.errstate(invalid="ignore"):
        return n.sum() / m.sum(), np.nanpercentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5]), N, M


def strangers(files, reps=2000, seed=0):
    """One whale of every pair is replaced by a whale heard by the same lander on another day within 20 degrees of its bearing."""
    day, x = pairs(files)
    site = np.array([d[:3] for d in day])
    pool = [(d, d[:3], w[:, 1].mean(), drift(w)[0]) for (_, d), v in files.items() for w in v]
    pd, ps, pb, pz = (np.array([p[k] for p in pool]) for k in range(4))
    rng, choice = np.random.default_rng(seed), []
    for d, s, (c, a, b, x1, x2) in zip(day, site, x):
        near = [pz[(pd != d) & (ps == s) & (abs(turn(pb - y)) < 20)] for y in (x1, x2)]
        choice.append([(c * keep, z) for keep, z in ((b, near[0]), (a, near[1])) if len(z)])
    out = np.zeros(reps)
    for r in range(reps):
        y = np.array([k * rng.choice(z) for k, z in (o[rng.integers(len(o))] for o in choice if o)])
        out[r] = y.sum() / abs(y).sum()
    return out


def one(a):
    path, cal = a
    with np.load(path) as z:
        d, seconds = z["d"], len(z["noise"])
    return path.stem, tracks(d, cal, max(seconds, 300)) if 60 <= len(d) <= 40000 else []


def pick(work):
    """scan.py detects the hours that its screen passed. Here half of them are enough: in 2019-2020 they held 135 of 153 recordings with two whales."""
    everything = work / "screen-all.json"
    if not everything.exists():
        (work / "screen.json").rename(everything)
    r = json.loads(everything.read_text())
    keep = {k: v for k, v in r.items() if not isinstance(v, str) and v[0] >= 30 and v[1] < 4.4}
    (work / "screen.json").write_text(json.dumps(keep))
    print(work.name, len(keep), "of", len(r), "hours")


def make(work, jobs):
    paths = sorted((work / "clicks").glob("*.npz"))
    tables = []
    for q in paths:
        with np.load(q) as z:
            d = z["d"]
        if len(d) <= 40000 and (d[:, 8] < 4.2).sum() >= 30:
            tables.append(d[d[:, 8] < 4.2])
    cal = calibrate(tables)
    ups = [cal["up"]]
    for k in range(6):                                                       # for the check: the vertical wrong by 10 degrees, six ways
        e = np.cross(cal["up"], np.random.default_rng(k).normal(size=3))
        ups.append(np.cos(np.radians(10)) * cal["up"] + np.sin(np.radians(10)) * e / np.linalg.norm(e))
    site = json.loads((work / "index.json").read_text())["deployment"].split("/")[0]
    found, todo = [], paths
    with Pool(jobs) as pool:
        for up in ups:
            r = {(k, site + k.split(".")[1][:8]): v for k, v in pool.imap_unordered(one, [(q, dict(cal, up=up)) for q in todo], chunksize=8) if v}
            found.append(dict(sorted(r.items())))
            if up is ups[0]:
                todo = [q for q in paths if len(r.get((q.stem, site + q.stem.split(".")[1][:8]), [])) > 1]
    pickle.dump(dict(cal=cal, found=found), open(work / "far.pkl", "wb"))
    n = [len(v) for v in found[0].values()]
    print(f"{site} {len(paths)} files, {cal['on_ellipsoid']:.0%} of loud clicks on the ellipsoid, median {cal['off_horizon']:.1f} degrees off the horizon plane, "
          f"{sum(n)} whales in {len(n)} files, {sum(x > 1 for x in n)} files with two or more")


def table(path, mode="rt"):
    return gzip.open(path, mode) if str(path).endswith(".gz") else open(path, mode)


def write(out, works):
    with table(out, "wt") as f:
        f.write("recording,station_day,tilt,whale,second,bearing\n")
        for w in works:
            for tilt, files in enumerate(pickle.load(open(w / "far.pkl", "rb"))["found"]):
                for (name, day), whales in files.items():
                    if tilt == 0 or len(whales) > 1:
                        for i, x in enumerate(whales):
                            f.writelines(f"{name},{day},{tilt},{i},{s:.0f},{b:.2f}\n" for s, b in x)


def read(path):
    out = [{} for _ in range(7)]
    for r in csv.DictReader(table(path)):
        out[int(r["tilt"])].setdefault((r["recording"], r["station_day"]), {}).setdefault(int(r["whale"]), []).append((float(r["second"]), float(r["bearing"])))
    return [{k: [np.array(w) for w in v.values()] for k, v in f.items()} for f in out]


def line(name, files, days=None):
    day, x = pairs(files)
    keep = np.isin(day, days) if days is not None else np.ones(len(day), bool)
    if not keep.sum():
        return print(f"  {name:34s} no pairs")
    s, q, N, M = agree(day[keep], *x[keep, :3].T)
    print(f"  {name:34s} {s:+.2f}  95% [{q[0]:+.2f}, {q[1]:+.2f}]  {keep.sum()} pairs, {len(N)} station-days, {(N > 0).sum()} of them above 0")
    return s, q


def score(path, spent, until):
    found = read(path)
    last = dict(x.split("=") for x in until)
    out = {r["station_day"] for r in csv.DictReader(open(spent))} if spent else set()
    free = [{k: v for k, v in f.items() if k[1] not in out and k[1][3:] < last.get(k[1][:3], "9")} for f in found]
    files = free[0]
    print(f"{sum(map(len, files.values()))} whales in {len(files)} recordings, {len({k[1] for k in files})} station-days")
    day, x = pairs(files)
    s, q = line("all pairs", files)
    v = strangers(files)
    print(f"  {'strangers':34s} {v.mean():+.2f}  95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")
    for site in sorted({d[:3] for d in day}):
        line(site, {k: f for k, f in files.items() if k[1].startswith(site)})
        line("  without " + site, {k: f for k, f in files.items() if not k[1].startswith(site)})
    for name, m in (("same side", x[:, 0] > 0.5), ("across", abs(x[:, 0]) <= 0.5), ("opposite sides", x[:, 0] < -0.5)):
        if m.sum():
            s1, q1, N, _ = agree(day[m], np.ones(m.sum()), *x[m, 1:3].T)
            print(f"  plain product, {name:19s} {s1:+.2f}  95% [{q1[0]:+.2f}, {q1[1]:+.2f}]  {m.sum()} pairs, {len(N)} station-days")
    _, _, N, M = agree(day, *x[:, :3].T)
    u = np.unique(day)
    line("without the two heaviest days", files, u[np.argsort(-M)][2:])
    num = np.array([int(np.datetime64(f"{d[3:7]}-{d[7:9]}-{d[9:]}").astype(int)) for d in u])
    block = np.cumsum(np.r_[True, (np.diff(num) > 1) | (np.array([d[:3] for d in u])[1:] != np.array([d[:3] for d in u])[:-1])])
    b = dict(zip(u, block))
    s1, q1, N, _ = agree(np.array([b[d] for d in day]), *x[:, :3].T)
    print(f"  {'days in a row as one':34s} {s1:+.2f}  95% [{q1[0]:+.2f}, {q1[1]:+.2f}]  {len(N)} encounters")
    print("  vertical wrong by 10 degrees, six ways:", " ".join(f"{agree(d, *y[:, :3].T, 10)[0]:+.2f}" for d, y in map(pairs, free[1:])))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["pick", "track", "write", "score"])
    p.add_argument("args", nargs="+")
    p.add_argument("--jobs", type=int, default=3)
    p.add_argument("--spent", help="table with station_day, days that others have scored")
    p.add_argument("--until", nargs="*", default=[], help="site=YYYYMMDD, days from then on belong to another part")
    a = p.parse_args()
    if a.stage in ("pick", "track"):
        for w in map(Path, a.args):
            pick(w) if a.stage == "pick" else make(w, a.jobs)
    elif a.stage == "write":
        write(a.args[0], [Path(w) for w in a.args[1:]])
    else:
        score(a.args[0], a.spent, a.until)


if __name__ == "__main__":
    main()
