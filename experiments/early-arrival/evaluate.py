"""Audit how much empirical first-onset excess precedes prefix availability."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, may, s19a, probabilities
from geometry import aggregate, cell_stats, boundary


def classification(cases, k=3, lag=0, shift=0, reverse=False, old=False):
    """0 outside, 1 present but unavailable, 2 available. Lag in ms."""
    starts = {t: [marks[0] for marks, _ in s] for t, s in cases.other.items()}
    z = np.zeros(len(cases.times), np.int8)
    delay = lag * U // 1000
    for i, (key, time) in enumerate(zip(cases.idx, cases.times)):
        s = starts[key]
        t = time - shift * U
        if reverse:
            left = bisect_right(s, t)
            r = bisect_right(s, t + U)
        elif old:
            left = bisect_right(s, t - U)
            r = bisect_right(s, t)
        else:
            left = bisect_left(s, t - U)
            r = bisect_left(s, t)
        if left == r:
            continue
        z[i] = 1
        for marks, _ in cases.other[key][left:r]:
            age = abs(t - marks[0])
            if len(marks) >= k and marks[k - 1] - marks[0] + delay < age:
                z[i] = 2
                break
    return z


def displace(cases):
    """Move all outside rows by the same fraction around their own two-second cells."""
    n = len(cases.times)
    res = np.zeros((2, n))
    cells = defaultdict(list)
    size = 2 * U
    for key, seq in cases.other.items():
        for times, _ in seq:
            t = times[0]
            cells[key, t // size].append(
                (t % size, (times[2] - t if len(times) >= 3 else 2 * U) / U)
            )
    group = defaultdict(list)
    for j, (key, t) in enumerate(zip(cases.idx, cases.times)):
        group[key, t // size].append((j, (t % size) / U))
    deltas = (np.arange(100) + 0.5) / 50
    for (key, q), vals in group.items():
        idx, v = zip(*vals)
        now = np.array(v)[:, None]
        obs = np.zeros((len(vals), 100), bool)
        ready = obs.copy()
        for prev in (0, 1):
            for start, dur in cells[key, q - prev]:
                lag = now - ((start / U + deltas) % 2 - 2 * prev)
                ok = (lag > 0) & (lag <= 1)
                obs |= ok
                ready |= ok & (lag > dur)
        res[:, idx] = [obs.mean(1), ready.mean(1)]
    return res


def signs(daily):
    out = defaultdict(float)
    for d, value in daily.items():
        k = {
            "2015-04-01": "2015-03-31",
            "2015-04-10": "2015-04-07",
            "2016-05-13": "2016-05-12",
        }.get(d, d)
        out[k] += value
    v = list(out.values())
    return dict(
        groups=len(v),
        tail=sum(
            sum(x * s for x, s in zip(v, sgn)) >= sum(v) - 1e-12
            for sgn in itertools.product([-1, 1], repeat=len(v))
        )
        / 2 ** len(v),
    )


def assess(cases, p, z, full=False):
    f = cases.first
    g, a, b = aggregate(p, f, [z == 2, z == 1, z == 0])
    yg, ye = z[f] == 2, z[f] == 1
    info = cell_stats(a, g, b, yg, ye)
    if full:
        info["inhibit"] = boundary(g, a, b, info["joins"], 0, None)
        info["stimulate"] = boundary(g, a, b, info["joins"], 1, 3)

        def on(j):
            return cell_stats(a[j], g[j], b[j], yg[j], ye[j])

        info["date"] = {d: on(cases.dates == d) for d in sorted(set(cases.dates))}
        info["omit"] = {
            d: on(cases.dates != d)
            for d in sorted(set(cases.dates))
            if np.any(cases.dates != d)
        }
        info["signs"] = signs({d: v["log_gain"] for d, v in info["date"].items()})
    return info


def paired(cases, p, z, rev):
    f = cases.first
    before = (z == 1) & (rev == 0)
    future = (z == 0) & (rev == 1)
    a, b = (np.add.reduceat(p * v, f) for v in (before, future))
    keep = (before[f] | future[f]) & (
        np.add.reduceat((before | future).astype(int), f) >= 2
    )
    if not keep.any():
        return {"n": 0}
    pen = a[keep] / (a[keep] + b[keep])
    y = before[f][keep]
    gain = y * math.log(2) - np.log1p(pen)
    return dict(
        n=int(keep.sum()),
        observed=int(y.sum()),
        expected=pen.sum(),
        gain=gain.mean(),
        informative=int(((pen > 0) & (pen < 1)).sum()),
    )


def summarize(cases, name, extra=False):
    result = {"cohort": cases.stats}
    z = classification(cases)
    alt = classification(cases, old=True)
    future = classification(cases, reverse=True)
    result["original_window_observed"] = int(sum(alt[cases.first] > 0))
    result["ties_change"] = int(sum((alt[cases.first] > 0) != (z[cases.first] > 0)))
    tests = {
        "third": z,
        "first_gap": classification(cases, 2),
        "first_100": classification(cases, 1, 100),
        "third_100": classification(cases, 3, 100),
        "third_300": classification(cases, 3, 300),
        "grace": classification(cases, 3, -20),
        "shift": classification(cases, shift=8),
        "future": future,
    }
    if not extra:
        jit = displace(cases)
    for uniform in (False, True):
        p = probabilities(cases, uniform)
        label = "uniform" if uniform else "adjusted"
        r = {k: assess(cases, p, zz, k == "third") for k, zz in tests.items()}
        r["paired"] = paired(cases, p, z, future)
        if not extra:
            early = jit[0] - jit[1]
            r["coactivity"] = dict(
                joins=jit[0][cases.first].sum(),
                early=early[cases.first].sum(),
                early_excess=early[cases.first].sum() - p @ early,
                excess=jit[0][cases.first].sum() - p @ jit[0],
            )
        result[label] = r
        x = r["third"]
        print(
            name,
            label,
            x["n"],
            x["joins"],
            x["ready"],
            "excess, residual, share, LL",
            *(
                "%.6f" % x[v] if x[v] is not None else "NA"
                for v in ("excess", "residual", "share", "log_gain")
            ),
            "shift,future",
            "%.6f" % r["shift"]["log_gain"],
            "%.6f" % r["future"]["log_gain"],
            flush=True,
        )
    return result


def export(cases, out, name):
    z = classification(cases)
    p = probabilities(cases)
    f = cases.first
    g, a, b = aggregate(p, f, [z == 2, z == 1, z == 0])
    with (out / (name + "-events.csv")).open("w") as file:
        writer = csv.writer(file)
        writer.writerow(
            [
                "record",
                "date",
                "origin",
                "target",
                "members",
                "cell",
                "G",
                "E",
                "O",
                "fault",
            ]
        )
        for i, j in enumerate(f):
            writer.writerow(
                [
                    cases.idx[j],
                    cases.dates[i],
                    cases.origin[j],
                    cases.target[i],
                    cases.lens[i],
                    z[j],
                    g[i],
                    a[i],
                    b[i],
                    int(cases.fault[i]),
                ]
            )
    np.savez(
        out / (name + "-private.npz"), x=cases.x, first=f, p=p, z=z, dates=cases.dates
    )


def run(root, out):
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    for name, cases in [("S19A", s19a(root)), ("S04", may(root))]:
        export(cases, out, name)
        result[name] = summarize(cases, name)
        if np.any(cases.fault):
            result[name + "_clean"] = summarize(
                cases.select(~cases.fault), name + "_clean", True
            )
        rem = "sw061b" if name == "S19A" else "sw140b"
        sub = cases.select(
            (cases.dates != "2015-03-02") if name == "S19A" else (cases.tags != rem)
        )
        sub.stats = dict(n=len(sub.first), members=len(sub.x))
        result[name + "_drop"] = summarize(sub, name + "_drop", True)
    for k in ("extra", "without_two"):
        result[k] = summarize(may(root, k), k, True)
    (out / "frontier.json").write_text(
        json.dumps(
            result,
            indent=2,
            sort_keys=True,
            default=lambda v: v.item(),
            allow_nan=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    run(args.data, args.output)
