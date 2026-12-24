"""Rebuild the tables of again.py from the public ADEON recordings: whale speeds from click bearings that are not smoothed.

    python3 experiments/unseen-turns/rebuild.py read WORK      stream 1,298 recordings, keep click times and delays (20 min, 31 GB read, nothing stored)
    python3 experiments/unseen-turns/rebuild.py track WORK     calibrate each recorder and follow the whales (25 min on two cores)
    python3 experiments/unseen-turns/rebuild.py tables WORK    write the three tables into WORK (1 min)
    python3 experiments/unseen-turns/rebuild.py scatter WORK   one whale at a time, with and without smoothing (1 min)

WORK is a directory outside the checkout. Needs numpy, scipy, numba, soundfile. Reading, calibration and tracking are the
unchanged programs of experiments/adeon by @abarsegov. New here: which recordings, and the speeds."""
import csv
import pickle
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "dive-starts")]
import numpy as np  # noqa: E402

import lander  # noqa: E402
import scan  # noqa: E402
import scanned  # noqa: E402
from neighbours import copy_share, separation, sperm, tracks  # noqa: E402

SEASONS = {"2017-2018": ["ble_amar501", "ble_amar508", "wil_amar379", "wil_amar511"],
           "2018-2019": ["ble_amar384", "sav_amar509", "wil_amar504"],
           "2019-2020": ["ble_amar705", "sav_amar679", "wil_amar532", "chb_amar706"]}
ROUND = 30                                                                  # s, one speed


def wanted():
    """Every recording of these recorders for which @abarsegov's tables list a whale. Sizes and SHA-256 are in dive-starts/recordings.csv."""
    names = {r["recording"] for f in ("first", "season") for r in csv.DictReader(open(HERE.parent / "adeon" / f"{f}-minutes.csv"))}
    names |= {r["file"].split("/")[-1] for r in csv.DictReader(open(HERE.parent / "adeon" / "test-files.csv"))}
    four = defaultdict(set)
    for r in csv.DictReader(open(HERE.parent / "adeon" / "season-files.csv")):
        amar, channel, stamp, _ = r["file"].split("/")[-1].split(".")
        four[f"{amar}.{stamp}.flac"].add(channel)
    names |= {k for k, v in four.items() if len(v) == 4}
    known = {d for s in SEASONS.values() for d in s}
    return [(r["recorder"], r["recording"], len(r["bytes"].split())) for r in csv.DictReader(open(HERE.parent / "dive-starts" / "recordings.csv"))
            if r["recording"] in names and r["recorder"] in known]


def read(work):
    jobs = []
    for recorder, name, n in wanted():
        target = work / recorder / "clicks" / (name.removesuffix(".flac") + ".npz")
        target.parent.mkdir(parents=True, exist_ok=True)
        p = scanned.paths(recorder, name, n)
        jobs.append((p[0], target) if n == 1 else (name, target, p))
    with Pool(3) as pool:
        r = list(pool.imap_unordered(scan.detect, jobs))
    print(len(jobs), "recordings, failed:", r.count(-1))


def track(work):
    for d in sorted(p for p in work.iterdir() if (p / "clicks").is_dir()):
        paths, tables, site = sorted((d / "clicks").glob("*.npz")), [], d.name[:3]
        for q in paths:
            with np.load(q) as z:
                if 30 <= len(z["d"]) <= 75 * max(len(z["noise"]), 540):
                    tables.append(z["d"])
        cal = lander.fit_up(tables, lander.fit_array(tables))
        for _ in range(2):
            cal = lander.refine_up(tables, cal, lander.DEPTH[site])
        low = d.name in SEASONS["2017-2018"]
        if low:
            cal.update(lander.LOW_TRACK)
        with Pool(2) as pool:
            r = dict(pool.imap_unordered(scan.track, [(q, cal, lander.DEPTH[site]) for q in paths], chunksize=4))
        out = dict(depth=lander.DEPTH[site], station=f"{site}/adeon_{d.name}" + ("" if low else ".1-2-3-4.16"), files={k + ".flac": v for k, v in r.items() if v})
        with open(d / "tracks.pkl", "wb") as f:
            pickle.dump(out, f)
        print(d.name, len(paths), "recordings", sum(len(v[0]) for v in out["files"].values()), "trains", flush=True)


# ------------------------------------------------------------------ speeds
def season(work, name):
    out = []
    for d in SEASONS[name]:
        t = tracks(work / d / "tracks.pkl")                                 # without the dates two recorders share
        for n, (w, _, noise) in sorted(t["files"].items()):
            out.append(dict(rec=n, day=d[:3] + n.split(".")[-2][:8], seconds=len(noise) - 1, depth=t["depth"], w=[x for x in w if sperm(x)]))
    return out


def line(t, y, k=1.5):
    """Slope of a line through bearings, robust against single bad clicks (Huber)."""
    x = np.c_[np.ones(len(t)), t - t.mean()]
    w = np.ones(len(t))
    for _ in range(8):
        p = np.linalg.solve((x * w[:, None]).T @ x, (x * w[:, None]).T @ y)
        e = y - x @ p
        s = 1.4826 * np.median(abs(e - np.median(e))) + 1e-9
        w = np.minimum(1, k * s / np.maximum(abs(e), 1e-12))
    return p[1]


def bearings(x, depth):
    smooth = np.unwrap(np.radians(x["az"]))
    raw = smooth + np.angle(np.exp(1j * (np.radians(x["raw_az"]) - smooth)))  # each click's own bearing, on the right turn
    return x["t"], raw, smooth, ~x["amb"], np.sqrt(np.maximum(x["r"] ** 2 - (depth - x["dep"]) ** 2, 0))


def speeds(x, depth, seconds, T=ROUND, least=12, step=ROUND, smoothed=False):
    """Sideways speed and range for windows of T seconds that start every step seconds."""
    t, raw, smooth, good, flat = bearings(x, depth)
    if smoothed:
        raw, good = smooth, np.ones(len(t), bool)
    v = np.full((max(int((seconds - T) // step) + 1, 0), 2), np.nan)
    for k in range(len(v)):
        a = k * step
        m = (t >= a) & (t < a + T) & good
        if m.sum() < least or np.ptp(t[m]) <= 0.7 * T:
            continue
        r = np.median(flat[(t > a - 60) & (t < a + T + 60)])
        if 250 < r < 3500:
            v[k] = line(t[m], raw[m]) * r, r
    return v


def steps(files, groups=3, clip=6.0):
    """Mean product of a whale's speed with its own speed later, for the single-whale fit."""
    edge = None
    for T in (30, 60, 90, 120, 180):
        tab = [speeds(x, f["depth"], f["seconds"], T, 0.28 * T) for f in files for x in f["w"]]
        if edge is None:
            edge = np.nanquantile(np.concatenate([v[:, 1] for v in tab]), np.linspace(0, 1, groups + 1))
        sums = defaultdict(lambda: np.zeros(4))
        for v in tab:
            if not np.isfinite(v[:, 1]).any():
                continue
            r = np.nanmedian(v[:, 1])
            b, y = min(max(np.searchsorted(edge, r) - 1, 0), groups - 1), np.clip(v[:, 0], -clip, clip)
            for q in range(min(15, len(y))):
                p = y[:len(y) - q] * y[q:]
                p = p[np.isfinite(p)]
                sums[b, q * 30] += p.sum(), len(p), (p ** 2).sum(), r * len(p)
        for (b, lag), (s, n, s2, r) in sums.items():
            if n >= 60:
                yield T, b, lag, f"{s / n:.4f}", f"{(s2 / n) ** 0.5 / (n / 4) ** 0.5:.4f}", round(r / n)


def scatter(work):
    """Does it help not to smooth the bearings? Speeds above 3.5 m/s left out, as in the published tables."""
    for name, T in (("2017-2018", 60), ("2018-2019", 30), ("2019-2020", 30)):
        files = season(work, name)
        for how in (True, False):
            tab = [speeds(x, f["depth"], f["seconds"], T, 12, T, how)[:, 0] for f in files for x in f["w"]]
            tab = [np.where(abs(v) <= 3.5, v, np.nan) for v in tab]
            c, n = np.zeros((2, 9))
            for v in tab:
                for q in range(min(9, len(v))):
                    p = v[:len(v) - q] * v[q:]
                    c[q] += np.nansum(p)
                    n[q] += np.isfinite(p).sum()
            use = (np.arange(9) * T >= 120) & (np.arange(9) * T <= 240)
            c0, later = c[0] / n[0], c[use].sum() / n[use].sum()
            print(f"{name}, windows of {T} s, bearings {'smoothed' if how else 'not smoothed'}: mean square {c0:.2f}, next window {c[1] / n[1]:.2f}, 2 to 4 minutes {later:.2f}, scatter {c0 - later:.2f} m2/s2")


def tables(work):
    w, p, c = (csv.writer(open(work / f"fine-{k}.csv", "w", newline=""), lineterminator="\n") for k in ("windows", "pairs", "steps"))
    w.writerow("season station_day recording whale window speed bearing range".split())
    p.writerow("recording whale_a whale_b degrees_apart".split())
    c.writerow("season window_s range_group lag_s covariance error range".split())
    for name in SEASONS:
        files = season(work, name)
        for f in files:
            v = {q: speeds(x, f["depth"], f["seconds"]) for q, x in enumerate(f["w"])}
            v = {q: x for q, x in v.items() if np.isfinite(x[:, 0]).sum() >= 3}
            found = [(a, b, separation(f["w"][a], f["w"][b])) for a in v for b in v if a < b]
            found = [(a, b, d) for a, b, d in found if d >= 5 and max(copy_share(f["w"][a]["t"], f["w"][b]["t"]), copy_share(f["w"][b]["t"], f["w"][a]["t"])) < 0.25]
            for a, b, d in found:
                p.writerow([f["rec"], a, b, f"{d:.1f}"])
            for q in sorted({x for r in found for x in r[:2]}):
                x = f["w"][q]
                smooth = np.unwrap(np.radians(x["az"]))
                for k in np.flatnonzero(np.isfinite(v[q][:, 0])):
                    at = np.interp((k + 0.5) * ROUND, x["t"], smooth) % (2 * np.pi)
                    w.writerow([name, f["day"], f["rec"], q, k, f"{v[q][k, 0]:.3f}", f"{at:.4f}", round(v[q][k, 1])])
        for row in steps(files):
            c.writerow([name, *row])


if __name__ == "__main__":
    dict(read=read, track=track, tables=tables, scatter=scatter)[sys.argv[1]](Path(sys.argv[2]))
