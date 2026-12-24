"""Independent recount using rational times, WAV lengths and direct correlation."""

import csv
import sys
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product, takewhile
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat, wavfile

base = Path(sys.argv[1])
folder = Path(__file__).resolve().parents[1]
table = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
sensor = "S06/sw15_061bprh10.mat"
for line in (folder / "stereo-caller-label.sha256").read_text().splitlines():
    digest, name = line.split()
    assert sha256((base / name).read_bytes()).hexdigest() == digest
assert (
    sha256((base / sensor).read_bytes()).hexdigest()
    == "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"
)
with (base / table).open() as f:
    reader = csv.reader(f)
    header = next(reader)
    src = {
        j: dict(zip(header, r, strict=True))
        for j, r in enumerate(reader, 2)
        if r[0] == "sw061b"
    }
start = {j: F(r["TsTo"]) for j, r in src.items()}
times, pulse = {}, {}
for j, r in src.items():
    gaps = (F(r[f"ICI{k}"] or 0) for k in range(1, min(int(r["nClicks"]), 41)))
    times[j] = list(accumulate(takewhile(lambda g: g > 0, gaps), initial=start[j]))
    pulse[j] = [F(r[f"IPI{k}"] or 0) for k in range(1, len(times[j]) + 1)]
    pulse[j] = [p if 0 < p < 20 else F(0) for p in pulse[j]]


def focal(j):
    return int(F(src[j]["Focal"]))


def label(j):
    return "B" if focal(j) else src[j]["Whale"]


cases = [421, 582, 862, 955, 962, 965, 991, 1166, 1169, 1173]
limit = F(1, 100)


def prefix(j, stop):
    return [t for t in times[j] if stop - t > limit]


def recount(frames):
    ipi = {
        j: [round(x * 120) if frames else x * 120 for x in values]
        for j, values in pulse.items()
    }
    for i in cases:
        onset = start[i]
        t = start[i + 2]
        assert t - 1 <= onset <= start[i + 1] < t
        a, b = (prefix(j, t) for j in (i, i + 1))
        assert all(ipi[i][: len(a)] + ipi[i + 1][: len(b)])
        x, y = median(ipi[i][: len(a)]), median(ipi[i + 1][: len(b)])
        hist = {}
        for j in sorted(src, key=lambda j: (start[j], j), reverse=True):
            if not onset - 60 <= start[j] < onset or (
                not focal(j) and src[j]["REC"] != src[i]["REC"]
            ):
                continue
            h = [p for p in ipi[j][: len(prefix(j, onset))] if p]
            if len(h) >= 3:
                hist.setdefault(label(j), []).append(median(h))
        refs = {r: median(v[:3]) for r, v in hist.items()}

        def nearest(p, refs=refs):
            errors = {r: abs(v - p) for r, v in refs.items()}
            return sorted(r for r, e in errors.items() if e == min(errors.values()))

        ordered = sorted([x, y, refs["B"]])
        margin = min(ordered[1] - ordered[0], ordered[2] - ordered[1])
        if i == 1166:
            assert (
                x == 147
                and y == 387
                and nearest(x) == ["2"]
                and nearest(y) == ["3", "B"]
            )
            assert margin == 14 if frames else margin > 14
        print(
            i,
            "marks",
            len(a),
            len(b),
            "min spacing in frames",
            float(margin),
            ">12, >14",
            margin > 12,
            margin > 14,
            nearest(x),
            nearest(y),
        )
    for role in (0, 1):
        diff = [
            abs(median(z[:3]) - median(z[3:5]))
            for j, z in ipi.items()
            if start[j] < start[1166]
            and focal(j) == role
            and len(prefix(j, start[1168])) >= 5
            and all(z[:5])
        ]
        print(
            role,
            "splits",
            len(diff),
            sum(x > 12 for x in diff),
            sum(x >= 240 for x in diff),
        )


for frames in (False, True):
    print("round to sample", frames)
    recount(frames)

depth = loadmat(base / sensor, variable_names=["p"])["p"].ravel()
for slack in (F(1, 10), F(1)):
    bounds = []
    for a, b in product(prefix(1166, start[1168]), prefix(1167, start[1168])):
        tick = (min(a, b) - slack - F(1, 200)) * 10 // 1
        age = (min(a, b) + slack + F(1, 200) - F(tick, 10)) * 10000 / 9999
        dmax = max(0, F(float(depth[tick]))) + 2 + 15 * age
        latest = 2 * dmax / 1385 * F(10001, 10000) + limit
        bounds.append((abs(a - b) - latest) * 1385 * 5000 / 10001)
    print("surface", len(bounds), float(min(bounds)))
    assert min(bounds) > 13

# Join by WAV length alone and check primary separation via time-domain
# correlations interpolated with the real periodic Fourier kernel.
waves = {}
w1366 = None
edges = []
for k in range(1204, 1423):
    rate, w = wavfile.read(base / "S07" / f"{k}.wav")
    assert rate == 120000 and w.shape[1] == 2
    if k == 1390:
        assert np.array_equal(w, w1366[124500:244500])
        continue
    if k == 1366:
        w1366 = w
    (j,) = [
        j
        for j in range(2, 220)
        if abs((F(src[j]["Duration"]) + 1) * rate - len(w)) <= F(5, 2)
    ]
    waves[j] = w
    edges.append(start[j] - F(1, 2) + F(len(w), rate))
assert len(waves) == 218
print(
    "minimum gap, target gap",
    float(min(start[i + 2] - 1 for i in cases) - max(edges)),
    float(start[1168] - 1 - max(edges)),
)
assert max(edges) + F(2, 1000) < min(start[i + 2] - 1 for i in cases)

grid = np.arange(-153, 154)[:, None] / 32 - np.arange(-119, 120)
# With old Nyquist doubled, sum exp(2 pi i k x/240) for k=-120..120.
kernel = 241 / 240 * np.sinc(241 * grid / 240) / np.sinc(grid / 240)
all_marks = np.array([float(t) for train in times.values() for t in train])


def lag(j, t):
    if (np.abs(all_marks - float(t)) <= 0.0100000001).sum() > 1:
        return None
    center = round(120000 * (t - start[j])) + 60000
    raw = waves[j][center - 1440 : center + 1200].T.astype(float)
    y = raw - raw.mean(axis=1, keepdims=True)
    mid = 1200 + abs(y[:, 1200:1681]).sum(axis=0).argmax()
    section = slice(mid - 60, mid + 60)
    if abs(raw[:, section]).max() >= 32767 or any(
        abs(y[:, section]).max(axis=1) < 10 * np.median(abs(y), axis=1)
    ):
        return None
    l, r = y[:, section] * np.hanning(120)
    corr = kernel @ np.correlate(r, l, "full") / (np.linalg.norm(r) * np.linalg.norm(l))
    return (int(corr.argmax()) - 153) / 3.84 if corr.max() >= 0.70 else None


lags = {j: [lag(j, t) for t in times[j][:5]] for j in waves}
for split in (False, True):
    pairs = (
        [(j, j) for j in waves]
        if split
        else [
            (i, j)
            for i in waves
            for j in waves
            if src[i]["REC"] == src[j]["REC"] and 0 < start[j] - start[i] <= 1
        ]
    )
    result = Counter()
    for i, j in pairs:
        z = lags[i][:3] + lags[j][:2] if not split else lags[i]
        if len(z) != 5 or None in z:
            continue
        d = median(z[:3]) - median(z[3:])
        result["measured"] += 1
        if abs(d) > 4:
            result["separated"] += 1
        if (i, j) in ((22, 22), (178, 178), (204, 205)):
            print("stereo", i, j, d)
    print("split", split, len(pairs), result)

# Post hoc independent check of the signed-delay outlier in the fifth mark.
target = lags[22][-1]
print(
    "fifth vs own and neighbor",
    target,
    abs(target - median(lags[22][:4])),
    abs(target - median(lags[23][:5])),
)
assert abs(target - median(lags[22][:4])) > 19 and target == median(lags[23][:5])
