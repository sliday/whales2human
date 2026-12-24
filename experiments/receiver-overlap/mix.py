"""Reciprocal signal addition on pairs of real May clicks. Never write audio."""

from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import subprocess
from runpy import run_path
import csv
import sys
import numpy as np
from scipy import signal

pairs = run_path(str(Path(__file__).with_name("pairs.py")))
MS = 60
LAGS = [sign * (j * 60 + 30) for sign in (-1, 1) for j in range(2, 10)]


def read_wave(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f64le", "-"])
    samples = np.frombuffer(raw, "<f8")
    y = signal.sosfiltfilt(
        signal.butter(4, [2000, 20000], fs=60000, output="sos", btype="bandpass"), samples
    )
    return samples, y


def extract(wave, t):
    raw, y = wave
    if t < 3600 or t + 3600 >= len(y):
        return
    u = t - 30 + int(np.argmax(abs(y[t - 30 : t + 31])))
    if abs(y[u]) < 8 * np.median(abs(y[u - 3000 : u + 3001])):
        return
    clipped = int(abs(raw[u - 720 : u + 721]).max() >= 0.999)
    return y[u - 3000 : u + 3001].copy(), clipped, u


def build(root):
    marks, links = pairs["may"](root)
    waves = {
        Path(f).stem: read_wave(p) for f, p in pairs["files"](root).items() if f.endswith(".flac")
    }
    effects = Counter()
    calls = defaultdict(list)
    for a, b, i, c, f, label, *_ in pairs["positions"](marks, links, MS):
        key = (a[0], a[1], b[0], b[1])
        offsets = [y - x for x, y in zip(marks[a], marks[b])]
        if max(abs(x - median(offsets)) for x in offsets) > 60:
            effects["timing"] += 1
            continue
        if label != "both isolated":
            effects["not isolated"] += 1
            continue
        z = [extract(waves[k[0]], marks[k][i]) for k in (a, b)]
        if any(s is None for s in z):
            effects["signal/edge"] += 1
            continue
        calls[key].append((i, z))
        effects["eligible"] += 1
    print("target positions", effects)
    return calls


def pick(x, ms):
    z = x[3000 - 60 * ms : 3001 + 60 * ms]
    return int(np.argmax(abs(np.correlate(z, z, "full")[len(z) - 1 + 60 : len(z) + 600])) + 60)


def place(x, y, lag, ratio, reverse=False):
    a = x.copy()
    donor = y[2640:3361].copy()
    if reverse:
        donor = donor[::-1]
    donor *= signal.windows.tukey(len(donor), alpha=1 / 6) * ratio * abs(x[3000] / y[3000])
    a[2640 + lag : 3361 + lag] += donor
    return a


def run(root, out):
    out.mkdir(exist_ok=True, parents=True)
    calls = build(root)
    rows = []
    for key in sorted(calls):
        others = [k for k in sorted(calls) if k[0] == key[0] and k != key]
        others.sort(key=lambda k: (k < key, k))
        if not others:
            print("no donor", key)
            continue
        for i, targets in calls[key]:
            for alt in (0, -1):
                donor = others[alt]
                j, donors = calls[donor][alt]
                for channel, ((x, c, s), (y, d, t)) in enumerate(zip(targets, donors)):
                    base = pick(x, 12)
                    brief = pick(x, 6)
                    for lag in LAGS:
                        z = place(x, y, lag, 1)
                        if alt:
                            rows.append(
                                [
                                    *key,
                                    i + 1,
                                    channel,
                                    donor[1],
                                    donor[3],
                                    j + 1,
                                    s,
                                    t,
                                    c,
                                    d,
                                    lag,
                                    base,
                                    pick(z, 12),
                                    None,
                                    None,
                                    None,
                                    None,
                                    None,
                                ]
                            )
                            continue
                        ctrl = pick(place(x, y, lag + int(np.sign(lag)) * 1800, 1), 12)
                        assert ctrl == base
                        rows.append(
                            [
                                *key,
                                i + 1,
                                channel,
                                donor[1],
                                donor[3],
                                j + 1,
                                s,
                                t,
                                c,
                                d,
                                lag,
                                base,
                                pick(z, 12),
                                brief,
                                pick(z, 6),
                                pick(place(x, y, lag, 0.5), 12),
                                pick(place(x, y, lag, 2), 12),
                                pick(place(x, y, lag, 1, True), 12),
                            ]
                        )
    cols = "A rowA B rowB pos ch donorA donorB dpos sample donor_sample clip donor_clip lag clean mixed short_clean short half double reversed".split()
    with (out / "placements.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(cols)
        writer.writerows(rows)
    table = [dict(zip(cols, row)) for row in rows]
    main = [r for r in table if r["half"] is not None]
    print(
        "targets",
        len(main) // 32,
        "calls",
        len(set((r["A"], r["rowA"]) for r in main)),
        "clipped target pairs",
        len(set((r["A"], r["rowA"], r["pos"]) for r in main if r["clip"])),
    )

    def score(data, key="mixed", label=None):
        grouped = defaultdict(list)
        counts = Counter()
        hits = 0
        for r in data:
            before = r["short_clean" if key == "short" else "clean"] > 420
            after = r[key] > 420
            grouped[r["A"], r["rowA"]].append((int(before), int(after)))
            counts[before, after] += 1
            hits += int(after and not before and abs(r[key] - abs(r["lag"])) <= 6)
        if not grouped:
            print(label, "no cases")
            return
        rates = np.array([np.mean(seq, axis=0) for seq in grouped.values()])
        gains = rates[:, 1] - rates[:, 0]
        omit = [np.delete(gains, i).mean() for i in range(len(gains))] if len(gains) > 1 else [0]
        print(
            label or key,
            "calls",
            len(gains),
            "placements",
            len(data),
            "base/mix/gain/omit range",
            *[round(v, 5) for v in [*rates.mean(axis=0), gains.mean(), min(omit), max(omit)]],
            "gained/lost/gap hits",
            counts[False, True],
            counts[True, False],
            hits,
        )

    for key in ["mixed", "short", "half", "double", "reversed"]:
        score(main, key)
    score([r for r in table if r["half"] is None], label="alternate donor")
    score([r for r in main if not (r["clip"] or r["donor_clip"])], label="both snippets unclipped")
    clean = {(r["A"], r["rowA"], r["pos"]) for r in main if r["clip"] or r["donor_clip"]}
    score(
        [r for r in main if (r["A"], r["rowA"], r["pos"]) not in clean],
        label="unclipped both receivers",
    )
    for col in ("ch", "A", "lag"):
        for x in sorted({r[col] for r in main}):
            score([r for r in main if r[col] == x], label=f"{col}={x}")
    for side in (-1, 1):
        score([r for r in main if np.sign(r["lag"]) == side], label=f"sign={side}")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
