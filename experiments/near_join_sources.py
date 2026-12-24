"""Usage: python3 -I experiments/near_join_sources.py DATA_DIR [--fetch] [--procs N]

Where each of the 20 joins of near_join.py lies in NOAA's original recordings (S08), asked for in review of #1437.

--fetch downloads the minutes that hold a join, and their neighbours, to DATA_DIR/S08R (8.2 GB), checked against
beat-clicks.md5. Without it, near-join-sources.csv gets one row per call: file, SHA-256, offset, delay and two checks.
(1) The detector of #1090, run again on those minutes, must return every click of the call at the same time and delay.
(2) Each click is matched between the two ends of the array on the original 500 kHz sound, over all possible delays.
It adds no reading: near_join.py and its call table are only read. Needs numpy, scipy and the flac command.
"""

import argparse
import csv
import hashlib
import multiprocessing
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import array_codas as ac
import beat_clicks as bc
import near_join as nj

RAW = 500000  # Hz
WIDEST = 46.0  # ms; the largest delay between the ends of the array
NEAR = 0.15  # ms between the delay on the original sound and the one in the table


def joins():
    """(encounter, first call, second call) for the 20 joins that near_join.py counts."""
    out = []
    for e, v in nj.load("near-join-calls.csv").items():
        lag, _, i, j = nj.lags(v, nj.APART)
        out += [(e, v[a], v[b]) for x, a, b in zip(lag, i, j) if nj.JOIN[0] <= x < nj.JOIN[1]]
    return out


def minutes():
    """{encounter: [(start in s since its first minute, stem, MD5, name in the bucket)]}"""
    out = {}
    for e, files in bc.manifest().items():
        out[e] = [((ac.when(s) - ac.when(files[0][0])).total_seconds(), s, md5, name) for s, md5, name in files]
    return out


def place(files, t):
    """Index of the minute that holds t."""
    k = int(np.searchsorted([f[0] for f in files], t, "right")) - 1
    assert 0 <= t - files[k][0] < ac.MINUTE + 1
    return k


def fetch(job):
    data, md5, name = job
    path = data / "S08R" / Path(name).name
    if not path.exists():
        raw = urllib.request.urlopen(ac.BUCKET + name, timeout=300).read()
        if hashlib.md5(raw).hexdigest() != md5:
            raise SystemExit(f"MD5 mismatch for {name}")
        path.write_bytes(raw)


def read(data, name):
    return ac.samples((data / "S08R" / Path(name).name).read_bytes())


def low(x):
    """50 kHz as beat_clicks.py stores it."""
    y = np.stack([resample_poly(c, 1, 10) for c in x.astype(np.float32)])
    return np.clip(np.rint(y), -32768, 32767).astype("<i2")


def direct(x, t, wire):
    """Delay (ms) at which the click at t on the pair best matches the other end, over all delays, and how well."""
    (a, _), c, _ = wire
    pad, half = int((WIDEST + 4) * RAW / 1000), int(ac.HALF * RAW / ac.FS)
    p = int(round(t * RAW))
    cut = x[:, max(0, p - pad - half) : p + pad + half].astype(np.float64)
    if p - pad - half < 0 or cut.shape[1] < 2 * (pad + half):
        return np.nan, np.nan
    y = sosfiltfilt(butter(4, ac.BAND, "bandpass", fs=RAW, output="sos"), cut[[a, c]], axis=1)
    k, r = ac.match(y[0, pad : pad + 2 * half], y[1])
    return (k - pad) / RAW * 1000, r


def check(job):
    """The clicks the detector finds in one minute, and the direct delay of every wanted click in it."""
    data, e, files, k, wanted = job
    start, _, _, name = files[k]
    x, n = read(data, name), int(ac.MARGIN * ac.FS)
    ends = []
    for q, cut in ((k - 1, np.s_[:, -n:]), (k + 1, np.s_[:, :n])):
        near = 0 <= q < len(files) and abs(abs(files[q][0] - start) - ac.MINUTE) < 2
        ends.append(low(read(data, files[q][3]))[cut] if near else np.zeros((6, n), "<i2"))
    found, _ = ac.clicks(np.concatenate([ends[0], low(x), ends[1]], 1).astype(np.float32), bc.WIRING[e])
    sha = hashlib.sha256((data / "S08R" / Path(name).name).read_bytes()).hexdigest()
    return (e, k), (sha, found[:, 0] - ac.MARGIN + start, found[:, 2], {t: direct(x, t - start, bc.WIRING[e]) for t in wanted})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    files, wanted, pairs = minutes(), {}, joins()
    for e, *both in pairs:
        for call in both:
            for t in call[3]:
                wanted.setdefault((e, place(files[e], t)), []).append(t)
    need = sorted({(e, q) for e, k in wanted for q in (k - 1, k, k + 1) if 0 <= q < len(files[e])})
    (args.data / "S08R").mkdir(parents=True, exist_ok=True)
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        if args.fetch:
            print(len(need), "files")
            pool.map(fetch, [(args.data, *files[e][k][2:]) for e, k in need], chunksize=1)
            return
        got = dict(pool.imap(check, [(args.data, e, files[e], k, t) for (e, k), t in wanted.items()]))
    seen = [0, 0, 0]
    with (HERE / "near-join-sources.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("join encounter call noaa_file sha256 offset_s delay_ms clicks redetected direct_agree direct_delay_ms direct_match".split())
        for n, (e, *both) in enumerate(pairs, 1):
            for word, (t0, _, delay, times) in zip(("first", "second"), both):
                again, off, best = 0, [], []
                for t in times:
                    k = place(files[e], t)
                    _, when, where, straight = got[e, k]
                    again += bool(((np.abs(when - t) < 2e-4) & (np.abs(where - delay) < 0.25)).any())
                    d, r = straight[t]
                    off.append(d)
                    best.append(r)
                k = place(files[e], t0)
                agree = np.abs(np.array(off) - delay) <= NEAR
                seen = [a + b for a, b in zip(seen, (len(times), again, agree.sum()))]
                shown = f"{np.median(np.array(off)[agree]):.3f}" if agree.any() else ""
                name = files[e][k][3]
                out.writerow([n, e, word, name, got[e, k][0], f"{t0 - files[e][k][0]:.4f}", f"{delay:.3f}", len(times), again, agree.sum(), shown, f"{np.median(best):.2f}"])
    print("clicks of the {} joins: {}; found again by the detector: {}; same delay on the original sound: {}".format(len(pairs), *seen))


if __name__ == "__main__":
    main()
