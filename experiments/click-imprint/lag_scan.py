"""T-2648. Refit paths with one clock shifted or both. See lag-scan-plan.md."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sorting import calibrate, decode  # noqa: E402
from windows import inputs, prepare, source  # noqa: E402

LAGS = np.arange(-170, 171)
CONTROLS = np.abs(LAGS) >= 10
SHOW = np.r_[0, 165:176, 340]


def scan(t, a, b):
    def one(z):
        return decode(t, np.clip(z, -3, 3))[1]

    at_zero = one(a[170] - b[170])
    return np.array(
        [
            [
                at_zero if k == 170 else one(u - v)
                for k, (u, v) in enumerate(zip(left, right, strict=True))
            ]
            for left, right in [
                (a, b),
                (a, np.broadcast_to(b[170], b.shape)),
                (np.broadcast_to(a[170], a.shape), b),
            ]
        ]
    )


def run(tags, off, files):
    halves, labels, _ = prepare(tags, off, *files)
    count = n = 0
    hits = np.zeros((3, len(LAGS)))
    for h, test in enumerate(halves):
        training = halves[1 - h]
        if len(training) < 20:
            continue
        models = [
            calibrate(files[0][tag][2], [(t - s[j]) / 1000 for _, t, s, _ in training])
            for j, tag in enumerate(tags)
        ]
        for _, t, s, ix in test:
            if len(t) < 40 or np.ptp(t) < 25000 or np.sum(np.diff(t) < 249) < 6:
                continue
            if decode(t, np.zeros(len(t))) is None:
                continue
            paths = scan(
                t,
                *[
                    f((t - offset) / 1000 + LAGS[:, None] / 10)
                    for f, offset in zip(models, s, strict=True)
                ],
            )
            tie = np.diff(t) == 0
            dup = np.r_[False, tie] | np.r_[tie, False]
            hits += np.where(dup, 0.5, paths == labels[ix]).sum(2)
            n += len(t)
            count += 1
            if count % 50 == 0:
                print("progress", tags[0], count, n, flush=True)
    assert np.all(hits[:, 170] == hits[0, 170])
    print("date", tags[0], count, n, "hits", hits[:, SHOW])
    print("full counts", tags[0], hits.tolist(), flush=True)
    return hits, n


def report(name, curves):
    control = curves[:, CONTROLS]
    base = curves[:, 170]
    print(
        name,
        "rank",
        1 + (control >= base[:, None]).sum(1),
        "controls mean min max",
        control.mean(1),
        control.min(1),
        control.max(1),
        "gain",
        base - control.mean(1),
    )
    print("profile", curves[:, SHOW])


def main(path, folder):
    files = inputs(path, folder)
    totals = []
    for (a, b, offset), target in zip(
        source.PAIRS,
        [
            [17995, 14510, 13746],
            [19566, 16486, 15245],
            [19769, 18337, 19141],
            [21586, 13593, 14761],
            [6951, 6082, 6072],
        ],
        strict=True,
    ):
        hits, n = run((a, b), offset, files)
        assert np.array_equal(hits[0, [170, 0, 340]], target)
        totals.append(hits / n)
        report(a, totals[-1])
    x = np.stack(totals)
    report("equal dates", x.mean(0))
    report("joined", (x.sum(0) - x[2:4].mean(0)) / 4)
    for j, (a, _, _) in enumerate(source.PAIRS):
        report("omit " + a, np.delete(x, j, axis=0).mean(0))


if __name__ == "__main__":
    np.set_printoptions(precision=7, linewidth=185)
    main(*sys.argv[1:])
