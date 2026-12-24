"""Freeze the partition before using sensors. See orientation-plan.md."""

from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sorting import calibrate, decode  # noqa: E402
from windows import evaluate, inputs, prepare, source  # noqa: E402

OFFSETS = np.arange(-170, 171)
SHOW = np.array([170, 0, 340, 169, 171, 168, 172, 341, 342, 343, 344])


def pace(training, labels):
    samples = []
    for i in range(2):
        g = np.concatenate([np.diff(t[labels[ix] == i]) for _, t, _, ix in training])
        g = g[(g >= 249) & (g <= 1501)]
        samples.append(g)
    print("pace training gaps", *map(len, samples))
    if min(map(len, samples)) < 20:
        return 0
    medians = list(map(np.median, samples))
    return np.sign(medians[0] - medians[1])


def orient(t, s, path, models):
    a, b = [
        f((t - offset) / 1000 + OFFSETS[:, None] / 10)
        for f, offset in zip(models, s, strict=True)
    ]
    diff = np.clip(a - b, -3, 3)
    sign = 1 - 2 * path
    outputs = np.vstack([diff, np.clip(a[170], -3, 3), np.clip(-b[170], -3, 3)])
    return np.sign(outputs @ sign), decode(t, diff[170])[1]


def run(tags, off, records, marks, bad):
    halves, labels, originals = prepare(tags, off, records, marks, bad)
    out = []
    ties = np.zeros(3, dtype=int)
    for h, test in enumerate(halves):
        train = halves[1 - h]
        if len(train) < 20:
            continue
        models = [
            calibrate(records[tag][2], [(t - s[j]) / 1000 for _, t, s, _ in train])
            for j, tag in enumerate(tags)
        ]
        baseline = pace(train, labels)
        failed = []
        for start, t, s, ix in test:
            if len(t) < 40 or np.ptp(t) < 25000 or np.sum(np.diff(t) < 249) < 6:
                continue
            found = decode(t, np.zeros(len(t)))
            if found is None:
                continue
            path = found[1]
            signs, joint = orient(t, s, path, models)
            gaps = [np.diff(t[path == j]) for j in range(2)]
            timing = (
                baseline * np.sign(np.median(gaps[0]) - np.median(gaps[1]))
                if min(map(len, gaps))
                else 0
            )
            y = evaluate(t, np.array([path, joint]), labels[ix], originals[ix])
            n, p, q, pp, qq, _, copy, single, invalid = y
            hits = n / 2 + (p - n / 2) * np.r_[signs, timing]
            if hits[170] < n:
                failed.append(start)

            def identical(x, y):
                return np.array_equal(x, y) or np.array_equal(x, 1 - y)

            same = identical(path, joint)
            k = np.flatnonzero(np.diff(t) == 0)
            left, right = path.copy(), joint.copy()
            mask = np.ones(len(t), dtype=bool)
            for z in (left, right):
                assert (z[k] != z[k + 1]).all()
                z[k] = 0
                z[k + 1] = 1
            mask[k] = False
            mask[k + 1] = False
            ties += [same, identical(left, right), identical(left[mask], right[mask])]
            out.append(np.r_[hits, q, pp, qq, n, same, invalid or single, copy, h])
        print(
            "half",
            h,
            "training pace sign",
            baseline,
            "first imperfect",
            next(iter(failed), None),
        )
    print(tags[0], "same paths original, canonical, ignoring tied labels", ties)
    return np.stack(out)


def rank(x):
    return 1 + np.sum(x[np.abs(OFFSETS) >= 10] >= x[170])


def summarize(days):
    rates = []
    for d in days:
        total = d.sum(0)
        hits = total[:347]
        size = total[347]
        x = hits / size
        print(
            len(d),
            int(size),
            "hits",
            hits[SHOW[:3]],
            "unchanged",
            int(total[348]),
            "rank",
            rank(x[:341]),
            "rates",
            x[SHOW],
        )
        rates.append(x)
    z = np.stack(rates)
    y = z.mean(0)
    print("equal dates", y[SHOW], "rank", rank(y[:341]), "purity fixed, joint", y[345:])
    print("090/091 together", ((z.sum(0) - z[2:4].mean(0)) / 4)[SHOW])
    gain = z[:, 170] - z[:, [0, 340]].mean(1)
    flips = [np.mean(gain * f) for f in product([-1, 1], repeat=5)]
    print(
        "gains",
        gain,
        "omit",
        (gain.sum() - gain) / 4,
        "flips of 32",
        sum(v >= flips[-1] for v in flips),
    )


def main(path, folder):
    files = inputs(path, folder)
    days = [run((a, b), off, *files) for a, b, off in source.PAIRS]
    assert [len(x) for x in days] == [252, 288, 374, 300, 113]
    assert [x[:, 344].sum() for x in days] == [17995, 19566, 19769, 21586, 6951]
    print("0 -17 +17 -0.1 +0.1 -0.2 +0.2 first second trained-pace joint")
    print("all")
    summarize(days)
    for desc, column, value in [
        ("valid", 349, 0),
        ("invalid", 349, 1),
        ("no copy", 350, 0),
        ("early to late", 351, 1),
    ]:
        print(desc)
        summarize([x[x[:, column] == value] for x in days])


if __name__ == "__main__":
    np.set_printoptions(precision=7, linewidth=210)
    main(*sys.argv[1:])
