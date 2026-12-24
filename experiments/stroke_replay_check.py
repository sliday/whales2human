"""Recount the primary audit from the source with #426's separate reader."""

import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stroke_pause_check as reference


def estimate(block, n):
    t = np.arange(len(block), dtype=float) / n
    x = np.array([np.ones_like(t), t, np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)]).T
    return np.linalg.lstsq(x, block, rcond=None)[0]


def replay(c, tag, b, a, n, quality):
    j = c["k"] + 1
    old = np.array(tag.q[j - 2 * n : j])
    offset, slope, sine, cosine = estimate(old, n)
    t = np.arange(2 * n) / n
    residual = old - (
        offset + slope * t + sine * np.sin(2 * np.pi * t) + cosine * np.cos(2 * np.pi * t)
    )
    straight = old - np.polyval(np.polyfit(t, old, 1), t)
    assert abs(quality - (1 - (residual @ residual) / (straight @ straight))) < 1e-8
    x = tag.q[j - 4 : j]
    y = tag.y[j - 4 : j]
    limit = math.floor((c["Fq"] + c["Pq"] / 2) * tag.fs)
    for h in range(1, limit - j + 2):
        omega = 2 * math.pi / n
        x.append(
            old[-1]
            + slope * h / n
            + sine * (math.sin(omega * (h - 1)) + math.sin(omega))
            + cosine * (math.cos(omega * (h - 1)) - math.cos(omega))
        )
        sample = sum(b[i] * x[-1 - i] for i in range(5)) - sum(a[i] * y[-i] for i in range(1, 5))
        if y[-1] < 0 <= sample:
            return 0
        y.append(sample)
    return 1


def classify(end, n, data, stop):
    # end indexes the first sample of the third window.
    if end + n - 1 >= stop:
        return "missing", None
    old, recent, future = [
        np.array([np.linalg.norm(estimate(data[f][r : r + n], n)[-2:]) for f in ("A", "M")])
        for r in (end - 2 * n, end - n, end)
    ]
    if any(np.maximum(old, recent) > 2 * np.minimum(old, recent)):
        return "unstable", None
    small = 4 * future < old + recent
    label = "both" if all(small) else "A" if small[0] else "M" if small[1] else "neither"
    return label, recent / old


def check(root, path):
    with path.open() as stream:
        table = list(csv.DictReader(stream))
    pins = reference.read_inputs(root)
    rows, dates = reference.codas(root)
    cases, _, _ = reference.cohort(root, pins, rows, dates, reference.duplicates(rows))
    cut = {
        "061b": 26800,
        "078a": 35570,
        "085a": 34230,
        "090b": 32455,
        "106a": 30625,
        "106b": 32145,
        "114b": 23360,
        "119a": 33440,
        "119b": 31590,
    }
    prev = None
    available = []
    for c, row in zip(cases, table, strict=True):
        tag = c["tag"]
        assert (tag, c["line"], c["t"], c["Y"], c["date"]) == (
            row["tag"],
            int(row["line"]),
            float(row["t"]),
            int(row["Y"]),
            row["date"],
        )
        if tag != prev:
            file = root / next(key for key in pins if key.startswith("S06/") and key[9:13] == tag)
            data = loadmat(file, variable_names=["A", "M"])
            motion = reference.Tag(file)
            b, a = butter(2, [0.10, 0.35], fs=float(motion.fs), btype="bandpass")
            prev = tag
        n = round(c["Pq"] * motion.fs)
        j = c["k"] + 1
        c["replay"] = replay(c, motion, b, a, n, float(row["quality"]))
        assert c["replay"] == int(row["replay"])

        stop = cut[tag] * motion.fs if tag in cut else len(motion.p)
        if c["line"] and c["Y"]:
            onset = rows[c["line"] - 2]["st"]
            assert classify(math.ceil(onset * motion.fs) - n, n, data, stop)[0] == row["before"]
            assert classify(j - round(motion.fs), n, data, stop)[0] == row["early"]
            assert classify(j + round(motion.fs), n, data, stop)[0] == row["later"]
        label, ratios = classify(j, n, data, stop)
        assert label == row["status"]
        if ratios is None:
            continue
        if c["phase"] < 1:
            c["vec"] = [
                c["depth"] / 25,
                c["depth_rate"] / 0.3,
                c["pitch_deg"] / 10,
                c["P"],
                c["cv"] * 10,
                c["amp_deg"],
                5 * c["phase"],
                c["n_codas30"] / 2,
                c["t"] / 600,
                *(2 * ratios),
                c["replay"],
            ]
            c["dir"] = reference.vdir(c)
            c["hit"] = int(c["Y"] and label == "both")
            c["grid"] = row["grid"]
            available.append(c)
    for dev in (True, False):
        panel = [c for c in available if (c["date"] in reference.DEV) == dev]
        controls = [c for c in panel if not c["cue"]]
        counts = []
        for cue in [c for c in panel if c["cue"]]:
            options = [
                g
                for g in controls
                if g["tag"] == cue["tag"]
                and g["dir"] == cue["dir"]
                and abs(g["t"] - cue["t"]) >= 30
            ]
            if not options:
                assert not cue["grid"]
                continue
            g = min(options, key=lambda x: math.dist(x["vec"], cue["vec"]))
            assert float(cue["grid"]) == g["t"]
            controls.remove(g)
            counts.append((cue["hit"], g["hit"]))
        print(len(counts), "pairs, joint hits", np.sum(counts, axis=0))
    print(len(cases), "cases agree")


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
