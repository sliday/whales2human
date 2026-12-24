"""T-2569. Rebuild T-2458's intact forecast, then test it beyond the selected rows.

Run with Python 3.9+ and NumPy. See next-rhythm-selection-plan.md.
No other input, intermediate tables or downloads are needed.
"""
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np


SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Day of year and direction. Add seconds to right tag, T-429 via T-2458.
PAIRS = [
    ("sw14_119", "ab", 1870.17),
    ("sw15_061", "bc", 3833.84),
    ("sw15_078", "ab", 1224.22),
    ("sw15_078", "ac", 2466.84),
    ("sw15_078", "cd", 586.55),
    ("sw15_090", "ab", 1449.72),
    ("sw15_091", "ab", 2011.47),
    ("sw18_140", "ab", 2093.46),
    ("sw19_241", "ab", 4230.11),
    ("sw21_215", "ab", 13570.05),
]


def source(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    if h.hexdigest() != SHA:
        raise ValueError("Expected S429C clall.txt at the plan digest")
    tags = {(d + who).encode(): {} for d, pair, _ in PAIRS for who in pair}
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, stamp, name, depth = line.split()
            tag = name.strip(b'"')
            if tag in tags:
                tags[tag].setdefault(float(stamp), np.nan if depth == b"NA" else float(depth))
    return {tag.decode(): np.array(sorted(v.items())) for tag, v in tags.items()}


def clear(t, other):
    i = other.searchsorted(t)
    x = np.r_[-np.inf, other, np.inf]
    return (t - x[i] > 0.15) & (x[i + 1] - t > 0.15)


def valid_gaps(t):
    dt = np.diff(t)
    return (dt >= 0.25) & (dt <= 2.50)


def measure(t, z, keep, end):
    """Only original intervals supply numbers. Screened variants supply one flag."""
    if len(t) < 8 or not np.isfinite(z).all():
        return None, False
    valid = valid_gaps(t)
    if valid.sum() < 6:
        return None, False
    lo, mid, hi = np.percentile(np.log(np.diff(t)[valid]), [25, 50, 75])
    features = [hi - lo, mid, np.median(z), (z[-1] - z[0]) / (t[-1] - t[0]),
                len(t), valid.sum(), end - t[-1]]
    # Six valid adjacent intervals also imply six valid intervals allowing joins.
    both = keep.sum() >= 8 and (valid & keep[:-1] & keep[1:]).sum() >= 6
    return features, both


def pair_rows(a, b, label, counts):
    """Index both streams once, using half-open windows on the left tag's clock."""
    tracks = (a, b)
    flags = [clear(x[:, 0], y[:, 0]) for x, y in ((a, b), (b, a))]
    free = [s[ok, 0] for s, ok in zip(tracks, flags)]
    if min(map(len, free)) == 0:
        raise ValueError("No joint origin")
    start = max(t[0] for t in free)
    old = int((min(t[-1] for t in free) - start) // 30) if min(map(len, free)) >= 10 else 0
    n = 1 + int((min(a[-1, 0], b[-1, 0]) - start) // 30)
    edges = start + 30 * np.arange(n + 2)
    cuts = [s[:, 0].searchsorted(edges) for s in tracks]
    release = [s[:, 0].searchsorted(edges + 0.15) for s in tracks]
    counts["old grid"] += 2 * max(0, old - 1)
    counts["expanded grid"] += 2 * n

    def window(i, k, future):
        times, depths = tracks[i].T
        lo = (release if future else cuts)[i][k]
        hi = cuts[i][k+1]
        t = times[lo:hi]
        keep = flags[i][lo:hi]
        if not future and len(t):
            # Recalculate with no marks at/after release, then insert exactly there.
            other = tracks[1-i][:release[1-i][k+1], 0]
            j = other.searchsorted(edges[k] - 1)
            assert np.array_equal(clear(t, other[j:]), keep)
            assert np.array_equal(clear(t, np.r_[other[j:], edges[k+1]+0.15]), keep)
        return measure(t, depths[lo:hi], keep, edges[k+1])

    def earlier(i, k, lag):
        times, depths = tracks[i].T
        end = edges[k+1] - lag
        lo, hi = times.searchsorted([end - 30, end])
        stats, _ = measure(times[lo:hi], depths[lo:hi], flags[i][lo:hi], end)
        return np.nan if stats is None else stats[0]

    histories = [[], []]
    for k in range(n):
        past = [window(i, k, False) for i in range(2)]
        if any(x is None for x, _ in past):
            continue
        common = all(ok for _, ok in past)
        inside = k + 1 < old
        future = [window(i, k+1, True) for i in range(2)]
        counts["common past on old grid"] += 2 * (inside and common)
        for i in range(2):
            j = 1-i
            cue, own = past[i][0], past[j][0]
            y, ok_b = future[j]
            if y is None:
                counts["missing common" if common else "missing raw-only"] += 1
                counts[label[0] + (" missing common" if common else " missing raw-only")] += 1
                kind = "missing"
            elif not common:
                kind = "raw-only"
            elif not inside or not ok_b:
                kind = "other"
                counts["restored beyond old grid"] += int(not inside)
            elif not future[i][1]:
                kind = "A-only"
            else:
                kind = "kept"
            key = f"{label[0]}{label[1][i]}>{label[1][j]} k={k}"
            older = [earlier(i, k, lag) for lag in (2, 30)]
            histories[i].append((key, kind, own, cue, y, older))
    for direction in histories:
        widths = [item[3][0] for item in direction]
        # Rotate before removing rows with missing targets.
        for item, rotated in zip(direction, np.roll(widths, len(widths)//2)):
            key, kind, own, cue, y, older = item
            if y is not None:
                yield (key, kind, label[0]), own + cue + [rotated] + older + [y[0]]


def build(raw, stress):
    counts, rows = Counter(), []
    for day, pair, shift in PAIRS:
        x, y = (raw[day + who] for who in pair)
        if day == "sw15_078" and pair == "ac":
            y = y[y[:, 0] < 16346.25]
        if day == "sw15_078" and pair == "cd":
            x = x[x[:, 0] > 16346.25]
        rows.extend(pair_rows(x, y + [shift + stress, 0], (day, pair), counts))
    labels, values = zip(*rows)
    print(f"clock {stress:+d}s", {k: v for k, v in counts.items() if not k.startswith("sw")})
    if not stress:
        print("Missing outcomes by deployment: common / additional raw histories")
        for d in sorted(set(day for day, _, _ in PAIRS)):
            print(d, counts[d + " missing common"], counts[d + " missing raw-only"])
    return np.array(labels).T, np.array(values)


def predict(x, y, train, test, replacement=None):
    mu, sd = x[train].mean(0), x[train].std(0)
    z = (x - mu) / np.where(sd > 1e-12, sd, 1)
    design = z[train]
    intercept = y[train].mean()
    slope = np.linalg.solve(design.T @ design + np.eye(x.shape[1]),
                            design.T @ (y[train] - intercept))
    new = z[test]
    if replacement is not None:
        new[:, -1] = (replacement[test] - mu[-1]) / (sd[-1] if sd[-1] > 1e-12 else 1)
    return intercept + new @ slope, slope[-1]


def errors(data, groups, fit_on, rich=False, rotate=False, omit=None, lag=None, describe=False):
    # Seven B columns, seven A columns, rotated width, two earlier widths, target.
    base = data[:, :4] if not rich else np.column_stack((data[:, :7], data[:, 8:14]))
    extra = np.column_stack((base, data[:, 14 if rotate else 7]))
    y = data[:, -1]
    losses = np.full((len(y), 2), np.nan)
    for group in np.unique(groups):
        if group == omit:
            continue
        test = groups == group
        train = fit_on & ~test & (groups != omit)
        for j, x in enumerate((base, extra)):
            older = data[:, {2: 15, 30: 16}[lag]] if j and lag else None
            fitted, slope = predict(x, y, train, test, older)
            if j and describe:
                print(group, "A width coefficient per training SD", round(slope, 7))
            losses[test, j] = (fitted - y[test]) ** 2
    return losses


def gain(mse):
    return 100 * (1 - mse[1]/mse[0])


def summarize(groups, use, loss):
    means = [loss[use & (groups == g)].mean(0) for g in np.unique(groups[use])]
    return np.mean(means, axis=0), sum(gain(m) > 0 for m in means)


def show(label, groups, use, loss):
    mse, wins = summarize(groups, use, loss)
    print(f"{label:15} {use.sum():5} {mse[0]:.9f} {mse[1]:.9f} "
          f"{gain(mse):+.6f}%  {wins}/{len(np.unique(groups[use]))}")
    return gain(mse)


def additional_checks(data, groups, kept, restored, loss):
    """Post-score checks. Earlier widths replace the cue at test time only."""
    common = kept | restored
    match = np.isfinite(data[:, 15:17]).all(1)
    for options in ({}, {"lag": 2}, {"lag": 30}, {"rich": True}):
        current = errors(data, groups, kept, **options)
        if "rich" not in options:
            assert np.array_equal(current[:, 0], loss[:, 0])
        print("Fixed training rows, options", options)
        runs = {g: errors(data, groups, kept, omit=g, **options) for g in np.unique(groups)}
        for name, mask in (("restored", restored), ("common", common)):
            if "rich" not in options:
                mask = mask & match
            show(name, groups, mask, current)
            if "lag" in options:
                advantage = []
                for group in np.unique(groups):
                    take = mask & (groups == group)
                    advantage.append(gain(loss[take].mean(0)) - gain(current[take].mean(0)))
                print("  current minus earlier, points by group", np.round(advantage, 5))
            gains = [gain(summarize(groups, mask & (groups != g), err)[0]) for g, err in runs.items()]
            print("  omissions", np.round(gains, 6))


def audit(raw, stress=0):
    (keys, kind, day), data = build(raw, stress)
    kept = kind == "kept"
    restored = (kind == "A-only") | (kind == "other")
    if not stress:
        replay = show("replay", day, kept, errors(data, day, kept))
        if kept.sum() != 5000 or abs(replay - 0.497) > 0.001:
            raise ValueError("Resolve T-2458 discrepancy before interpreting")
    groups = np.where(day == "sw15_091", "sw15_090", day)
    loss = errors(data, groups, kept, describe=not stress)
    show("retained", groups, kept, loss)
    show("A-only", groups, kind == "A-only", loss)
    show("other", groups, kind == "other", loss)
    show("retained+A-only", groups, kept | (kind == "A-only"), loss)
    point = show("restored", groups, restored, loss)
    show("all common", groups, kept | restored, loss)
    omitted, support, union_omitted = [], [], []
    for g in np.unique(groups):
        sel = groups == g
        support.append((restored & sel).sum())
        refit = errors(data, groups, kept, omit=g)
        omitted.append(gain(summarize(groups, restored & ~sel, refit)[0]))
        union_omitted.append(gain(summarize(groups, (kept | restored) & ~sel, refit)[0]))
        if not stress:
            print(g, "omitting group", round(omitted[-1], 6), "counts", dict(Counter(kind[sel].tolist())))
            show("  retained", groups, sel & kept, loss)
            show("  restored", groups, sel & restored, loss)
            for tag, subset in (("kept", kept), ("restored", restored)):
                delta = loss[sel & subset, 0] - loss[sel & subset, 1]
                print(" ", tag, "worse, tied, better", (delta < 0).sum(),
                      (delta == 0).sum(), (delta > 0).sum())
    wins = summarize(groups, restored, loss)[1]
    result = "inconclusive"
    if len(support) == 7 and min(support) >= 10:
        result = "passed" if point >= 0.25 and wins >= 5 and min(omitted) > 0 else "failed"
    print("transport", result, "omission range", round(min(omitted), 6), round(max(omitted), 6))
    print("all common omissions", np.round(union_omitted, 6))
    if stress:
        return
    for mask in (kept, restored):
        indices = np.flatnonzero(mask)
        saved = loss[indices, 0] - loss[indices, 1]
        print("worse, tied, better", (saved < 0).sum(), (saved == 0).sum(), (saved > 0).sum())
        for idx in indices[[saved.argmin(), saved.argmax()]]:
            print(kind[idx], keys[idx], "squared errors", np.round(loss[idx], 8))
    additional_checks(data, groups, kept, restored, loss)
    all_rows = np.ones(len(groups), bool)
    for name, rich, rotate in (("raw", False, False), ("context", True, False),
                               ("rotated", True, True)):
        err = errors(data, groups, all_rows, rich, rotate)
        show(name, groups, all_rows, err)
        gains = [gain(summarize(groups, groups != g,
                                errors(data, groups, all_rows, rich, rotate, omit=g))[0])
                 for g in np.unique(groups)]
        print("  omissions", np.round(gains, 6))
        print("group gains", np.round([gain(err[groups == g].mean(0)) for g in np.unique(groups)], 5))


if __name__ == "__main__":
    stream = source(Path(sys.argv[1]))
    print(len(stream), "series,", sum(map(len, stream.values())), "unique marks")
    for offset in (0, -2, 2):
        audit(stream, offset)
