"""Match catalog waveforms, never dates, at each recording's own range."""

import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.fft import irfft, next_fast_len, rfft
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cuts

N = 25000
R = 400
K = next_fast_len(N + 2 * R, real=True)
START = (5000, 50000)
SOS = butter(4, [3000, 22000], fs=100000, btype="bandpass", output="sos")


def pressure_or_drive(path):
    x = np.fromfile(path, "<f4")
    cuts.trace(x)
    return sosfiltfilt(SOS, x.astype(float))


def templates(v):
    norms = np.linalg.norm(v, axis=1)
    if v.shape[1] != N or not np.all(np.isfinite(norms) & (norms > 0)):
        raise ValueError("drive power")
    return rfft(v / norms[:, None], n=K).conj()


def peaks(lib, y):
    if y.shape != (N + 2 * R,):
        raise ValueError("coverage")
    cs = np.r_[0.0, np.cumsum(y * y)]
    power = cs[N:] - cs[:-N]
    if not np.all(np.isfinite(power) & (power > 0)):
        raise ValueError("pressure power")
    # Only offsets 0..800 use complete linear windows. Padding to len(y) suffices.
    raw = irfft(lib * rfft(y, n=K), n=K)[:, : 2 * R + 1]
    return np.max(np.abs(raw) / np.sqrt(power), axis=1)


def joint(x):
    return np.min(np.sort(x, axis=1)[:, 1], axis=0)


def hits(x):
    return np.flatnonzero(x >= 0.15).tolist()


def common(sets):
    return sorted(set.intersection(*map(set, sets)))


def unique(sets):
    if sets and len(sets[0]) == 1 and all(t == sets[0] for t in sets):
        return sets[0][0]
    return None


def recovered(keys):
    return (
        keys[:2] == [80, 81]
        and len(set(keys)) == 4
        and all(i is not None and i not in range(76, 84) for i in keys[2:])
    )


def library(root):
    all_v = [[], []]
    buckets = [defaultdict(list), defaultdict(list)]
    for j in range(180):
        p = root / f"v{j:03}.f32"
        raw = p.read_bytes()
        buckets[0][raw].append(j)
        buckets[1][b"".join(raw[4 * i : 4 * (i + N)] for i in START)].append(j)
        v = pressure_or_drive(p)
        for a, i in zip(all_v, START, strict=True):
            a.append(v[i : i + N])
    for name, d in zip(("full", "central"), buckets, strict=True):
        print(name, "duplicate groups", [g for g in d.values() if len(g) > 1])
    return [templates(np.stack(a)) for a in all_v]


def compare(lib, ys, d, sham):
    rows = []
    for bank, i in zip(lib, START, strict=True):
        u = i + d + sham - R
        rows.append([peaks(bank, y[u : u + N + 2 * R]) for y in ys])
    return joint(np.array(rows))


def run(root, stage, output):
    cuts.verify(root, "library")
    cuts.verify(root, stage)
    lib = library(root)
    saved = []
    candidate = {}
    print("event receiver | best key:score runner:score | hits | sham best | sham hits")
    for j, r in cuts.pairs(stage):
        (distance,) = np.fromfile(root / f"{j}{r}.f64", "<f8")
        d = round(distance * 100000 / 1450)
        ys = [pressure_or_drive(root / f"{j}{r}-{k}.f32") for k in range(4)]
        real, sham = (compare(lib, ys, d, h) for h in (0, 13700))
        saved.append([real, sham])
        candidate[j, r] = hits(real)
        first, second = np.argsort(-real, kind="stable")[:2]
        s = int(np.argmax(sham))
        print(
            j,
            r,
            f"{first}:{real[first]:.6f} {second}:{real[second]:.6f}",
            hits(real),
            f"{s}:{sham[s]:.6f}",
            hits(sham),
        )
    for j in sorted({i for i, r in candidate}):
        sets = [a for (i, r), a in candidate.items() if i == j]
        print(j, "intersection", common(sets), "unique", unique(sets))
    cuts.save(output, np.array(saved, dtype="<f8").tobytes())


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
