"""Locate the illustrated slow trains and replay the two 199c triggers from #378."""

import argparse
import csv
import sys
from hashlib import file_digest
from itertools import accumulate, combinations, pairwise
from pathlib import Path

import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from intervals import audit_columns

from experiments.slow_ascent import (
    ON,
    controls,
    locate,
    opportunities,
    prediction,
    read,
    training,
)

TABLE = HERE / "slow_clicks.csv"


def plots(path):
    with path.open("rb") as f:
        assert (
            file_digest(f, "sha256").hexdigest()
            == "867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4"
        )
    points = []
    ticks = [[], []]
    with pymupdf.open(path) as doc:
        for d in doc[108].get_drawings():
            r = d["rect"]
            kind = "".join(item[0] for item in d["items"])
            if kind == "cccc" and 5 <= r.width <= 5.5 and 1 < r.height < 10:
                points.append(((r.y0 + r.y1) / 2, (r.x0 + r.x1) / 2))
            if kind == "l" and r.width < 0.01 and 4 <= r.height <= 5:
                for axis, (lo, hi) in zip(ticks, [(278, 281), (541, 543)]):
                    if lo <= r.y0 <= hi:
                        axis.append(r.x0)
    assert list(map(len, ticks)) == [10, 9]
    rows = []
    for y, x in sorted(points):
        if not rows or y - rows[-1][0] > 1:
            rows.append((y, []))
        rows[-1][1].append(x)
    assert [len(r) for _, r in rows] == [15, 22, 16, 8, 4, 9]
    result = []
    for i, (_, r) in enumerate(rows):
        axis = ticks[int(i >= 4)]
        result.append(
            [
                (x - min(axis)) * 10 * (len(axis) - 1) / (max(axis) - min(axis))
                for x in sorted(r)
            ]
        )
    return result


def matches(t, x, e):
    # The same offset must work for every plotted point.
    def extend(ix, lo, hi):
        if len(ix) == len(x):
            yield ix
            return
        for i in range(ix[-1] + 1, len(t)):
            z = t[i] - x[len(ix)]
            if z > hi + e + 1e-8:
                break
            if z >= lo - e - 1e-8:
                yield from extend([*ix, i], max(lo, z - e), min(hi, z + e))

    for i, a in enumerate(t):
        z = a - x[0]
        yield from extend([i], z - e, z + e)


def alternatives(x):
    gaps = [b - a for a, b in pairwise(x)]
    yield list(accumulate(gaps[::-1], initial=0))
    for k in range(1, len(gaps)):
        yield list(accumulate(gaps[k:] + gaps[:k], initial=0))


def scan(t, x, e):
    fit = list(matches(t, x, e))
    decoys = sum(1 for r in alternatives(x) for _ in matches(t, r, e))
    return fit, decoys


def check_minutes(folder, ids, s, label):
    with (folder / "spermwhale_sonar_state_series.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    for num, suffix in enumerate("abc", 2):
        tag = "sw05_199" + suffix
        marks = {
            round(float(r["sfromtot"]) * 1000): int(r["buzz"])
            for r in rows
            if r["tagid"] == tag
        }
        starts = np.sort(np.rint(1000 * s[(ids == num) & (label == b"BUZZ")]))
        t = np.array(list(marks))
        actual = np.array(list(marks.values()))
        inner = np.isin(t - 60000, t) & np.isin(t + 60000, t)
        for shift in [-6000, 0, 6000]:
            left = np.searchsorted(starts, t + shift)
            right = np.searchsorted(starts, t + shift + 60000)
            wrong = actual != (right > left)
            if shift == 0:
                print("buzz", tag, len(t), wrong.sum())
            print("interior", shift, inner.sum(), wrong[inner].sum())


def full(path, rows, folder):
    ids, s, _, duration, label, _ = audit_columns(path)
    check_minutes(folder, ids, s, label)
    times = [sorted(s[(ids == i) & (label == b"SC")].tolist()) for i in range(1, 45)]
    assert list(map(len, times[:4])) == [340, 36, 38, 84]
    for t, minimum in zip(times[1:3], (6.1, 6.6)):
        for e in [0.1, 1]:
            keep = []
            for u in t:
                if not keep or u - keep[-1] >= (minimum - 0.05) * 0.9998 - 2 * e - 1e-8:
                    keep.append(u)
            print("minimum", len(t), e, len(keep))
    more = (ids == 1) & (label == b"SC") & (duration > 0)
    for t in [times[0], sorted(times[0] + (s[more] + duration[more]).tolist())]:
        for e in [0.05, 0.1, 0.25, 0.5, 1]:
            print(
                "196a",
                len(t),
                e,
                [
                    len(list(matches(t, x, e)))
                    for x in [*rows[4:], sorted(rows[4] + rows[5])]
                ],
            )
    for drop in combinations(range(9), 2):
        part = [u for j, u in enumerate(rows[5]) if j not in drop]
        for ix in matches(times[0], part, 0.10):
            print("196a omit", drop[0] + 1, drop[1] + 1, "ranks", *[j + 1 for j in ix])
    for e in [0.1, 0.25, 0.5]:
        for i, x in enumerate(rows[:4], 1):
            pairs = [
                scan(t, x, e)
                for k, t in enumerate(times)
                if k != 3 and len(t) >= len(x)
            ]
            print(
                "other lists",
                e,
                i,
                len(pairs),
                sum(len(a) for a, b in pairs),
                sum(b for a, b in pairs),
            )
    return times[3]


def anchors(t, rows):
    chosen = []
    for i, x in enumerate(rows[:4], 1):
        for e in [0.05, 0.1, 0.25, 0.5, 1]:
            fit, bad = scan(t, x, e)
            print("row", i, e, len(fit), bad)
            if e == 0.1 and len(fit) == 1 and not bad:
                ix = fit[0]
                err = np.ptp([t[k] - u for k, u in zip(ix, x, strict=True)]) / 2
                omit = [list(matches(t, x[:j] + x[j + 1 :], e)) for j in range(len(x))]
                print(
                    "ranks / error / unique omissions",
                    ix[0] + 1,
                    ix[-1] + 1,
                    len(ix),
                    round(float(err), 6),
                    sum(v == [ix[:j] + ix[j + 1 :]] for j, v in enumerate(omit)),
                )
                chosen.append((t[ix[0]], t[ix[-1]]))
    return chosen


def evaluate(title, times, truth, data, train, flat=False):
    groups = [[], []]
    assert all(min(data["c"]) * 60 <= t <= max(data["c"]) * 60 for t in times)
    for k in "ab":
        choices, reasons = opportunities("c", k, data, flat)
        minutes = [int(np.ceil((s + 120 + ON["c"] - ON[k]) / 60)) for s in times]
        for i, m in enumerate(minutes):
            delta = 60 * m + ON[k] - ON["c"] - truth[i, 0]
            if m not in choices:
                print(title, k, m, round(float(delta), 2), reasons.get(m, "outside"))
                continue
            near = controls(choices, m, minutes)
            assert len(near) == 5
            if title in {"pixel0", "first0"}:
                print("recipient/caller phase and controls", *choices[m][1], *near)
            v, _ = prediction(data[k], m, train)
            z = np.mean([prediction(data[k], p, train)[0][2] for p in near])
            print(
                title, k, m, round(float(delta), 2), *v[:3].round(3), round(float(z), 3)
            )
            groups[i].append([*v[:3], z])
    means = [np.mean(g, axis=0) for g in groups if g]
    print(title, "mean", len(means), *np.mean(means, axis=0).round(4))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--archive", type=Path)
    cli.add_argument("--write", type=Path)
    args = cli.parse_args()
    rgb, data = read(args.folder)
    rows = plots(args.folder / "thesis.pdf")
    if args.archive:
        t = full(args.archive, rows, args.folder)
        text = "rank,sfromtot_s\n" + "".join(f"{i},{v}\n" for i, v in enumerate(t, 1))
        if args.write:
            with args.write.open("x") as f:
                f.write(text)
        else:
            assert text == TABLE.read_text()
    else:
        if args.write:
            cli.error("--write requires --archive")
        with TABLE.open("rb") as f:
            assert (
                file_digest(f, "sha256").hexdigest()
                == "d05f77b6de3a2962c593a9514679d9fbd916a8565af4493cbe0c15a329255327"
            )
        ranks, t = np.loadtxt(TABLE, delimiter=",", skiprows=1).T
        assert np.array_equal(ranks, np.arange(1, 85)) and np.all(np.diff(t) > 0)
        t = t.tolist()
    identified = anchors(t, rows)
    marks = locate(rgb, data)["c"]
    train = training(data)
    left = np.array([s for _, s, _ in marks])
    truth = np.array(
        [
            min(pair for pair in identified if s <= pair[0] <= s + span * width)
            for (_, s, width), span in zip(marks, [10, 7], strict=True)
        ]
    )
    assert np.all(truth[:, 1] - truth[:, 0] < 120)
    print("identified times", truth)
    for s in left:
        issue = 60 * np.ceil((s + 120 + ON["c"] - ON["a"]) / 60) + ON["a"] - ON["c"]
        print("earlier SC", *[sum(s - pad <= v <= issue for v in t) for pad in (0, 60)])
    for n in [0, 6, 7]:
        evaluate(f"pixel{n}", left + n * marks[0][2], truth, data, train)
    for delay in [0, -1, 1, -10, 10, -60, 60]:
        evaluate(f"first{delay}", truth[:, 0] + delay, truth, data, train)
    evaluate("last", truth[:, 1], truth, data, train)
    evaluate("exclude-rising", truth[:, 0], truth, data, train, True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
