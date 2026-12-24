"""A pressure-only test on fixed windows, with one January cutoff per sensor set."""

import csv
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs

MODES = ("raw", "equal", "weak")
N = 25000


def scores(x):
    if x.shape != (4, N) or not np.isfinite(x).all():
        raise ValueError("bad cut")
    z = np.fft.rfft(x.reshape(4, 10, 2500) * np.hanning(2500), axis=2)[:, :, 75:551].T

    def residual(y):
        gram = y.conj().transpose(0, 2, 1) @ y
        tot = gram.trace(axis1=1, axis2=2).real.sum()
        if not 0 < tot < np.inf:
            raise ValueError("no power")
        return float(1 - np.linalg.eigvalsh(gram)[:, -1].sum() / tot)

    return residual(z), residual(z[:, :, :2])


def keys(k):
    for i, j in product(range(k), range(16)):
        yield "single", i, i, j
    yield from product(MODES, range(k), range(k), range(8))


def mix(a, b, mode):
    if mode == "raw":
        return a + b
    return a / np.linalg.norm(a) + {"equal": 1, "weak": 10 ** (-12 / 20)}[
        mode
    ] * b / np.linalg.norm(b)


def thresholds(table):
    vals = []
    for m in ("single", *MODES):
        cells = [v for (mode, a, b, j), v in table.items() if mode == m and a == b]
        vals.append(
            [
                sorted(col)[(95 * len(col) - 1) // 100]
                for col in zip(*cells, strict=True)
            ]
        )
    return tuple(max(z) for z in zip(*vals, strict=True))


def positive(score, cut):
    return score > cut


def beats(cross, same):
    return min(cross) > max(same)


def starts(r):
    if r.shape != (4,) or not ((0 < r) & (r < 250)).all():
        raise ValueError("range")
    return (
        100000
        + np.arange(16) * N
        + np.repeat(np.rint(r * 100000 / 1450).astype(int), 4)
    )


def band(x):
    if x.shape != (600000,) or not np.isfinite(x).all() or not np.any(x):
        raise ValueError("bad input")
    return sosfiltfilt(
        butter(4, [3000, 22000], fs=100000, btype="bandpass", output="sos"),
        x.astype(float),
    )


def run_length(x):
    m = np.abs(x).max()
    return max(
        max(np.diff(np.flatnonzero(np.diff(np.r_[0, x == y, 0])))[::2], default=0)
        for y in [m, -m]
    )


def windows(root, day):
    data = []
    longest = 0
    for i in range(len(inputs.schedule(day)[1])):
        *pp, rg = inputs.files(root, day, i, include_drive=False)
        idx = starts(np.fromfile(rg, "<f8"))
        raw = [np.fromfile(p, "<f4") for p in pp]
        longest = max(longest, *map(run_length, raw))
        x = np.array(list(map(band, raw)))
        data.append([x[:, s : s + N] for s in idx])
    return data, longest


def build(data):
    for key in keys(len(data)):
        mode, a, b, j = key
        x = data[a][j]
        yield key, scores(x if mode == "single" else mix(x, data[b][j + 8], mode))


def switch(left, right):
    pairs = list(zip(left, right, strict=True))
    return tuple(pairs.count(p) for p in product((True, False), repeat=2))


def rectangles(table, n, m, k):
    for a, b in combinations(range(n), 2):
        for j in range(8):
            aa, ab, ba, bb = (
                table[m, i, h, j][k] for i, h in product((a, b), repeat=2)
            )
            yield beats([ab, ba], [aa, bb]), (a, b, j), (aa, ab, ba, bb)


def votes(table, m, cuts, crossed, k):
    return [
        positive(v[k], cuts[k])
        for (mode, a, b, j), v in table.items()
        if mode == m and (a != b) == crossed
    ]


def summary(table, n, cuts, m):
    def one(k):
        cross = votes(table, m, cuts, True, k)
        same = votes(table, m, cuts, False, k)
        results = [r[0] for r in rectangles(table, n, m, k)]
        return sum(cross), len(cross), sum(same), len(same), sum(results), len(results)

    return one(0), one(1)


def report(day, table, n, cuts, longest):
    print(day, "absolute-peak run", longest)
    for k, sensor in enumerate(("four", "two")):
        v = votes(table, "single", cuts, False, k)
        print(sensor, "single alarms", sum(v), len(v))

    def flags(m, c, k):
        return votes(table, m, cuts, c, k)

    def compare(l, r):
        return switch(l, r)

    print(
        "single switches",
        *compare(flags("single", False, 0), flags("single", False, 1)),
    )
    for m in MODES:
        for k, s in enumerate(summary(table, n, cuts, m)):
            h, t, a, d, w, b = s
            print(
                m,
                ("four", "two")[k],
                "hits/misses",
                h,
                t - h,
                "alarms/total",
                a,
                d,
                "rectangles",
                w,
                b,
            )
            if w < b:
                _, idx, values = next(x for x in rectangles(table, n, m, k) if not x[0])
                print("first loss", *idx, *(f"{v:.6f}" for v in values))
        for cross in [False, True]:
            v = flags(m, cross, 0)
            print(
                m,
                "cross" if cross else "same",
                "four vs two",
                *compare(v, flags(m, cross, 1)),
            )
            if m == "equal":
                for k in range(2):
                    print(
                        "equal vs raw",
                        ("four", "two")[k],
                        ("cross" if cross else "same"),
                        *switch(flags(m, cross, k), flags("raw", cross, k)),
                    )


def fmt(cuts):
    return " ".join(f"{v:.9f}" for v in cuts)


def issue(root, output):
    january, length = windows(root, "jan")
    table = dict(build(january))
    cuts = thresholds(table)
    print("cutoffs four two", fmt(cuts))
    if output is None:
        return
    if (inputs.HERE / "frozen.txt").read_text().strip() != "cutoffs four two " + fmt(
        cuts
    ):
        raise ValueError("January cutoff drift")
    print(
        "switch counts: both yes, left only, right only, neither. Loss: early id, other id, window, aa ab ba bb"
    )
    with output.open("x", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["day", "mode", "a", "b", "j", "four", "two", "flag4", "flag2"])
        for day in inputs.DATES:
            if day != "jan":
                data, length = windows(root, day)
                table = dict(build(data))
            report(day, table, len(inputs.schedule(day)[1]), cuts, length)
            for key, v in table.items():
                out.writerow(
                    [
                        day,
                        *key,
                        *(f"{x:.9f}" for x in v),
                        *(int(positive(x, c)) for x, c in zip(v, cuts, strict=True)),
                    ]
                )


if __name__ == "__main__":
    issue(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
