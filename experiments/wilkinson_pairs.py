"""T-2497. Test a changing-delay veto on incomplete synthetic trains in real noise."""

import csv
import hashlib
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "adeon-onsets"))
import acoustic
import calibration
from forecast import copy_lock

FS = 16000
ROOT = "https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon5/aeon_aeon5_amar501.1-2-3-4.16000/audio/"
MANIFEST = "c475798935de3324f1c9a7325f6cc94a04d1e1740f94da51ff06d1e8140f07f5"
SIZE = 9_000_000


def entries():
    f = HERE / "wilkinson-pairs.csv"
    if hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != MANIFEST:
        raise ValueError("Check the original manifest")
    with f.open() as src:
        return list(csv.DictReader(src))


def fetch(r, folder):
    path = folder / r["file"]
    if path.exists():
        return path
    req = Request(
        ROOT + r["file"] + "?generation=" + r["generation"],
        headers={"Range": f"bytes=0-{SIZE - 1}"},
    )
    for attempt in range(4):
        try:
            with urlopen(req, timeout=75) as f:
                if (
                    f.status != 206
                    or f.headers["Content-Range"] != f"bytes 0-{SIZE - 1}/" + r["bytes"]
                    or f.headers["x-goog-generation"] != r["generation"]
                    or "md5=" + r["md5"] not in f.getheader("x-goog-hash", "")
                ):
                    raise ValueError("Check object version " + path.name)
                data = f.read(SIZE + 1)
                if len(data) != SIZE:
                    raise OSError("short range")
            break
        except OSError:
            if attempt == 3:
                raise
            sleep(2 + attempt)
    with path.open("xb") as out:
        out.write(data)
    return path


def verified(folder):
    pins = {
        n: h
        for h, n in map(
            str.split, (HERE / "wilkinson-pairs.sha256").read_text().splitlines()
        )
    }
    rows = entries()
    assert len(rows) == len(pins) == 43 and {r["file"] for r in rows} == pins.keys()
    folder.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(4) as ex:
        files = list(ex.map(lambda r: fetch(r, folder), rows))
    for f in files:
        if hashlib.sha256(f.read_bytes()).hexdigest() != pins[f.name]:
            raise ValueError(f.name)
    return files


def schedules(i):
    rng = np.random.Generator(np.random.PCG64(42100 + i))
    a, c = [10.6 + np.r_[0, rng.uniform(0.75, 0.91, 34).cumsum()] for _ in range(2)]
    u, v = rng.random((2, 35))
    other = {
        "two": c + 0.223,
        "fixed": a + 0.223,
        "drift": a + 0.223 + 0.003 * (a - 25),
        "slow": a + 0.223 + 0.0015 * (a - 25),
    }
    for p in (0.65, 1):
        for label, b in other.items():
            if p == 1 and label == "slow":
                continue
            yield label + ("-full" if p == 1 else ""), a[u < p], b[v < p]


def signals(bg, i):
    band = acoustic.butter(3, [1900, 7400], fs=FS, btype="bandpass", output="sos")
    noise = np.median(abs(acoustic.sosfilt(band, bg[:, 0]))) / 0.67449
    z = np.arange(-56, 56)
    w = 14 * noise * np.cos(2 * np.pi * 3150 * z / FS) * np.exp(-0.5 * (z / 10) ** 2)
    for label, a, b in schedules(i):
        x = bg.copy()
        for axis, ts in [(1, a), (3, b)]:
            for t in ts:
                for ch in range(4):
                    x[round(t * FS) + z - 5 * (ch == axis), ch] += w
        yield label, x


def path(events, axis):
    peaks = events[events[:, axis] >= np.cos(np.deg2rad(3)) * events[:, 4]]
    t = peaks[:, 0] / FS
    gaps = np.diff(t)
    if (
        len(t) >= 12
        and t[2] < 20
        and t[-3] >= 30
        and ((gaps >= 0.25) & (gaps <= 1.5)).sum() >= 6
        and np.median(peaks[:, 8]) > 5
        and np.median(peaks[:, 9]) < 12
    ):
        return t
    return None


def drifting(x, y):
    a = x[-32:, None]
    d = a - y[None, -32:]
    for k in (-4, -3, -2, -1, 1, 2, 3, 4):
        lag = d + (k / 1000) * (a - 25)
        z = np.sort(lag[abs(lag) < 1.2])
        if (z[4:] < z[:-4] + 0.025).any():
            return True
    return False


def timing_check():
    """Post-score diagnostic, without the detector or acoustic gates."""
    counts = {}
    for i in range(43):
        for name, a, b in schedules(i):
            x, y = [v[(v >= 10.30) & (v < 39.70)] for v in (a, b)]
            for offset in (0, 0.1, 0.2, 0.3, 0.4) if name.startswith("two") else (0,):
                left = counts.setdefault((name, offset), [0, 0])
                if not copy_lock(x, y + offset):
                    left[0] += 1
                    left[1] += int(not drifting(x, y + offset))
    for key, value in counts.items():
        print("timing", *key, *value)


def decision(a):
    peaks = calibration.select(a)
    peaks = peaks[(peaks[:, 0] >= 10.3 * FS) & (peaks[:, 0] < 39.7 * FS)]
    x, y = path(peaks, 1), path(peaks, 2)
    if x is None or y is None:
        return "-"
    if copy_lock(x, y):
        return "C"
    return "D" if drifting(x, y) else "P"


def evaluate(folder):
    rows = []
    original = [[], [], []]
    for i, f in enumerate(verified(folder)):
        with sf.SoundFile(f) as src:
            if (src.channels, src.samplerate, src.subtype) != (4, FS, "PCM_24"):
                raise ValueError(f.name)
            bg = src.read(46 * FS, dtype="float32", always_2d=True)
        assert bg.shape == (46 * FS, 4)
        for j, lst in enumerate(original):
            lst.append(acoustic.detect(bg, j))
        results = {"raw": decision(original[0][-1])}
        for name, x in signals(bg, i):
            results[name] = decision(acoustic.detect(x))
        if not rows:
            print("file", *results)
        print(f.stem, *results.values(), flush=True)
        rows.append((f.stem[8:16], results))
    raw, one, many = [np.vstack(group) for group in original]
    print(
        "selected",
        *(len(calibration.select(a)) for a in (raw, one, many)),
        "fit",
        calibration.fit(raw),
    )
    return rows


def report(rows):
    dates = sorted({d for d, _ in rows})
    assert len(rows) == 43 and len(dates) == 22
    for name in rows[0][1]:
        counts = Counter(r[name] for _, r in rows)
        print(
            name,
            "eligible",
            len(rows) - counts["-"],
            "constant",
            counts["D"] + counts["P"],
            "new",
            counts["P"],
        )

    def eligible(name):
        return sum(r[name] != "-" for _, r in rows)

    both = {d for d, r in rows if "-" not in (r["two"], r["drift"])}

    def lost(name, omit=None):
        return sum(r[name] == "D" for d, r in rows if d != omit)

    def final(name):
        return sum(r[name] == "P" for _, r in rows)

    margin = [lost("drift", d) - lost("two", d) for d in dates]
    print("common dates", len(both), "deletion range", min(margin), max(margin))
    if min(eligible("two"), eligible("drift")) < 25 or len(both) < 15:
        verdict = "inconclusive"
    elif (
        lost("drift") >= 5
        and final("drift") <= 2
        and lost("two") <= 2
        and final("two") >= 20
        and min(margin) > 0
    ):
        verdict = "pass"
    else:
        verdict = "fail"
    print("verdict", verdict)


if __name__ == "__main__":
    test = np.arange(11, 40, 3, dtype=float)
    assert not copy_lock(test, test + 0.223 + 0.003 * (test - 25))
    assert drifting(test, test + 0.223 + 0.003 * (test - 25)) and copy_lock(
        test, test + 0.223
    )
    if len(sys.argv) != 2:
        raise SystemExit("Specify a cache directory or --times")
    if sys.argv[1] != "--times":
        report(evaluate(Path(sys.argv[1])))
    timing_check()
