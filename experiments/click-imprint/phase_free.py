"""Single-date acceleration check during the possible free ascent of 106a."""

import csv
import hashlib
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06 = "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"
DELAYS = np.arange(-400, 401)
LEFT = DELAYS <= -20
RIGHT = DELAYS >= 20


def read(table, folder):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    sensor = Path(folder) / "sw14_106aprh10.mat"
    for path, pin in [(Path(table), S19A), (sensor, S06)]:
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(path.name)
    raw = loadmat(sensor, variable_names=["A", "fs"], squeeze_me=True)
    assert raw["fs"] == 10 and raw["A"].shape[1] == 3
    rows = []
    flags = []
    with open(table) as f:
        for row in csv.DictReader(f):
            if row["Tag"] != "sw106a":
                continue
            times = [10 * Decimal(row["TsTo"])]
            for k in range(1, int(row["nClicks"])):
                dt = 10 * Decimal(row[f"ICI{k}"])
                assert dt >= 0
                times.append(times[-1] + dt)
            assert times[0] >= 0 and times[-1].is_finite() and row["REC"]
            if 307680 <= times[0] and times[-1] < 313920:
                flags.append(int(Decimal(row["Focal"])))
            rows.append((row["REC"], times))
    print("rise, marked focal / total", sum(flags), len(flags))
    return rows, raw["A"].astype(float)


def energy(a, scale=None):
    size = np.linalg.norm(np.diff(a, 2, axis=0), axis=1)
    if scale is None:
        scale = np.median(size)
    assert np.isfinite(size).all() and scale > 0
    return np.log1p((size / scale) ** 2), scale


def point(e, indices, offset, name=None):
    # Entry zero in e is centred on the second raw reading.
    index = indices[:, None] + offset - 1 + np.arange(-405, 406)
    assert index.min() >= 0 and index.max() < len(e)
    trace = e[index].mean(0)
    curve = trace[5:-5]
    contrast = curve - (trace[:-10] + trace[10:]) / 2
    c = contrast[400]
    above = c > 0 and curve[400] > max(curve[LEFT].mean(), curve[RIGHT].mean())
    rank = 1 + int(np.sum(contrast[LEFT | RIGHT] >= c))
    if name:
        for label, x in [("E", curve), ("C", contrast)]:
            print(
                name,
                label,
                "zero left right",
                [float(x[400]), float(x[LEFT].mean()), float(x[RIGHT].mean())],
            )
        print("  C(-2..2)", contrast[398:403], "rank", rank, "of 763")
    return above, rank / 763 <= 0.05, c


def masks(rows, start, stop, ascent):
    def kept(guard):
        return [
            (rec, t)
            for rec, t in rows
            if 10 * (start + guard) <= t[0] and t[-1] < 10 * (stop - guard)
        ]

    def positions(codas, first=False):
        return [
            x - start * 10
            for _, times in codas
            for x in (times[:1] if first else times)
        ]

    selected = kept(48)
    subsets = {"full": selected}
    if ascent:
        for i, code in enumerate(sorted({k for k, _ in selected}), 1):
            subsets[f"omit-{i}"] = [(k, t) for k, t in selected if k != code]
        subsets["inner"] = kept(120)
        print("inner REC count", len({rec for rec, _ in subsets["inner"]}))
        subsets["onsets"] = selected
    centres = {}
    for key, codas in subsets.items():
        times = positions(codas, key == "onsets")
        assert times
        u = np.unique([int(t + Decimal("0.5")) for t in times])
        print(
            key,
            "codas marks centres overlap",
            len(codas),
            len(times),
            len(u),
            len(np.intersect1d(u, u + 5)),
        )
        centres[key] = u
    return centres, positions(selected)


def pulse(times, n):
    p = np.zeros(n)
    isolated = 0.0
    for t in times:
        i = int(t)
        f = float(t - i)
        p[i] += 1 - f
        p[i + 1] += f
        isolated += np.log1p((2 - 3 * min(f, 1 - f)) ** 2)
    return p, isolated


def run(raw, rows, start, stop, ascent=False):
    print("interval", start, stop)
    a = raw[10 * start : 10 * stop]
    assert len(a) == 10 * (stop - start)
    groups, times = masks(rows, start, stop, ascent)
    e, scale = energy(a)

    def check(data, shift, display=False):
        consistent = True
        for key, indices in groups.items():
            if key == "onsets" and not display:
                continue
            positive, ranked, _ = point(data, indices, shift, key if display else None)
            if key != "onsets":
                consistent &= positive
            if key == "full":
                consistent &= ranked
        return consistent

    print("peak", check(e, 0, True))
    p, isolated = pulse(times, len(a))
    solo = energy(p[:, None], 1)[0]
    _, _, c = point(solo, groups["full"], 0)
    print("scale", scale, "pulse ratio", len(groups["full"]) * c / isolated)

    unplanted, planted = [], []
    for k in range(-7, 8):
        if k == 0:
            continue
        shift = k * 10
        unplanted.append(int(check(e, shift)))
        added = scale * np.roll(p, shift)[:, None]
        axis_votes = [
            check(energy(a + added * direction)[0], shift)
            for direction in np.vstack((np.eye(3), -np.eye(3)))
        ]
        planted.append(int(sum(axis_votes)))
    print("sham", unplanted, sum(unplanted), "of 14")
    print("plants", planted, sum(planted), "of 84")


if __name__ == "__main__":
    calls, acceleration = read(*sys.argv[1:])
    run(acceleration, calls, 9925, 30598)
    run(acceleration, calls, 30720, 31440, True)

    strict = [(rec, t) for rec, t in calls if all(a < b for a, b in zip(t, t[1:]))]
    print("after excluding zero gaps, rows removed", len(calls) - len(strict))
    run(acceleration, strict, 30720, 31440, True)
