"""A fixed-forecast audit of T-2458. See plan.md for the frozen method."""
from pathlib import Path
import argparse
import hashlib

import numpy as np


SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Left tag, right tag, offset (T-429, March split as in T-2458).
PAIRS = (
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
)


def load(path):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected clall.txt digest")
    tags = {tag: {} for a, b, _ in PAIRS for tag in (a, b)}
    with path.open(encoding="utf-8") as source:
        next(source)
        for line in source:
            _, t, name, z = line.split()
            name = name.strip('"')
            if name in tags:
                tags[name].setdefault(float(t), np.nan if z == "NA" else float(z))
    return {tag: np.array(sorted(values.items())) for tag, values in tags.items()}


def mask(t, other):
    # Use both original lists, never feed one tag's exclusions into the other.
    right = other.searchsorted(t)
    padded = np.r_[-np.inf, other, np.inf]
    return (t - padded[right] > .15) & (padded[right + 1] - t > .15)


def measure(t, z, indices, adjacent=False):
    if len(indices) < 8 or not np.isfinite(z[indices]).all():
        return None
    gaps = np.diff(t[indices])
    use = (gaps >= .25) & (gaps <= 2.5)
    if adjacent:
        use &= np.diff(indices) == 1
    if use.sum() < 6:
        return None
    q1, med, q3 = np.quantile(np.log(gaps[use]), [.25, .5, .75])
    i, j = indices[0], indices[-1]
    return q3 - q1, med, np.median(z[indices]), (z[j] - z[i]) / (t[j] - t[i])


def window(t, z, flags, future):
    if len(t) < 8:
        return None
    ix = np.flatnonzero(flags)
    joined = measure(t, z, ix)
    adjacent = measure(t, z, ix, adjacent=True)
    intact = measure(t, z, np.arange(len(t)))
    if None in (joined, adjacent, intact):
        return None
    if not future:
        return joined
    rotated = measure(t, z, np.flatnonzero(np.roll(flags, len(t) // 2)))
    return joined[0], adjacent[0], intact[0], np.nan if rotated is None else rotated[0]


def bins(track, other, good, edges):
    t, z = track.T
    histories, outcomes = [], []
    for start, stop in zip(edges[:-1], edges[1:]):
        lo, mid, end = t.searchsorted([start, start + .15, stop])
        past = t[lo:end]
        # Remove every later mark. Then plant an extra one at release.
        cutoff = stop + .15
        prefix = other[other.searchsorted(start - 1):other.searchsorted(cutoff, "right")]
        for truncated in (prefix, np.append(prefix, cutoff)):
            if not np.array_equal(mask(past, truncated), good[lo:end]):
                raise ValueError("History depends on a later mark")
        histories.append(window(past, z[lo:end], good[lo:end], False))
        outcomes.append(window(t[mid:end], z[mid:end], good[mid:end], True))
    return histories, outcomes


def dataset(tags, stress):
    records, groups, labels = [], [], []
    intact_rows, intact_groups, intact_labels = [], [], []
    print("offset change", stress, "s")
    # Directed counts. The history and the future belong to consecutive bins.
    total = np.zeros(5, dtype=int)
    for x, y, offset in PAIRS:
        left, right = tags[x], tags[y]
        if x == "sw15_078c":
            left = left[left[:, 0] > 16346.25]
        if y == "sw15_078c":
            right = right[right[:, 0] < 16346.25]
        right = right + [offset + stress, 0.]
        a, b = left[:, 0], right[:, 0]
        u, v = mask(a, b), mask(b, a)
        if min(u.sum(), v.sum()) < 10:
            continue
        start, end = max(a[u][0], b[v][0]), min(a[u][-1], b[v][-1])
        n = int((end - start) // 30)
        edges = start + 30 * np.arange(n + 1)
        lh, lf = bins(left, b, u, edges)
        rh, rf = bins(right, a, v, edges)
        counts = np.zeros(5, dtype=int)
        for sender, receiver, h1, h2, f1, f2 in (
            (x, y, lh, rh, lf, rf), (y, x, rh, lh, rf, lf)
        ):
            for k in range(n - 1):
                counts[0] += 1
                if h1[k] is None or h2[k] is None:
                    continue
                counts[1] += 1
                if not stress:
                    # Supplementary follow-up. Future B alone supplies the outcome.
                    t, z = (right if receiver == y else left).T
                    lo, end = t.searchsorted([edges[k+1] + .15, edges[k+2]])
                    intact = measure(t, z, np.arange(lo, end))
                    if intact is not None:
                        intact_rows.append((*h2[k], h1[k][0], intact[0]))
                        intact_groups.append(x[:-1])
                        intact_labels.append(f"{sender}>{receiver} bin {k}")
                if f2[k+1] is None:
                    continue
                counts[2] += 1
                if f1[k+1] is None:
                    continue
                counts[3] += 1
                counts[4] += int(np.isfinite(f2[k+1][-1]))
                records.append((*h2[k], h1[k][0], *f2[k+1]))
                groups.append(x[:-1])
                labels.append(f"{sender}>{receiver} bin {k}")
        total += counts
        print(x, y, "grid/history/B/both/rotation", *counts)
    print("total", *total)
    return (np.asarray(records), np.asarray(groups), labels,
            np.asarray(intact_rows), np.asarray(intact_groups), intact_labels)


def forecasts(data, dates):
    """Train on other dates. Column 5 holds J (I in the supplementary refit)."""
    y = data[:, 5]
    predictions = np.empty((len(y), 2))
    for date in np.unique(dates):
        test = dates == date
        target = y[~test]
        x = data[:, :5]
        sd = x[~test].std(axis=0)
        scaled = (x - x[~test].mean(axis=0)) / np.where(sd > 1e-12, sd, 1.)
        for j in (0, 1):
            train = scaled[~test, :4+j]
            coef = np.linalg.solve(train.T @ train + np.eye(4+j),
                                   train.T @ (target - target.mean()))
            predictions[test, j] = target.mean() + scaled[test, :4+j] @ coef
    return predictions


def gains(targets, pred):
    p, q = pred.T
    return (targets - p[:, None])**2 - (targets - q[:, None])**2


def date_scores(targets, pred):
    """One row per held-out date. Common units even when the target changes."""
    j, c, i, r = targets.T
    p, q = pred.T
    delta = 2 * (q - p)
    g = gains(targets[:, :3], pred)
    pieces = np.column_stack([delta * (c - i), delta * (j - c)])
    np.testing.assert_allclose(g[:, 0], g[:, 2] + pieces.sum(axis=1), atol=1e-12)
    centered = targets[:, 1:3] - targets[:, 1:3].mean(axis=0)
    sd = centered.std(axis=0)
    if min(*sd, j.std()) <= 0:
        raise ValueError("Scale comparison unavailable")
    scaled = centered * (j.std() / sd)
    scores = np.column_stack([(j - p)**2, (j - q)**2, g, pieces,
                              gains(centered + j.mean(), pred),
                              gains(scaled + j.mean(), pred)])
    ok = np.isfinite(r)
    if not ok.any():
        raise ValueError("No rotation scores for a date")
    rot = np.column_stack([(j[ok] - p[ok])**2,
                            gains(targets[ok][:, [0, 2, 3]], pred[ok])])
    return scores.mean(axis=0), rot.mean(axis=0)


def summary(data, dates, labels=None):
    pred = forecasts(data, dates)
    units = np.unique(dates)
    values, rotations = [], []
    for day in units:
        keep = dates == day
        v, r = date_scores(data[keep, 5:], pred[keep])
        values.append(v)
        rotations.append(r)
        if labels is not None:
            print(day, keep.sum(), "J C I", fmt(100 * v[2:5] / v[0]))
    avg = np.mean(values, axis=0)
    if labels is not None:
        print("J MSE B and B+A", fmt(avg[:2], 9))
        print("raw gains J C I", fmt(avg[2:5], 9))
        rot = np.mean(rotations, axis=0)
        print("rotation n", np.isfinite(data[:, 8]).sum(), "J I R", fmt(100 * rot[1:] / rot[0]))
        g = gains(data[:, 5:8], pred)
        for target, gain in zip("JCI", g.T):
            print(target, "win loss tie", (gain > 0).sum(), (gain < 0).sum(), (gain == 0).sum())
        change = g[:, 0] - g[:, 2]
        for k in [change.argmin(), change.argmax()]:
            print("extreme", labels[k], "gains J C I", fmt(g[k]))
    return 100 * avg[2:] / avg[0]


def fmt(row, digits=6):
    return " ".join(f"{v:+.{digits}f}" for v in row)


def refit(data, dates, name, labels=None):
    """Post-score check. Train directly for intact B and use its own baseline."""
    print("refit", name, len(data))
    for omit in [None, *np.unique(dates)]:
        active = dates != omit
        rows, days = data[active], dates[active]
        prediction = forecasts(rows, days)
        losses = (rows[:, 5, None] - prediction)**2
        by_date = []
        for day in np.unique(days):
            here = days == day
            first, second = losses[here].mean(axis=0)
            by_date.append([first, second])
            if omit is None:
                print(day, here.sum(), "gain %", fmt([100 * (1 - second / first)]))
        b, both = np.mean(by_date, axis=0)
        print("omit", omit, "MSE", fmt([b, both], 9), "gain %", fmt([100 * (1 - both / b)]))
        if omit is None:
            diff = losses[:, 0] - losses[:, 1]
            print("win loss tie", (diff > 0).sum(), (diff < 0).sum(), (diff == 0).sum())
            if labels is not None:
                for label, gain in zip(labels, diff):
                    print("case refit", name, label, fmt([gain], 12))


def score(data, dates, labels, extra, extra_days, extra_labels, dump=False):
    units = np.unique(dates)
    full = summary(data, dates, labels)
    print("common points: J C I drop join centered-C centered-I scaled-C scaled-I")
    print("all dates", fmt(full))
    results = [full]
    for day in units:
        keep = dates != day
        omitted = summary(data[keep], dates[keep])
        print("omit", day, fmt(omitted))
        results.append(omitted)
    for name, k in [("primary", 2), ("centered", 6), ("scaled", 8)]:
        margin = np.array([row[0] / 2 - row[k] for row in results])
        passes = (margin > 0) & (np.asarray(results)[:, 0] > 0)
        print(name, "full then refits", "".join("Y" if p else "N" for p in passes),
              "minimum half-gain minus I", fmt([margin.min()]))

    if dump:
        for label, row in zip(labels, gains(data[:, 5:8], forecasts(data, dates))):
            print("case fixed", label, fmt(row, 12))
    if len(extra):
        refit(data[:, [0, 1, 2, 3, 4, 7]], dates, "matched", labels if dump else None)
        refit(extra, extra_days, "B-only follow-up", extra_labels if dump else None)


def pool(dates):
    return np.where(dates == "sw15_091", "sw15_090", dates)


def audit(tags, stress, dump):
    data, dates, labels, extra, extra_days, extra_labels = dataset(tags, stress)
    units = np.unique(dates)
    if len(units) != 8:
        raise ValueError("Missing date")
    if not stress:
        # Check coverage and the reference score before testing the contrast.
        pred = forecasts(data, dates)
        mse = np.mean([((data[dates == d, 5, None] - pred[dates == d])**2).mean(0)
                       for d in units], axis=0)
        if len(data) != 5000 or abs(100 * (1 - mse[1] / mse[0]) - 1.883) > .005:
            raise ValueError(f"Check T-2458 replay: {len(data)} {mse}")
    score(data, dates, labels, extra, extra_days, extra_labels, dump)
    if not stress:
        print("seven groups: sw15_090 includes sw15_091")
        score(data, pool(dates), labels, extra, pool(extra_days), extra_labels, dump)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--cases", action="store_true", help="Print individual signed gains")
    args = parser.parse_args()
    tracks = load(args.table)
    for shift in (0, -2, 2):
        audit(tracks, shift, args.cases)
