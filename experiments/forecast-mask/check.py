"""Recount T-2568 from source via bisection, hand quartiles and augmented least squares."""
from bisect import bisect_left as lower
from hashlib import file_digest
from math import floor, isfinite, log, nan
from pathlib import Path
import re
from statistics import median
import sys

import numpy as np


PLAN = Path(__file__).with_name("plan.md").read_text(encoding="utf-8")
PAIRS = re.findall(r'^\| (\d{4}-\d\d-\d\d) \| (sw\w+) \| (sw\w+) \| ([\d.]+) \|$', PLAN, re.M)


def read(src):
    with src.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() not in PLAN or len(PAIRS) != 10:
            raise ValueError("Check plan and source version")
    records = {k.encode(): {} for _, a, b, _ in PAIRS for k in (a, b)}
    with src.open("rb") as stream:
        hdr = [s.strip(b'"') for s in next(stream).split()]
        tag, sss, depth = [hdr.index(s) - len(hdr) for s in (b'tag', b'sss', b'z')]
        for line in stream:
            parts = line.split()
            name = parts[tag].strip(b'"')
            if name in records:
                z = nan if parts[depth] == b'NA' else float(parts[depth])
                records[name].setdefault(float(parts[sss]), z)
    return {k.decode(): sorted(rows.items()) for k, rows in records.items()}


def untouched(x, other):
    i = lower(other, x)
    return (i == 0 or x - other[i-1] > .15) and (i == len(other) or other[i] - x > .15)


def width(gaps):
    values = sorted(log(x) for x in gaps)

    def q(part):
        i, f = divmod((len(values) - 1) * part, 4)
        return ((4 - f) * values[i] + f * values[i+1]) / 4

    return q(3) - q(1)


def window(times, depth, mask, start, stop):
    lo, hi = lower(times, start), lower(times, stop)
    ids = list(range(lo, hi))
    if len(ids) < 8 or not all(isfinite(depth[i]) for i in ids):
        return None, None

    def gaps(indices, adjacent=False):
        for a, b in zip(indices, indices[1:]):
            d = times[b] - times[a]
            if .25 <= d <= 2.5 and (not adjacent or b == a + 1):
                yield d

    raw = list(gaps(ids))
    intact = width(raw) if len(raw) >= 6 else None
    keep = [i for i in ids if mask[i]]
    adjacent = list(gaps(keep, True))
    # All adjacent intervals also occur in both the joined and the raw list.
    if len(keep) < 8 or len(adjacent) < 6:
        return None, intact
    joined = list(gaps(keep))
    a, b = keep[0], keep[-1]
    x = [width(joined), median(map(log, joined)), median(depth[i] for i in keep),
         (depth[b] - depth[a]) / (times[b] - times[a])]
    return (x, width(adjacent)), intact


def opportunities(data):
    for date, left, right, diff in PAIRS:
        a = [(x, z) for x, z in data[left] if left != "sw15_078c" or x > 16346.25]
        b = [(x + float(diff), z) for x, z in data[right] if right != "sw15_078c" or x < 16346.25]
        ts, zs = zip(*(tuple(zip(*rows)) for rows in (a, b)))
        flag = [[untouched(x, ts[1-i]) for x in ts[i]] for i in (0, 1)]
        if min(map(sum, flag)) < 10:
            continue
        origin = max(t[m.index(True)] for t, m in zip(ts, flag))
        last = min(t[-1 - m[::-1].index(True)] for t, m in zip(ts, flag))
        tracks = list(zip(ts, zs, flag))
        for k in range(floor((last - origin) / 30) - 1):
            t = origin + 30 * (k + 1)
            past = [window(*r, origin + 30*k, t)[0] for r in tracks]
            if None in past:
                continue
            after = [window(*r, t + .15, origin + 30*(k+2)) for r in tracks]
            for i, (future, intact) in enumerate(after):
                if intact is None:
                    continue
                x = past[i][0] + past[1-i][0][:1]
                matched = future is not None and after[1-i][0] is not None
                j, c = (future[0][0], future[1]) if matched else (nan, nan)
                yield date, x, [j, c, intact]


def verify(dates, x, y):
    scores = []
    for day in sorted(set(dates)):
        test = dates == day
        fit = x[~test]
        sd = fit.std(axis=0)
        v = (x - fit.mean(axis=0)) / np.where(sd > 1e-12, sd, 1)

        def solve(n):
            design = np.column_stack((np.ones(len(x)), v[:, :n]))
            matrix = np.vstack((design[~test], np.eye(n+1)[1:]))
            coef = np.linalg.lstsq(matrix, np.r_[y[~test, 0], np.zeros(n)], rcond=None)[0]
            return (design[test] @ coef)[:, None]

        losses = (y[test] - solve(4))**2
        savings = losses - (y[test] - solve(5))**2
        scores.append([losses[:, 0].mean(), *savings.mean(axis=0)])
    avg = np.mean(scores, axis=0)
    return 100 * avg[1:] / avg[0]


if __name__ == "__main__":
    days, features, targets = map(np.asarray, zip(*opportunities(read(Path(sys.argv[1])))))
    both = np.isfinite(targets[:, 0])
    np.testing.assert_equal([len(days), both.sum()], [6126, 5000])
    grouped = np.where(days == "2015-04-01", "2015-03-31", days)
    for dates, expected in [(days, [1.882922, -1.289793, -1.208213, -.103230]),
                            (grouped, [2.004476, -1.516361, -1.398017, -.101110])]:
        fixed = verify(dates[both], features[both], targets[both])
        direct = verify(dates, features, targets[:, 2:])
        actual = np.r_[fixed, direct]
        np.testing.assert_allclose(actual, expected, atol=1e-6, rtol=0)
        print(len(set(dates)), "groups. J C I (points), wider refit (%)", actual)
