"""Usage: python3 -s -E experiments/aeon-season/scan.py WORK scan [--only N] [--procs N]      trains in every file of files.csv
       python3 -s -E experiments/aeon-season/scan.py WORK species [--only N] [--procs N]   grade of each day's strongest file
       python3 -s -E experiments/aeon-season/scan.py WORK donors                           real clicks and rhythms for planting
       python3 -s -E experiments/aeon-season/scan.py WORK plant [--only N] [--procs N]     planted trains, files of planting.csv
       python3 -s -E experiments/aeon-season/scan.py WORK compare                          a rerun against the published tables

Streams public recordings of AEON's Northeast Channel recorder (S-AEON). Audio is held in memory only; WORK gets click tables
and counts. `scan` streams about 48 GB, `species` 13, `plant` 10. --only N takes N files spread by a fixed shuffle.
"""

import argparse
import csv
import io
import multiprocessing
import urllib.parse
from pathlib import Path

import numpy as np
import whales as w
from scipy.signal import butter, sosfilt, sosfiltfilt

HERE = Path(__file__).resolve().parent
KEEP = 293 * w.FS  # samples: every file is cut to the same length
BAND = butter(3, [1900, 7400], fs=w.FS, btype="bandpass", output="sos").astype("f")  # as in acoustic.py
LEVELS = range(-66, -29, 4)  # dB of full scale, median click of a planted train
DONORS = (  # loud trains in opened files, two per recorder
    "AMAR511.20220913T042110Z", "AMAR511.20220513T084110Z", "AMAR700.20230807T020138Z",
    "AMAR700.20230723T172138Z", "AMAR370.20240613T170124Z", "AMAR370.20241128T100124Z",
)  # fmt: skip


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-12))


def read(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))


def stem(row):
    return Path(row["path"]).stem


def noise(x):
    """Noise of each quarter second in the click band, as the detector takes it."""
    h = sosfilt(BAND, x[:, 0])
    n = len(h) // 4000
    return np.median(np.abs(h[: n * 4000 : 8]).reshape(n, 500), 1) / 0.67449


def loud(t, c, floor):
    """Median click of a train, dB of full scale."""
    q = c[np.isin(c[:, 0], t.t)]
    return float(np.median(q[:, 1] + db(floor[np.clip((q[:, 0] * w.FS // 4000).astype(int) - 1, 0, len(floor) - 1)])))


def scan(job):
    work, row = job
    out = work / "scan" / f"{stem(row)}.npz"
    if not out.exists():
        x = w.audio(row)[:KEEP]
        c, floor = w.clicks(x), noise(x)
        np.savez_compressed(out, c=c, floor=floor, seconds=len(x) / w.FS)
    z = np.load(out)
    t = w.tracks(z["c"]) if len(z["c"]) >= w.bp.LEAST else []
    top = max((loud(q, z["c"], z["floor"]) for q in t), default=None)
    return {
        "file": stem(row), "date": row["date"], "noise_db": round(float(np.median(db(z["floor"]))), 1), "clicks": len(z["c"]),
        "trains": len(t), "train_clicks": sum(len(q.t) for q in t), "loudest_db": "" if top is None else round(top, 1),
    }  # fmt: skip


def species(job):
    import soundfile as sf

    work, row = job
    z, minutes = np.load(work / "scan" / f"{stem(row)}.npz"), []
    for _, name in w.neighbours(row["path"], float(z["seconds"])):
        x, fs = sf.read(io.BytesIO(w.get(w.BUCKET + urllib.parse.quote(name))), dtype="float64", always_2d=True)
        if fs == 512000:
            minutes.append(("", *w.minute(x[:, 0], fs)))
    return {"file": stem(row), "grade": w.grade(minutes, int(row["train_clicks"])), "dolphins": int(sum(m[6] for m in minutes) >= w.DOLPHINS)}


def donors(work):
    """Clicks of 20 ms on four channels, and times and loudness swings of the trains found by `scan`."""
    path = {stem(r): r for r in read("donors.csv")}
    waves, ways, trains = [], [], []
    fade = np.r_[np.hanning(48)[:24], np.ones(272), np.hanning(48)[24:]][:, None]
    for name in DONORS:
        x = w.audio(path[name])
        c = w.clicks(x)
        q = max((c[np.isin(c[:, 0], t.t)] for t in w.tracks(c)), key=lambda q: np.sort(q[:, 1])[-20:].mean())
        q = q[np.argsort(-q[:, 1])[:20]]
        h = sosfiltfilt(butter(2, 500, "highpass", fs=w.FS, output="sos"), x, axis=0)
        cut = [h[k - 64 : k + 256] * fade for k in np.round(q[:, 0] * w.FS).astype(int)]
        waves.append([y / np.abs(sosfilt(BAND, y[:, 0])).max() for y in cut])
        ways.append(np.median(q[:, 4:], 0) / np.linalg.norm(np.median(q[:, 4:], 0)))
    for f in sorted((work / "scan").glob("*.npz")):
        c = np.load(f)["c"]
        for t in w.tracks(c) if len(c) >= w.bp.LEAST else []:
            if len(t.t) >= 60:
                level = np.interp(t.t, c[:, 0], c[:, 1])
                trains.append(np.column_stack([t.t, level - np.median(level)]))
    np.savez(work / "donors.npz", wave=np.array(waves, "f4"), way=np.array(ways), train=np.concatenate(trains), length=[len(t) for t in trains])
    print(len(trains), "rhythms")


def plant(job):
    """One real train laid into one file, one level at a time. Found: the tracker returns 18 of its clicks from its direction."""
    work, row, seed = job
    z, rng = np.load(work / "donors.npz"), np.random.default_rng([11, seed])
    x = w.audio(row)[:KEEP]
    trains = np.split(z["train"], np.cumsum(z["length"])[:-1])
    t, swing = trains[rng.integers(len(trains))].T
    k = int(rng.integers(len(z["wave"])))
    t = t - t[0] + 6 + rng.uniform(0, max(0, 285 - (t[-1] - t[0])))
    good = t < len(x) / w.FS - 1
    t, swing = t[good], swing[good]
    pick, found = rng.integers(z["wave"].shape[1], size=len(t)), {}
    for level in LEVELS:
        y = x.copy()
        for s, g, j in zip((t * w.FS).astype(int), swing, pick, strict=True):
            y[s - 64 : s + 256] += z["wave"][k][j] * 10 ** ((level + g) / 20)
        c = w.clicks(y)
        got = 0
        for q in w.tracks(c) if len(c) >= w.bp.LEAST else []:
            way = np.median(list(q.way.values()), 0)
            if w.angle(way / np.linalg.norm(way), z["way"][k]) < 10:
                got = max(got, sum(np.abs(t - v).min() < 0.006 for v in q.t))
        found[str(level)] = int(got >= w.bp.LEAST)
    return {"file": stem(row), "date": row["date"], **found}


def compare(work):
    """Equal rows of a rerun, and planted shares by level for the same files."""
    for name, table in (("scan", "files.csv"), ("species", "files.csv")):
        if (work / f"{name}.csv").exists():
            old = {stem(r): r for r in read(table)}
            with (work / f"{name}.csv").open(newline="") as f:
                new = list(csv.DictReader(f))
            print(name, len(new), "files,", sum(all(r[k] == old[r["file"]][k] for k in r if k != "file") for r in new), "equal")
    if (work / "plant.csv").exists():
        old = {r["file"]: r for r in read("planting.csv")}
        with (work / "plant.csv").open(newline="") as f:
            new = list(csv.DictReader(f))
        print("planted", len(new), "files; share found, published and rerun")
        for v in map(str, LEVELS):
            print(v, *(f"{np.mean([int(r[v]) for r in q]):.2f}" for q in ([old[r["file"]] for r in new], new)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work", type=Path)
    ap.add_argument("step", choices=("scan", "species", "donors", "plant", "compare"))
    ap.add_argument("--only", type=int)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    (a.work / "scan").mkdir(parents=True, exist_ok=True)
    if a.step in ("donors", "compare"):
        return (donors if a.step == "donors" else compare)(a.work)
    rows = read("files.csv")
    if a.step == "species":
        rows = [r for r in rows if r["grade"]]
    if a.step == "plant":
        chosen = {r["file"] for r in read("planting.csv")}
        rows = [r for r in rows if stem(r) in chosen]
    order = np.random.default_rng(7).permutation(len(rows))[: a.only]
    jobs = [(a.work, rows[i], *([int(i)] if a.step == "plant" else [])) for i in order]
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        done = pool.map({"scan": scan, "species": species, "plant": plant}[a.step], jobs, chunksize=1)
    with (a.work / f"{a.step}.csv").open("w", newline="") as f:
        out = csv.DictWriter(f, done[0], lineterminator="\n")
        out.writeheader()
        out.writerows(done)
    print(len(done), "files")


if __name__ == "__main__":
    main()
