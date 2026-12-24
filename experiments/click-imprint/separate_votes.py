"""Unforced group choices of the two normalized templates. See separate-votes-plan.md."""

from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sorting import calibrate, decode  # noqa: E402
from windows import inputs, prepare, source  # noqa: E402

STEPS = np.r_[0, np.arange(-170, -9), np.arange(10, 171)]
SHOW = [0, 1, -1]


def votes(row, models):
    _, t, s, _ = row
    if len(t) < 40 or np.ptp(t) < 25000 or np.sum(np.diff(t) < 249) < 6:
        return None
    found = decode(t, np.zeros(len(t)))
    if found is None:
        return None
    path = found[1]
    a, b = [
        f((t - offset) / 1000 + STEPS[:, None] / 10)
        for f, offset in zip(models, s, strict=True)
    ]
    side = 1 - 2 * path
    x, y = [np.sign(np.clip(z, -3, 3) @ side) for z in (a, b)]
    joint = np.sign(np.clip(a[SHOW] - b[SHOW], -3, 3) @ side)
    return path, x, y, joint


def evaluate(v, truth, t):
    path, x, y, joint = v
    same = np.diff(t) == 0
    n = len(t)
    base = np.where(np.r_[same, False] | np.r_[False, same], 0.5, path == truth).sum()
    first, second, both = n / 2 + (base - n / 2) * np.stack([x[SHOW], -y[SHOW], joint])
    use = x[SHOW] * y[SHOW] < 0
    conflict = x[SHOW] * y[SHOW] > 0
    assert np.all((first + second)[conflict] == n)
    assert np.array_equal(first[use], second[use])
    return np.stack(
        [first, second, both, use * n, use * first, use * both, (~use) * both]
    )


def pair(files, one, two, offset):
    tags = (one, two)
    halves, labels, _ = prepare(tags, offset, *files)
    decisions = []
    for h, test in enumerate(halves):
        train = halves[1 - h]
        if len(train) < 20:
            continue
        models = [
            calibrate(files[0][tag][2], [(t - s[j]) / 1000 for _, t, s, _ in train])
            for j, tag in enumerate(tags)
        ]
        for row in test:
            result = votes(row, models)
            if result is not None:
                decisions.append((row, result))
    x, y = [np.stack([v[j] for _, v in decisions]) for j in (1, 2)]
    products = np.stack([x * y[:, 0:1], x[:, 0:1] * y, x * y])
    first_same = next(
        (
            (a, len(t), int(v[1][0]))
            for (a, t, _, _), v in decisions
            if v[1][0] * v[2][0] > 0
        ),
        None,
    )
    counts = (1 - products).sum(1) / 2
    print(
        one,
        "windows",
        len(decisions),
        "opposite",
        counts[0, 0],
        "ties",
        np.sum(products[0, :, 0] == 0),
        "first same",
        first_same,
    )
    rows = [evaluate(v, labels[ix], t) for (_, t, _, ix), v in decisions]
    n = sum(len(row[1]) for row, _ in decisions)
    total = np.sum(rows, axis=0)
    print(
        "marks",
        n,
        "rows: first, second, joint, retained, correct, joint in, joint out",
        total,
    )
    return counts / len(decisions), n, total


def rank(v):
    return 1 + int(np.sum(v[1:] >= v[0]))


def summarize(data):
    for name, group in zip(
        ["first", "second", "both"], data.transpose(1, 0, 2), strict=True
    ):
        pooled = group.mean(0)
        omit = np.stack([np.delete(group, i, axis=0).mean(0) for i in range(5)])
        combined = (group.sum(0) - group[2:4].mean(0)) / 4
        gain = group[:, 0] - group[:, 1:].mean(1)
        flips = [np.mean(gain * f) for f in product([-1, 1], repeat=5)]
        print(
            name,
            "rate",
            pooled[0],
            "control",
            pooled[1:].mean(),
            "rank",
            rank(pooled),
            "daily",
            group[:, 0],
            "ranks",
            [rank(x) for x in group],
            "gap",
            gain,
            "flips",
            sum(a >= flips[-1] for a in flips),
        )
        print(
            "omissions",
            omit[:, 0],
            "ranks",
            [rank(x) for x in omit],
            "joined",
            combined[0],
            rank(combined),
        )


def main(path, folder):
    files = inputs(path, folder)
    result = [pair(files, *p) for p in source.PAIRS]
    summarize(np.stack([r[0] for r in result]))
    n = np.array([r[1] for r in result])[:, None]
    assert n.sum() == 138523
    x, y, joint, used, hits, inside, outside = np.stack([r[2] for r in result], axis=1)
    assert np.array_equal(joint[:, 0], [17042, 18937, 19778, 20856, 6710])
    for name, num, den in [
        ("first", x, n),
        ("second", y, n),
        ("joint", joint, n),
        ("coverage", used, n),
        ("accuracy", hits, used),
        ("joint retained", inside, used),
        ("joint refused", outside, n - used),
    ]:
        rate = np.divide(num, den, out=np.full_like(num, np.nan), where=den > 0)
        print(
            name,
            "daily",
            rate[:, 0],
            "mean 0 -17 +17",
            rate.mean(0),
            "counts",
            num.sum(0),
            den.sum(0),
        )
    print("margin to joint", np.mean(hits[:, 0] / used[:, 0] - joint[:, 0] / n[:, 0]))


if __name__ == "__main__":
    np.set_printoptions(precision=8, linewidth=260)
    main(*sys.argv[1:])
