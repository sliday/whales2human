"""Rebuild outcomes by a sweep, refit pressure by BFGS and check the two windows directly."""

from collections import Counter
from itertools import pairwise
from pathlib import Path
import sys
import statistics

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import MAIN, S, read, table


def sweep(rec, flagged):
    calls = rec.calls
    fs = rec.rate2 / 2
    ticks = np.arange(len(rec.pressure)) * S / fs
    ends = np.maximum.accumulate([c.end for c in calls])
    for i, e in enumerate(ends):
        t = e + 5 * S
        if i + 1 < len(calls) and calls[i + 1].start <= t:
            continue
        lo, hi = t - 35 * S, t + 20 * S
        hist = [m for m in calls[: i + 1] if m.start >= lo]
        if len({m.role for m in hist}) < 2:
            continue
        if (
            not rec.bounds[0] <= lo < hi <= rec.bounds[1]
            or hi >= rec.last
            or lo <= rec.cut <= hi
        ):
            continue
        if any(
            a.bout + 1 < b.bout and lo < b.start and a.start < hi for a, b in pairwise(calls)
        ):
            continue
        if any(c.line in flagged and lo <= c.end and c.start <= hi for c in calls):
            continue
        if hi > ticks[-1]:
            continue
        span = rec.pressure[ticks.searchsorted(lo, "right") - 1 : ticks.searchsorted(hi) + 1]
        if not np.isfinite(span).all() or max(abs(np.diff(span))) > 5:
            continue
        d, d5, d30 = rec.pressure[ticks.searchsorted([t, e, e - 25 * S], "right") - 1].astype(
            float
        )
        outcome = {m.role for m in calls[i + 1 :] if m.start <= hi}
        cue = any(
            min(a.end, b.end) >= max(a.start, b.start) + 100000
            for a in hist
            if a.role
            for b in hist
            if not b.role
        )
        yield [d, d - d5, d - d30, int(d < 2)], int(bool(outcome)), int(len(outcome) == 2), cue


def check_pressure(streams, bad):
    groups = {k: list(sweep(streams[k], bad)) for k in MAIN}
    all_rows = [r for g in groups.values() for r in g]
    print("overlap versus both", dict(Counter((bool(q), b) for x, y, b, q in all_rows)))
    print(
        "risk versus any",
        dict(Counter((min(x[0], x[0] + 4 * x[1]) < 2, y) for x, y, b, q in all_rows)),
    )
    losses = []
    for key in MAIN:
        a = streams[key]
        train = [
            k
            for k in MAIN
            if abs((streams[k].day - a.day).days) > 1 and streams[k].wearer != a.wearer
        ]
        x, y, w = map(
            np.asarray,
            zip(*[(x, y, 1 / len(groups[k])) for k in train for x, y, *_ in groups[k]]),
        )
        z, v = map(np.asarray, zip(*[(x, y) for x, y, *_ in groups[key]]))
        w = w / w.mean()
        centre = np.average(x, axis=0, weights=w)
        scale = np.sqrt(np.average((x - centre) ** 2, axis=0, weights=w))
        scale[scale < 1e-8] = 1
        design = np.column_stack(((x - centre) / scale, np.ones(len(y))))

        def objective(theta):
            h = design @ theta
            val = w @ (np.logaddexp(0, h) - y * h) + 2.5 * (theta[:-1] @ theta[:-1])
            return val, design.T @ (w * (expit(h) - y)) + 5 * np.r_[theta[:-1], 0]

        fit = minimize(objective, np.zeros(5), method="BFGS", jac=True, options={"gtol": 1e-8})
        if max(abs(fit.jac)) > 1e-5:
            raise ArithmeticError("Check fit")
        base = logit((w @ y + 0.5) / (len(y) + 1))
        pred = np.column_stack(
            (np.full(len(z), base), ((z - centre) / scale) @ fit.x[:-1] + fit.x[-1])
        )
        losses.append(np.logaddexp(0, pred * (1 - 2 * v[:, None])).mean(0))
    print("constant, pressure", np.mean(losses, axis=0))


def centre(pairs):
    lags = [x - y for x, y in pairs]
    seed = max(lags, key=lambda m: sum(abs(m - t) < S / 2 for t in lags))
    good = [x for x in lags if abs(x - seed) < S / 2]
    if len(good) < 5:
        raise ValueError("Clock failed")
    return statistics.median(good)


def witness(streams, src, key, peer, line):
    a, b = streams[key], streams[peer]
    t = next(x.end for x in a.calls if x.line == line) + 5 * S
    if any(t - 5 * S <= x.start <= t + 20 * S for x in a.calls):
        raise ValueError("Expected a listed gap")
    # Individually screen complete earlier signatures on the first tag.
    pairs = []
    for u in a.calls:
        if u.start >= t - 55 * S or u.count != len(u.gaps) + 1 or min(u.gaps) <= 0:
            continue
        for v in b.calls:
            if v.count != u.count or len(v.gaps) != len(u.gaps) or min(v.gaps) <= 0:
                continue
            if max(abs(float(g) - float(h)) for g, h in zip(u.gaps, v.gaps)) < 0.002:
                pairs.append((u.start, v.start))
    before = centre(pairs)
    pairs = [(x, y) for x, y in pairs if y + before < t - 55 * S]
    estimates = [centre(pairs[:i] + pairs[i + 1 :]) for i in range(len(pairs))]
    secure = [
        v
        for v in b.calls
        if all(t + 2 * S < v.start + shift <= t + 18 * S for shift in estimates)
    ]
    s01 = [
        i
        for i, r in enumerate(src, 2)
        if r["REC"][:6] == "sw" + peer
        and any(abs(float(r["TsTo"]) * S - u.start) < 1000 for u in secure)
    ]
    main01 = [
        i
        for i, r in enumerate(src, 2)
        if r["REC"][:6] == "sw" + key and t < float(r["TsTo"]) * S <= t + 20 * S
    ]
    print(
        "example",
        key,
        line,
        peer,
        "S19A",
        [v.line for v in secure],
        "S01 other",
        s01,
        "main",
        main01,
        "leave-one clock spread seconds",
        np.ptp(estimates) / S,
    )


if __name__ == "__main__":
    repo, data, clicks = map(Path, sys.argv[1:])
    streams, bad = read(repo, data, clicks)
    check_pressure(streams, bad)
    src = table(
        data / "dialogues.csv",
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    )
    witness(streams, src, "078a", "078c", 1398)
    witness(streams, src, "090a", "090b", 2259)
