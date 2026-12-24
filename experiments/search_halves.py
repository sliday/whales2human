"""T-2478. Compare a tag's own and its companion's shortening search intervals."""

import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pace_transfer import SHA, S, ridge, shared
from repeated_buzz import load

# (tag suffix, offset from the minute table's first UTC row in seconds)
PAIRS = (
    (("182a", -2445), ("182b", -1141)),
    (("241a", -66), ("241b", -1)),
    (("255b", -1), ("255c", -46)),
    (("259a", -1), ("259b", -1)),
    (("186a", -7021), ("186b", -1921)),
)


def utc(tag):
    return np.rint(tag.time * 10).astype(np.int64) * (S // 10)


def align(name, tag, rows, c):
    t, z = map(np.array, zip(*sorted(rows)))
    q = (60 * np.arange(len(tag.time)) - c) * S
    j = t.searchsorted(q).clip(1, len(t) - 1)
    span = t[j] - t[j - 1]
    ok = (t[j - 1] <= q) & (q <= t[j]) & (span > 0) & (span <= 4 * S)
    errors = np.full(len(q), np.nan)
    k = j[ok]
    est = z[k - 1] + (z[k] - z[k - 1]) * (q[ok] - t[k - 1]) / span[ok]
    errors[ok] = np.abs(est - tag.depth[ok])
    for part in np.split(errors, [len(errors) // 2]):
        e = part[np.isfinite(part)]
        print("clock", name, c, len(e), round(np.median(e), 4))
        if len(e) < 30 or np.median(e) > 3:
            raise ValueError("Unverified clock on " + name)
    return np.unique(t) + utc(tag)[0] + c * S


def inputs(path, folder):
    tags = load(folder, False) | load(folder, True)
    names = {}
    for pair in PAIRS:
        for k, _ in pair:
            year = 17 if k.startswith("1") else 19
            names[f'"sw{year}_{k}"'.encode()] = k
    rows = defaultdict(list)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Wrong S429C release")
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, time, name, z = line.split()
            if name in names:
                rows[names[name]].append(
                    (
                        round(Decimal(time.decode()) * S),
                        np.nan if z == b"NA" else float(z),
                    )
                )
    return tags, {k: align(k, tags[k], rows[k], c) for pair in PAIRS for k, c in pair}


def rhythm(s, cut):
    end = s.searchsorted(cut)
    if end < 11 or cut - s[end - 1] > 3 * S:
        return None
    gaps = np.diff(s[end - 11 : end]) / S
    if gaps.min() < 0.25 or gaps.max() > 1.5:
        return None
    return [
        np.log(np.median(gaps)),
        np.std(np.log(gaps)),
        (cut - s[end - 1]) / S,
        np.log(np.median(gaps[:5]) / np.median(gaps[5:])),
    ]


def cases(tags, marks, shift=0, strict=False):
    rows = []
    for d, pair in enumerate(PAIRS):
        counts = Counter()
        for side in (0, 1):
            a, b = pair[1 - side][0], pair[side][0]
            A, B = tags[a], tags[b]
            u = utc(A)
            X, Y = marks[a] + shift * S, marks[b]
            for i, t in enumerate(utc(B)):
                end = t - 10 * S
                k = u.searchsorted(end, side="right") - 1
                if not B.covered(i) or not A.covered(k):
                    counts["coverage"] += 1
                    continue
                if min(A.depth[k], B.depth[i]) < 100 or B.buzz[i - 1] != 0:
                    counts["state"] += 1
                    continue
                ac, bc = rhythm(X, end), rhythm(Y, t - 5 * S)
                if ac is None or bc is None:
                    counts["run"] += 1
                    continue
                if shift == 0 and not strict:
                    assert ac == rhythm(X[: X.searchsorted(end)], end)
                    assert bc == rhythm(Y[: Y.searchsorted(t - 5 * S)], t - 5 * S)
                low = end - 30 * S
                peak, n = shared(
                    X[X.searchsorted(low) : X.searchsorted(end)],
                    Y[Y.searchsorted(low) : Y.searchsorted(end)],
                )
                if (peak >= 4 and peak * 5 >= n) or (
                    strict and peak >= 3 and peak * 10 >= n
                ):
                    counts["copy"] += 1
                    continue
                own = [int(b[0] == "2"), *B.history(i), *bc]
                ctx = [
                    *A.history(k),
                    *ac[:-1],
                    abs(A.depth[k] - B.depth[i]),
                    (t - u[k]) / S,
                ]
                if not np.isfinite(B.buzz[i]):
                    counts["missing"] += 1
                    continue
                rows.append((d, side, own + ctx, ac[-1], B.buzz[i]))
                counts["scored"] += 1
        print(pair[0][0][:3], dict(counts), "total", counts.total())
    return tuple(map(np.array, zip(*rows)))


def positive(x, c, y, train, base, control=None):
    aug = np.column_stack((x, c))
    p = ridge(aug, y, train)
    aug[~train, -1] += c[train].std()
    slope = (ridge(aug, y, train) - p)[0]
    if slope <= 0:
        return base, base, slope
    if control is None:
        return p, None, slope
    aug[~train, -1] = control
    return p, ridge(aug, y, train), slope


def score(name, rows):
    day, side, x, c, y = rows
    means = []
    for d, pair in enumerate(PAIRS):
        test = day == d
        train = (day != d) & (day < 4)
        if not test.any():
            raise ValueError("no cases for " + pair[0][0])
        xx, cc, yy = x[train | test], c[train | test], y[train | test]
        fit = train[train | test]
        b = ridge(xx[:, :15], yy, fit)
        context = ridge(xx, yy, fit)
        rotation = c[test].copy()
        for s in (0, 1):
            ids = side[test] == s
            rotation[ids] = np.roll(rotation[ids], 1)
        updated, rot, sa = positive(xx, cc, yy, fit, context, rotation)
        no_b = np.delete(xx, 14, axis=1)
        ref = ridge(no_b, yy, fit)
        self_c, _, sb = positive(no_b, xx[:, 14], yy, fit, ref)
        p = np.clip(
            np.column_stack((b, context, updated, rot, ref, self_c)), 0.01, 0.99
        )
        loss = (p - y[test, None]) ** 2
        means.append(loss.mean(0))
        print(
            pair[0][0][:3],
            "shorten / rest",
            *[
                (int(y[m].sum()), int(m.sum()))
                for m in (test & (c > 0), test & (c <= 0))
            ],
            "sides",
            *np.bincount(side[test], minlength=2),
            "slopes",
            round(sa, 6),
            round(sb, 6),
        )
        delta = loss[:, 1] - loss[:, 2]
        print(
            "loss",
            *np.round(means[-1], 8),
            "help hurt same",
            sum(delta > 0),
            sum(delta < 0),
            sum(delta == 0),
        )
        if test.sum() < 15 or len(set(y[test])) < 2:
            print("limited support", pair[0][0])
    primary = np.array(means[:4])
    print(
        name,
        sum(day < 4),
        *np.round(primary.mean(0), 8),
        "gains",
        *np.round(primary.mean(0)[[0, 1, 3]] - primary.mean(0)[2], 8),
    )
    if name in ("main", "fresh-main"):
        for i in range(4):
            print(
                "omit",
                PAIRS[i][0][0][:3],
                *np.round(np.delete(primary, i, axis=0).mean(0), 8),
            )


if __name__ == "__main__":
    data = inputs(*map(Path, sys.argv[1:]))
    print(
        "Loss: B, context, plus A shortening, rotated, context without B shortening, restore B shortening."
    )
    for label, shift, veto in (
        ("main", 0, False),
        ("early", -2, False),
        ("late", 2, False),
        ("strict", 0, True),
    ):
        rows = cases(*data, shift, veto)
        score(label, rows)
        day, side, x, _, _ = rows
        age = x[:, -1]
        assert np.all(age >= 10)
        for i in np.flatnonzero(age >= 70):
            print("expired", label, PAIRS[day[i]][1 - side[i]][0], age[i])
        score("fresh-" + label, tuple(v[age < 70] for v in rows))
