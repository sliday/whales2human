"""Usage: python3 -s -E experiments/california_codas.py DATA_DIR [--search development|held-out | --test] [--procs N]

DATA_DIR/S02.csv holds the published Pacific codas.

Searches the NOAA drifting-buoy files of california-codas-files.csv (S285P, S279A) for sperm whale codas. Two hydrophones
hang one above the other, so a click has one delay: an elevation, never a bearing.

--search streams each file, checks its MD5, and keeps DATA_DIR/<part>/<encounter>-<name>.npz: clicks, runs, planted codas
found and missed, and 50 kHz clips around the candidates. No whole recording stays on disk.
If a file fails, the search ends with an error, and the review refuses the part until every listed file is there. Search
again to fill the gaps. --test runs the self-tests.
Uses the runs and planted codas of array_codas.py and the coda-likeness of california_clans.py. Needs numpy, scipy and the flac command.
"""

import argparse
import base64
import csv
import hashlib
import http.client
import multiprocessing
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from math import gcd
from pathlib import Path
from unittest import mock

import numpy as np
from scipy.signal import find_peaks, resample_poly

import array_codas as ac
import california_clans as cc

BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS = ac.FS
WIDEST = 325  # samples; 6.5 ms, sound along 9.1 m takes 6.1
MATCH = 0.6  # correlation of a click between the hydrophones
ALIKE = 0.6  # median correlation of a coda's clicks with its loudest one
LEVEL_ONE = 0.05  # ms; spread of the delays of one caller's clicks
LOW = 0.25  # median share of energy above 12 kHz; the 0.3 of array_codas lets many dolphins through here
EDGE = 1.0  # s of recording needed on both sides of a complete coda
COPY = (8.0, 0.003)  # s and s: a later run with the same gaps is an echo
CLIP = 2.0  # s kept on both sides of a candidate
PLANTS = np.arange(8.0, 112.0, 8.0)  # s, one planted coda each
DEEP = 9.1  # plant() delays within 0.567 x 9.1 = 5.2 ms


def listed():
    with Path(__file__).with_name("california-codas-files.csv").open() as f:
        return list(csv.DictReader(f))


def table(out, row):
    return out / f"{int(row['encounter']):02d}-{row['object'].split('/')[3]}-{row['object'].split('/')[-1][:-5]}.npz"


def intact(path, row):
    """Whether the table of a file is there and was made from the recording in our list."""
    try:
        with np.load(path) as z:
            return str(z["md5"]) == row["md5"]
    except (OSError, EOFError, KeyError, ValueError, zipfile.BadZipFile):
        return False


def tables(data, part):
    """The tables of a part in order, only if every listed file has one: a count from some of them is not the result."""
    rows = [r for r in listed() if r["part"] == part]
    bad = [r["object"].split("/")[-1] for r in rows if not intact(table(data / part, r), r)]
    if bad or not rows:
        raise SystemExit(f"{len(bad)} of {len(rows)} {part} files are missing (first: {(bad or ['no such part'])[0]}); run --search {part} again")
    return sorted(table(data / part, r) for r in rows)


def decode(raw):
    """Two hydrophones by samples at 50 kHz, the second scaled to the noise of the first."""
    head = int.from_bytes(raw[18:26], "big")
    rate, channels, bits = head >> 44, (head >> 41 & 7) + 1, (head >> 36 & 31) + 1
    if raw[:4] != b"fLaC" or channels != 2 or bits != 16:
        raise ValueError(f"{channels} channels, {bits} bits")
    flags = ["-d", "-c", "-s", "-F", "--force-raw-format", "--endian=little", "--sign=signed", "-"]
    done = subprocess.run(["flac", *flags], input=raw, capture_output=True)
    x = np.frombuffer(done.stdout[: len(done.stdout) // 4 * 4], "<i2").reshape(-1, 2).T
    if x.shape[1] < 10 * rate:
        raise ValueError(f"only {x.shape[1] / rate:.1f} s")
    k = gcd(FS, rate)
    x = np.stack([resample_poly(c.astype(np.float32), FS // k, rate // k) for c in x])
    level = [10 ** (np.median(ac.energy(ac.bandpass(x), (i,))[2]) / 20) for i in (0, 1)]
    x[1] *= level[0] / level[1]
    return x, rate, level


def clicks(x):
    """As array_codas.clicks, with the delay between two hydrophones in place of the towed arrays."""
    y = ac.bandpass(x)
    snr, _, level = ac.energy(y, (0,))
    peaks, _ = find_peaks(snr, height=ac.LEVEL, distance=int(0.006 * FS))
    out, half = [], ac.HALF
    for p in peaks:
        if p - half - WIDEST < 0 or p + half + WIDEST >= y.shape[1]:
            continue
        k, r = ac.match(y[0, p - half : p + half], y[1, p - half - WIDEST : p + half + WIDEST])
        if r >= MATCH:
            out.append((p / FS, 10 * np.log10(snr[p]), (k - WIDEST) / FS * 1000, ac.high_share(x[0], p)))
    kept = []
    for q in out:
        old = next((k for k in reversed(kept) if q[0] - k[0] < ac.MERGE and abs(q[2] - k[2]) < 0.3), None)
        if old is None:
            kept.append(q)
        elif q[1] > old[1] + 3:
            kept[kept.index(old)] = q
    return np.array(sorted(kept)).reshape(-1, 4), level


def alike(y, times):
    """Median correlation of a run's clicks with the loudest of them, on the first hydrophone."""
    at, half = np.rint(times * FS).astype(int), ac.HALF
    best = max(at, key=lambda p: np.abs(y[0, p - half : p + half]).max())
    ref = y[0, best - half : best + half]
    return float(np.median([ac.match(ref, y[0, p - half - 20 : p + half + 20])[1] for p in at if p != best]))


def echoes(rows):
    """For each run, whether an earlier one within COPY[0] s has the same gaps (whole, or as a stretch of either)."""
    out = []
    for i, r in enumerate(rows):
        copy = False
        for q in rows[:i]:
            if 0 < r[0] - q[0] < COPY[0]:
                a, b = sorted((q[7], r[7]), key=len)
                copy |= len(a) > 1 and any(
                    np.abs(b[k : k + len(a)] - a).max() < COPY[1] for k in range(len(b) - len(a) + 1)
                )
        out.append(copy)
    return out


def candidates(x, c, rows, clans):
    """One row per run that array_codas calls a coda: start, end, clicks, delay, level, stray clicks, alike, spread of the
    delays, share above 12 kHz, coda-likeness, echo, complete, likely; and the gaps."""
    y, end = ac.bandpass(x), x.shape[1] / FS
    runs = [r for r in rows if r[5] in ("coda", "three")]
    out = []
    for r, copy in zip(runs, echoes(runs)):
        if r[5] != "coda":
            continue
        times = r[0] + np.concatenate([[0], np.cumsum(r[7])])
        own = [np.argmin(np.abs(c[:, 0] - t) + (np.abs(c[:, 2] - r[3]) > 0.5)) for t in times]
        same, spread, high = alike(y, times), c[own, 2].std(), np.median(c[own, 3])
        fit = clans.like([np.log(r[7])])[0] if r[2] in cc.COUNTS else -99.0
        whole = r[0] >= EDGE and r[1] <= end - EDGE
        good = same >= ALIKE and spread <= LEVEL_ONE and high <= LOW and fit >= cc.LIKE and whole and not copy
        out.append(((*r[:5], r[6], same, spread, high, fit, copy, whole, good), r[7]))
    return out


def loud_wave(x):
    """The unfiltered waveform of the loudest click that both hydrophones match, as in array_codas.template."""
    y = ac.bandpass(x)
    snr = ac.energy(y, (0,))[0]
    peaks, _ = find_peaks(snr, height=100, distance=1000)
    for p in peaks[np.argsort(snr[peaks])[::-1]][:50]:
        if 1000 < p < x.shape[1] - 1000 and ac.high_share(x[0], p) < ac.HIGH:
            if ac.match(y[0, p - 40 : p + 40], y[1, p - 40 - WIDEST : p + 40 + WIDEST])[1] > 0.9:
                w = x[0, p - 60 : p + 100] * np.hanning(160) ** 0.25
                return w - w.mean()
    return None


def planted(x, wave, rng, clans):
    """Published rhythms added to a recording: rows of clicks, level (dB), delay (ms), start, end, and 3 = likely, 2 = found
    whole, 1 = part, 0 = missed; and the recording with them."""
    three = np.concatenate([x, x[:1]])  # plant() wants a pair; the copy of the first hydrophone is dropped again
    times = PLANTS[PLANTS < x.shape[1] / FS - 8]
    true = ac.plant(three, ((0, 2), 1, DEEP), wave, rng, times)
    c = clicks(three[:2])[0]
    rows = ac.table(c)
    good = [(*q[:5], "coda") for q, _ in candidates(three[:2], c, rows, clans) if q[12]]
    back = [
        3 if ac.recovered(good, t) == "coda" else {"coda": 2, "part": 1, None: 0}[ac.recovered(rows, t)] for t in true
    ]
    return np.array([(t[2], t[4], t[3], *t[:2], b) for t, b in zip(true, back)]).reshape(-1, 6), three[:2]


def clip(x, start, end):
    a, b = max(0, int((start - CLIP) * FS)), int((end + CLIP) * FS)
    return np.clip(np.rint(x[:, a:b]), -32768, 32767).astype("<i2")


def one_file(job):
    row, out, clans = job
    name = row["object"].split("/")[-1][:-5]
    kept = table(out, row)
    if intact(kept, row):
        return name, "kept"
    try:
        raw = urllib.request.urlopen(BUCKET + urllib.request.quote(row["object"]), timeout=120).read()
    except (OSError, http.client.HTTPException) as e:
        return name, f"FAILED {e!r}"
    if base64.b64encode(hashlib.md5(raw).digest()).decode() != row["md5"]:
        return name, "FAILED MD5 mismatch"
    sha = hashlib.sha256(raw).hexdigest()
    try:
        x, rate, level = decode(raw)
    except ValueError as e:
        return name, f"FAILED {e}"
    del raw
    c, noise = clicks(x)
    rows = ac.table(c)
    good = candidates(x, c, rows, clans)
    clips = {f"clip{i}": clip(x, *q[:2]) for i, (q, _) in enumerate(good)}
    rng, wave, trial = np.random.default_rng(int(sha[:8], 16)), loud_wave(x), np.zeros((0, 6))
    if wave is not None:
        trial, mixed = planted(x, wave, rng, clans)
        found = np.flatnonzero(trial[:, 5] == 3)
        if len(found):  # one planted coda per file for the blind review
            clips["planted_row"] = k = rng.choice(found)
            clips["planted_clip"] = clip(mixed, *trial[k, 3:5])
    temporary = kept.with_suffix(".tmp.npz")
    np.savez_compressed(
        temporary,
        c=c,
        noise=noise,
        seconds=x.shape[1] / FS,
        rate=rate,
        level=level,
        sha=sha,
        md5=row["md5"],
        codas=np.array([q for q, _ in good], float).reshape(-1, 13),
        gaps=np.array([" ".join(f"{1000 * v:.1f}" for v in g) for _, g in good], "U400"),
        kinds=np.array([r[5] for r in rows], "U20"),
        planted=trial,
        **clips,
    )
    temporary.rename(kept)
    return name, f"{len(c)} clicks, {len(good)} candidates, {sum(q[12] for q, _ in good)} likely"


def search(data, part, procs):
    out = data / part
    out.mkdir(parents=True, exist_ok=True)
    codas = cc.published(data / "S02.csv")
    clans, rng = cc.Clans(codas), np.random.default_rng(cc.SEED)
    ac.RHYTHMS = [  # 200 published codas of every clan
        tuple(1000 * np.exp(own[i])) for own in ([c[3] for c in codas if c[0] == k] for k in clans.names)
        for i in rng.integers(0, len(own), 200)
    ]  # fmt: skip
    jobs = [(r, out, clans) for r in listed() if r["part"] == part]
    with multiprocessing.get_context("fork").Pool(procs, maxtasksperchild=20) as pool:
        for i, (name, what) in enumerate(pool.imap_unordered(one_file, jobs, chunksize=1)):
            print(i + 1, len(jobs), name, what, flush=True)
    tables(data, part)


def refusal(step, *args):
    try:
        step(*args)
    except SystemExit as e:
        return str(e.code)
    raise AssertionError(f"{step.__name__} accepted a partial search")


def broken_download_test(codas):
    """Downloads that fail, no network: a missing folder, then a file that is not the listed one. Then a full folder."""
    rows = [r for r in listed() if r["part"] == "development"][:2]
    with tempfile.TemporaryDirectory() as folder:
        data = Path(folder)
        fake = {"BUCKET": data.as_uri() + "/source/", "listed": lambda: rows}
        with mock.patch.dict(globals(), fake), mock.patch.object(cc, "published", lambda _: codas), mock.patch.object(ac, "RHYTHMS", []):
            assert refusal(search, data, "development", 1).startswith("2 of 2 development files are missing")
            other = data / "source" / rows[0]["object"]
            other.parent.mkdir(parents=True)
            other.write_bytes(b"not the recording")
            assert refusal(search, data, "development", 1).startswith("2 of 2")
            for r in rows:
                np.savez(table(data / "development", r), md5=r["md5"])
            assert len(tables(data, "development")) == 2
            search(data, "development", 1)  # every table is there: it ends without an error
            np.savez(table(data / "development", rows[1]), md5="another recording")
            assert refusal(tables, data, "development").startswith("1 of 2")


def self_test():
    rng, n = np.random.default_rng(1), 30 * FS
    x = rng.normal(0, 20, (2, n)).astype(np.float32)
    f = np.arange(160) / FS
    wave = (np.sin(2 * np.pi * 6000 * f) * np.exp(-(((f - 0.0012) / 0.0002) ** 2))).astype(np.float32)
    three = np.concatenate([x, x[:1]])
    true = ac.plant(three, ((0, 2), 1, DEEP), wave, rng, [3.0, 9.0, 15.0, 21.0])
    # a surface echo of the first coda: later, weaker, upside down, from another elevation
    at = int(true[0][0] * FS) - 100
    size = int((true[0][1] - true[0][0]) * FS) + 400
    for ch, late in ((0, 0.09), (1, 0.092)):
        k = at + int(late * FS)
        x2 = -0.6 * (three[ch, at : at + size] - x[ch, at : at + size])
        three[ch, k : k + size] += x2
    typical = [("A", "x", 0, np.log(np.array(g) / 1000)) for g in ac.RHYTHMS]
    c = clicks(three[:2])[0]
    clean = [(*q[:5], "coda") for q, _ in candidates(three[:2], c, ac.table(c), cc.Clans(typical)) if q[12]]
    assert [ac.recovered(clean, t) for t in true] == ["coda"] * 4 and len(clean) == 4
    assert all(abs(c[3] - t[3]) < 0.05 for c, t in zip(clean, true))
    a = (0.0, 0.5, 4, 1.0, 20.0, "coda", 0, np.array([0.1, 0.2, 0.2]))
    b = (1.0, 1.5, 4, 3.0, 20.0, "coda", 0, np.array([0.101, 0.199, 0.2]))
    d = (2.0, 2.5, 4, 3.0, 20.0, "coda", 0, np.array([0.11, 0.2, 0.2]))
    assert echoes([a, b, d]) == [False, True, False]
    broken_download_test(typical)
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--search", choices=("development", "held-out"))
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.test:
        return self_test()
    if not args.search:
        sys.exit(__doc__)
    search(args.data, args.search, args.procs)


if __name__ == "__main__":
    main()
