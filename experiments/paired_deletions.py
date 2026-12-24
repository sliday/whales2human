"""T-2458. Rebuild #2446 and test the measurement on impossible pairs. See paired-deletions-plan.md."""

import hashlib
import sys
from pathlib import Path

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Seconds added to right tag from next_click.EXACT, in date order.
PAIRS = [
    ("sw14_119a", "sw14_119b", 1870.17),
    ("sw15_061b", "sw15_061c", 3833.84),
    ("sw15_078a", "sw15_078b", 1224.22),
    ("sw15_078a", "sw15_078c", 2466.84),
    ("sw15_078c", "sw15_078d", 586.55),
    ("sw15_090a", "sw15_090b", 1449.72),
    ("sw15_091a", "sw15_091b", 2011.47),
    ("sw18_140a", "sw18_140b", 2093.46),
    ("sw19_241a", "sw19_241b", 4230.11),
    ("sw21_215a", "sw21_215b", 13570.05),
]
MODES = ("bridge", "adjacent", "intact")


def read(path):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != SHA:
            raise ValueError("Wrong clall.txt")
    raw = {key: {} for x, y, _ in PAIRS for key in (x, y)}
    with path.open(encoding="utf8") as src:
        next(src)
        for line in src:
            _, stamp, tag, z = line.split()
            tag = tag.strip('"')
            if tag in raw:
                raw[tag].setdefault(float(stamp), np.nan if z == "NA" else float(z))
    return {k: np.array(sorted(v.items())) for k, v in raw.items()}


def arrangements(cross):
    first = {}
    for x, y, offset in PAIRS:
        first.setdefault(x[:-1], (x, y))
        if not cross:
            yield x[:-1], x, y, offset
    if cross:
        order = list(first)
        for left, right in zip(order[::2], order[1::2]):
            yield left + "+" + right, first[left][0], first[right][1], 0
            yield left + "+" + right, first[right][0], first[left][1], 0


def keep(t, other):
    loc = np.searchsorted(other, t)
    ends = np.r_[-np.inf, other, np.inf]
    return (t - ends[loc] > 0.15) & (ends[loc + 1] - t > 0.15)


def windows(track, other, edges):
    t, z = track.T
    ok = keep(t, other[:, 0])
    starts, stops = np.searchsorted(t, edges[:-1]), np.searchsorted(t, edges[1:])
    delayed = np.searchsorted(t, edges[:-1] + 0.15)
    result = np.full((len(starts), 2, 3, 4), np.nan)
    total = bridged = 0
    for i, (start, end) in enumerate(zip(starts, stops)):
        if end - start < 8:
            continue
        # Recheck on the prefix through forecast release. No later flags enter current features.
        begin = other[:, 0].searchsorted(edges[i] - 1)
        stop = other[:, 0].searchsorted(edges[i + 1] + 0.15, side="right")
        assert np.array_equal(keep(t[start:end], other[begin:stop, 0]), ok[start:end])
        for later, left in enumerate((start, delayed[i])):
            raw = np.arange(left, end)
            saved = raw[ok[raw]]
            for mode, ix in enumerate((saved, saved, raw)):
                if len(ix) < 8 or not np.all(np.isfinite(z[ix])):
                    continue
                gaps = np.diff(t[ix])
                use = (gaps >= 0.25) & (gaps <= 2.5)
                if mode == 1:
                    use &= np.diff(ix) == 1
                if use.sum() < 6:
                    continue
                if later == mode == 0:
                    total += int(use.sum())
                    bridged += int((np.diff(ix)[use] > 1).sum())
                lo, mid, hi = np.percentile(np.log(gaps[use]), [25, 50, 75])
                result[i, later, mode] = (
                    hi - lo,
                    mid,
                    np.median(z[ix]),
                    (z[ix[-1]] - z[ix[0]]) / (t[ix[-1]] - t[ix[0]]),
                )
    print(f" {np.sum(~ok)}/{len(t)} flagged, {bridged}/{total} crossed", end="")
    return result


def build(raw, cross=False, stress=0):
    units, labels, rows = [], [], []
    for unit, x, y, offset in arrangements(cross):
        a, b = raw[x], raw[y]
        if x == "sw15_078c":
            a = a[a[:, 0] > 16346.25]
        if y == "sw15_078c":
            b = b[b[:, 0] < 16346.25]
        b = b + [offset + stress, 0]
        ta = a[keep(a[:, 0], b[:, 0]), 0]
        tb = b[keep(b[:, 0], a[:, 0]), 0]
        if min(len(ta), len(tb)) < 10:
            continue
        start = max(ta[0], tb[0])
        n = int((min(ta[-1], tb[-1]) - start) // 30)
        if n < 2:
            continue
        edges = start + 30 * np.arange(n + 1)
        print(x, y, n, end="")
        u = windows(a, b, edges)
        v = windows(b, a, edges)
        print()
        for aa, bb, sender, listener in ((u, v, x, y), (v, u, y, x)):
            # Past B, past A, simultaneous B and A, then the two post-release measurements.
            rows.append(
                np.stack(
                    [
                        bb[:-1, 0],
                        aa[:-1, 0],
                        bb[1:, 0],
                        aa[1:, 0],
                        bb[1:, 1],
                        aa[1:, 1],
                    ],
                    axis=1,
                )
            )
            labels.extend(f"{sender}>{listener} k={k}" for k in range(n - 1))
            units.extend([unit] * (n - 1))
    return np.stack([np.array(units), np.array(labels)], axis=1), np.concatenate(rows)


def predict(train, test, y):
    scale = train.std(0)
    mu = train.mean(0)
    x = (train - mu) / np.where(scale > 1e-12, scale, 1)
    w = np.linalg.solve(x.T @ x + np.eye(x.shape[1]), x.T @ (y - y.mean()))
    return y.mean() + ((test - mu) / np.where(scale > 1e-12, scale, 1)) @ w


def errors(units, x, y):
    result = np.empty((len(y), 2))
    for u in np.unique(units):
        sel = units == u
        for j in range(2):
            z = x[:, : 4 + j]
            result[sel, j] = (y[sel] - predict(z[~sel], z[sel], y[~sel])) ** 2
    return result


def gain(means):
    return 100 * (1 - means[1] / means[0])


def compare(labels, rows, simultaneous=False, forward=False, replay=False, fixed=False):
    units = labels[:, 0]
    held = np.unique(units)
    print(
        "simultaneous" if simultaneous else "forward" if forward else "past",
        len(rows),
        "rows",
        dict(zip(held.tolist(), [int(np.sum(units == u)) for u in held])),
    )
    estimates = []
    # Each comparison specifies the columns for B's history, A's cue and B's target.
    variants = [(name, i, i, i) for i, name in enumerate(MODES)]
    if replay:
        variants = variants[:1]
    if forward:
        variants.append(("bridge-to-intact", 0, 0, 2))
    if fixed:
        variants.extend([("A-adjacent", 0, 1, 0), ("A-intact", 0, 2, 0)])
    for mode, hist, cue, target in variants:
        x = np.column_stack(
            (rows[:, 0, hist], rows[:, 3 if simultaneous else 1, cue, 0])
        )
        y = rows[:, 4 if forward else 2, target, 0]

        def fit(use, x=x, y=y):
            g = units[use]
            err = errors(g, x[use], y[use])
            means = np.stack([err[g == u].mean(0) for u in np.unique(g)])
            return means, err

        by, err = fit(slice(None))
        if mode == "bridge":
            original = err[:, 0]
        elif mode.startswith("A-"):
            assert np.array_equal(original, err[:, 0])
        losses = by.mean(0)
        point = gain(losses)
        leave = [gain(fit(units != u)[0].mean(0)) for u in held]
        estimates.append([point, *leave])
        print(
            f"{mode} {losses[0]:.8f} {losses[1]:.8f} gain {point:+.5f}% unit",
            np.round([gain(v) for v in by], 3),
            "omit",
            np.round(leave, 3),
        )
        if simultaneous and not replay:
            difference = err[:, 0] - err[:, 1]
            for j in [difference.argmin(), difference.argmax()]:
                print(" ", labels[j, 1], np.round(err[j], 6))
    if not replay:
        print(
            "bridge minus adjacent (pp, then omissions)",
            np.round(np.subtract(*estimates[:2]), 4),
        )
    return estimates[0][0]


def audit(labels, r, replay=False, stress=0):
    ok = np.isfinite(r[:, :, :, 0])
    previous = ok[:, :2].all((1, 2))
    primary = ok[:, :3, 0].all(1)
    both = primary & ok[:, 3, 0]
    matched = ok[:, :4].all((1, 2))
    forward = previous & ok[:, 4:].all((1, 2))
    print(
        "grid, bridge history, primary, simultaneous, common history, matched, post-release",
        len(r),
        int(ok[:, :2, 0].all(1).sum()),
        int(primary.sum()),
        int(both.sum()),
        int(previous.sum()),
        int(matched.sum()),
        int(forward.sum()),
    )
    if replay:
        past = compare(labels[primary], r[primary], replay=True)
        same = compare(labels[both], r[both], simultaneous=True, replay=True)
        assert (
            primary.sum() == 6958
            and both.sum() == 6670
            and abs(past - 1.90) < 0.01
            and abs(same - 27.41) < 0.01
        )
    if not stress:
        compare(labels[matched], r[matched])
        compare(labels[matched], r[matched], simultaneous=True, fixed=True)
    compare(labels[forward], r[forward], forward=True, fixed=not stress)


if __name__ == "__main__":
    assert keep(np.array([0.0, 0.15, 0.16]), np.array([0.0])).tolist() == [
        False,
        False,
        True,
    ]
    raw = read(Path(sys.argv[1]))
    for cross, stress in [(False, 0), (True, 0), (False, -2), (False, 2)]:
        print("Different days" if cross else "Same day", "offset change", stress)
        audit(
            *build(raw, cross, stress), replay=not cross and not stress, stress=stress
        )
