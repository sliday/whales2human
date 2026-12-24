"""T-2648. Fixed recording windows before any division by device. See windows-plan.md."""

import csv
import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from order import check  # noqa: E402
from score import completions, source  # noqa: E402
from sorting import calibrate, decode, exhaustive  # noqa: E402

FAULTS = "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2"


def prepare(tags, offset, records, marks, bad):
    (start, end, _), (on, off, _) = [records[tag] for tag in tags]
    jump = 11230 if tags[0] == "sw15_091a" else 0
    hi = min(end + jump / 1000, off + offset)
    mid = (max(start, on + offset) + hi) / 2
    raw = [marks[tag] for tag in tags]
    ms = [
        np.floor(1000 * t + 0.5).astype(np.int64) + shift
        for t, shift in zip(raw, (0, round(1000 * offset)), strict=True)
    ]
    times = np.concatenate(ms)
    order = np.argsort(times, kind="stable")
    t = times[order]
    # The labels are available only to the retrospective evaluation.
    labels = order >= len(ms[0])
    originals = np.r_[raw[0], raw[1] + offset][order]
    counts = Counter()
    halves = [[], []]
    for k in range(int(hi // 30)):
        a = 30 * k
        b = a + 30
        counts["full"] += 1
        if jump and a <= 6443.23 + 19 and b >= 6432 - 19:
            counts["skip"] += 1
            continue
        shift = (jump if a > 6443.23 else 0, round(1000 * offset))
        if any(
            a - s / 1000 < records[tag][0] + 48 or b - s / 1000 > records[tag][1] - 48
            for tag, s in zip(tags, shift, strict=True)
        ):
            counts["wear"] += 1
            continue
        if any(
            a - s / 1000 <= y and b - s / 1000 >= x
            for tag, s in zip(tags, shift, strict=True)
            for x, y in bad[tag]
        ):
            counts["fault"] += 1
            continue
        if b >= mid - 60 and a <= mid + 60:
            counts["middle"] += 1
            continue
        i, j = np.searchsorted(t, [a * 1000, b * 1000])
        if j - i < 20:
            counts["sparse"] += 1
            continue
        halves[int(a > mid)].append((a, t[i:j], shift, slice(i, j)))
    print(tags[0], "screen", dict(counts), "calibration", list(map(len, halves)))
    return halves, labels, originals


def predict(t, shift, models, verify):
    z = np.array(
        [
            f((t - s) / 1000 + np.array([0, -17, 17])[:, None])
            for f, s in zip(models, shift, strict=True)
        ]
    )
    diff = np.clip(z[0] - z[1], -3, 3)
    rows = []
    for margin in [*diff, np.zeros(len(t))]:
        result = decode(t, margin)
        if result is None:
            assert not rows
            return None
        rows.append(result[1])
        if verify:
            best, _ = exhaustive(t[:12], margin[:12])
            assert abs(best - decode(t[:12], margin[:12])[0]) < 1e-10
    return np.vstack([rows, 0.5 - 0.5 * np.sign(diff[0])])


def evaluate(t, choices, label, original):
    duplicate = np.diff(t) == 0
    tied = np.r_[False, duplicate] | np.r_[duplicate, False]
    hits = np.where(tied, 0.5, 1 - np.abs(choices - label.astype(int))).sum(1)
    separated = [original[~label], original[label]]
    copied = bool(len(completions(*separated)))
    invalid = any(
        np.any((g < 249) | (g > 1501)) for g in [np.diff(t[~label]), np.diff(t[label])]
    )
    return np.r_[
        len(t),
        hits,
        np.maximum(hits[:4], len(t) - hits[:4]),
        tied.sum(),
        copied,
        label.all() or not label.any(),
        invalid,
    ]


def run_pair(tags, offset, records, marks, bad):
    halves, labels, originals = prepare(tags, offset, records, marks, bad)
    rows = []
    for h, test in enumerate(halves):
        training = halves[1 - h]
        if len(training) < 20:
            print("half", h, "without calibration", len(test))
            continue
        models = [
            calibrate(records[tag][2], [(t - s[j]) / 1000 for _, t, s, _ in training])
            for j, tag in enumerate(tags)
        ]
        excluded = Counter()
        losses = []
        tested = 0
        for a, t, s, ix in test:
            if len(t) < 40:
                excluded["short"] += 1
            elif np.ptp(t) < 25000:
                excluded["span"] += 1
            elif (np.diff(t) < 249).sum() < 6:
                excluded["few close"] += 1
            elif (choices := predict(t, s, models, tested == 0)) is None:
                excluded["infeasible"] += 1
            else:
                tested += 1
                metrics = evaluate(t, choices, labels[ix], originals[ix])
                if metrics[1] < len(t):
                    losses.append((a, tested, int(metrics[1]), len(t)))
                rows.append(np.r_[metrics, h])
        print(
            "half",
            h,
            "exclude",
            dict(excluded),
            "first imperfect start, index, hits, marks",
            next(iter(losses), None),
        )
    if not rows:
        print("no windows")
        return None
    x = np.stack(rows)
    print(
        "windows",
        len(x),
        "marks, hits, purity hits, tied marks",
        x[:, :11].sum(0),
        "copy, single, invalid windows",
        x[:, 11:14].sum(0),
    )
    return x


def summarize(days):
    acc = []
    print(
        "windows marks, fractions A, -17, +17, timing only, single, purities A -17 +17 timing"
    )
    for x in days:
        if len(x):
            y = x.sum(0)
            acc.append(y[1:10] / y[0])
            print(len(x), int(y[0]), acc[-1])
        else:
            print("empty")
    if not acc:
        return
    if sum(len(x) >= 20 for x in days) < 4:
        print("insufficient support")
    m = np.stack(acc)
    print("equal dates", m.mean(0))
    if len(m) == 5:
        print("090/091 together", (m.sum(0) - m[2:4].mean(0)) / 4)
    gain = m[:, 0] - m[:, 1:3].mean(1)
    flips = [np.mean(gain * f) for f in product([-1, 1], repeat=len(gain))]
    print(
        "gain",
        gain,
        "omissions",
        (gain.sum() - gain) / (len(gain) - 1),
        "flips",
        sum(s >= flips[-1] for s in flips),
        "of",
        len(flips),
    )


def inputs(path, folder):
    if not __debug__:
        raise RuntimeError("Enable assertions for source checks")
    check(Path(path), source.edge.SHA256)
    records = source.sensors(folder)
    marks = source.next_click.read(path, records)
    faults = source.LABELS.parent / "pressure-faults" / "faults.csv"
    check(faults, FAULTS)
    bad = {t: [] for t in records}
    with faults.open() as f:
        for r in csv.DictReader(f):
            if r["tag"] in bad:
                bad[r["tag"]].append((float(r["start_s"]) - 19, float(r["end_s"]) + 19))
    return records, marks, bad


def main(path, folder):
    records, marks, bad = inputs(path, folder)
    days = [
        run_pair((a, b), offset, records, marks, bad) for a, b, offset in source.PAIRS
    ]
    days = [x if x is not None else np.empty((0, 15)) for x in days]
    print("all")
    summarize(days)
    print("no five-mark copy")
    summarize([x[x[:, 11] == 0] for x in days])
    print("early fit to late")
    summarize([x[x[:, -1] == 1] for x in days])


if __name__ == "__main__":
    np.set_printoptions(precision=7, linewidth=180)
    main(*sys.argv[1:])
