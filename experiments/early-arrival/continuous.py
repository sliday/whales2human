"""Independent May role check, using exact thresholds and conservative continuous envelopes."""

import argparse
import csv
import itertools
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from independent import maybook
from influence import deletions
from fractions import Fraction

# A common time unit for 60 kHz sample numbers, 20 ms, and binary worksheets.
S = 60000 * 2**64


def source(root, out):
    pool = {}
    with (out / "candidates-private.csv").open() as f:
        for r in csv.DictReader(f):
            k = r["record"]
            if r["review"] == "meta":
                pool[k] = []
            else:
                pool[k].append(
                    tuple(int(x) * (S // 60000) for x in r["samples"].split())
                )
    for key, item in maybook(root)[1].items():
        if not item["role"] or key in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        fixed = []
        for r in item["rows"]:
            if not r.times:
                continue
            times = [Fraction(t) * S for t in r.times]
            assert all(m.denominator == 1 for m in times)
            taps = []
            for v in times:
                if taps and int(v) <= taps[-1]:
                    break
                taps.append(int(v))
            fixed.append((int(r.focal), tuple(taps), 0))
        audio = soundfile.info(str(root / "S04" / (key + ".flac")))
        assert audio.samplerate == 60000
        stop = audio.frames * (S // 60000)
        uncertain = pool[key]
        for x in uncertain:
            assert x[0] >= S // 50 and x[-1] + S // 50 < stop
            assert all(abs(x[0] - y[0]) > S // 50 for b, y, _ in fixed if b)
        assert all(
            abs(x[0] - y[0]) > S // 25 for x, y in itertools.combinations(uncertain, 2)
        )
        yield key, stop, fixed, uncertain


def weights(out):
    older = np.load(out / "clock-private.npz")
    y = older["y"]

    def bfgs(x):
        def loss(b):
            v = x @ b
            return (
                (np.logaddexp(0, v) - y * v).sum() + 0.5 * (b[1:] @ b[1:]),
                x.T @ (expit(v) - y) + np.r_[0.0, b[1:]],
            )

        opt = minimize(
            loss, np.zeros(x.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-7}
        )
        assert abs(opt.jac).max() < 2e-5
        return opt.x

    a = np.r_[bfgs(older["train"][:, :-1]), 0.0]
    b = bfgs(older["train"])
    return np.array([a, b, b - a])


def logits(box, theta):
    bounds = np.array(box, dtype=float)
    low, high = bounds.T
    assert (low <= high).all()
    return (
        np.maximum(theta, 0) @ low + np.minimum(theta, 0) @ high,
        np.maximum(theta, 0) @ high + np.minimum(theta, 0) @ low,
    )


def loss_change(box, theta, ylo, yhi, derivative=False):
    # Bound q-p on a rectangle in (logit p, logit q - logit p).
    # For fixed difference the only interior extremum is at the symmetric logits.
    (l0, l1, dl), (r0, r1, dr) = logits(box, theta)

    def values(d):
        return [expit(z + d) - expit(z) for z in (l0, r0, max(l0, min(r0, -d / 2)))]

    p, r = expit(l0), expit(r0)
    q, s = expit(l1), expit(r1)
    delta = (min(values(dl)), max(values(dr)))
    if derivative:
        slopes = [
            2 * (y - z) * d for y in range(ylo, yhi + 1) for z in (p, r) for d in delta
        ]
        return min(slopes), max(slopes)
    results = []
    for y in range(ylo, yhi + 1):
        a, b = (2 * y - r - s, 2 * y - p - q)
        limits = [u * v for u in (a, b) for v in delta]
        straight = [(w - y) ** 2 - (z - y) ** 2 for w, z in ((p, s), (r, q))]
        results.extend(
            [max(min(limits), min(straight)), min(max(limits), max(straight))]
        )
    return min(results), max(results)


def envelope(rows, t, theta, derivative=False):
    """Min/max count and outer bounds on total contribution at one tick."""
    prior = sorted((x[0], x, h) for b, x, h in rows if b and x[0] + h < t)
    if not prior:
        return (0, 0, 0.0, 0.0, 0.0, 0.0)
    u, x, h = prior[-1]
    if t - u + h < S or t - u - h > 8 * S:
        return (0, 0, 0.0, 0.0, 0.0, 0.0)
    # A straddling B would exclude the tick if moved to its past.
    cross = any(u0[0] - j < t <= u0[0] + j for b, u0, j in rows if b)
    optional = cross or t - u - h < S or t - u + h > 8 * S
    age_lo = max(S, t - u - h)
    age_hi = min(8 * S, t - u + h)
    lo, hi = age_lo / S, age_hi / S
    if len(prior) >= 2:
        v, _, k = prior[-2]
        dg = u - v
        err = abs(2 * u - v - t)
        must = (
            dg - h - k >= 3 * S // 2
            and dg + h + k <= 8 * S
            and err + 2 * h + k <= S // 2
        )
        can = (
            dg + h + k >= 3 * S // 2
            and dg - h - k <= 8 * S
            and err - 2 * h - k <= S // 2
        )
    else:
        must = can = False
    history = [(1, 1), (math.log(lo), math.log(hi)), (lo, hi), (lo * lo, hi * hi)]
    for j in range(2, 8):
        history.append(
            (
                age_lo >= S * j and age_hi < S * (j + 1),
                age_hi >= S * j and age_lo < S * (j + 1),
            )
        )
    for back in (12, 3):
        counts = [
            sum(t - a + sgn * j <= S * back for a, _, j in prior) for sgn in (1, -1)
        ]
        history.append(tuple(map(math.log1p, counts)) if back == 12 else counts)
    minimum = sum(v + h < t for v in x)
    maximum = sum(v - h < t for v in x)
    assert 1 <= minimum <= maximum
    history.extend(
        [
            (math.log1p(minimum), math.log1p(maximum)),
            (
                max(0, min(3, (t - x[maximum - 1] - h) / S)),
                min(3, (t - x[minimum - 1] + h) / S),
            ),
            (must, can),
        ]
    )
    cue = known = ready = possible = False
    low = high = False
    for b, x, h in rows:
        if b:
            low |= x[0] - h >= t and x[0] + h < t + S // 5
            high |= x[0] + h >= t and x[0] - h < t + S // 5
        else:
            active = x[0] + h >= t - 4 * S // 5 and x[0] - h < t - S // 50
            certain = x[0] - h >= t - 4 * S // 5 and x[0] + h < t - S // 50
            cue |= active
            known |= certain
            possible |= active and len(x) >= 3 and x[2] - h < t - S // 50
            ready |= certain and len(x) >= 3 and x[2] + h < t - S // 50
    box = history + [(ready, possible), (known and not possible, cue and not ready)]
    a, b = loss_change(box, theta, int(low), int(high), derivative)
    # On E the baseline's G indicator must be zero. No repair can save more
    # than the baseline error. An upward-only repair cannot help a zero label.
    any_error = increase = 0.0
    if cue and not ready:
        left, right = logits(history + [(0, 0), (1, 1)], theta)
        increase = expit(-left[0]) ** 2 if high else 0.0
        any_error = max(increase, expit(right[0]) ** 2 if not low else 0.0)
    return (
        int(not optional),
        1,
        min(a, 0) if optional else a,
        max(b, 0) if optional else b,
        any_error,
        increase,
    )


def file_bounds(duration, base, pool, theta):
    h = S // 50
    # Work only on ticks with at least one possibly eligible last B.
    positions = set()
    for b, x, j in base + [(1, z, h) for z in pool]:
        if b:
            low = max(15, (x[0] + S - j + S // 5 - 1) // (S // 5))
            high = min(duration // (S // 5) - 1, (x[0] + 8 * S + j) // (S // 5))
            positions.update(i * (S // 5) for i in range(low, high + 1))
    ticks = sorted(positions)

    @lru_cache(maxsize=None)
    def at(t, near):
        return envelope(base + list(near), t, theta)

    def total(moves):
        return (
            np.array(
                [
                    at(
                        t,
                        tuple(
                            (b, x, j)
                            for b, x, j in moves
                            if t - 16 * S - j <= x[0] < t + S // 5 + j
                        ),
                    )
                    for t in ticks
                ]
            )
            .reshape(-1, 6)
            .sum(axis=0)
        )

    # The previous start can be at most 8+8 seconds old for the 'due' term.
    bounds = []
    exact = {}
    checks = 0
    for roles in itertools.product((-1, 0, 1), repeat=len(pool)):
        extra = [(b, x, h) for b, x in zip(roles, pool) if b != -1]
        outer = total(extra)
        bounds.append(outer)
        for shifts in itertools.product((-h, 0, h), repeat=len(extra)):
            moves = [
                (b, tuple(v + d for v in x), 0) for (b, x, _), d in zip(extra, shifts)
            ]
            lo, hi, small, large, any_error, increase = total(moves)
            assert any_error <= outer[4] + 1e-10 and increase <= outer[5] + 1e-10
            assert lo == hi and abs(small - large) < 1e-10
            assert (
                outer[0] <= lo <= outer[1]
                and outer[2] - 1e-10 <= small <= outer[3] + 1e-10
            )
            mn, mx = exact.get(int(lo), (math.inf, -math.inf))
            exact[int(lo)] = (min(mn, small), max(mx, large))
            checks += 1
    assert checks == 7 ** len(pool)
    a = np.array(bounds)
    return (
        np.array(
            [
                a[:, 0].min(),
                a[:, 1].max(),
                a[:, 2].min(),
                a[:, 3].max(),
                a[:, 4].max(),
                a[:, 5].max(),
                a[0, 4],
                a[0, 5],
                a[0, 0],
            ]
        ),
        exact,
        checks,
    )


def combine(items):
    states = {0: (0.0, 0.0)}
    for _, record, _ in items:
        result = {}
        for k, (a, b) in states.items():
            for j, (x, y) in record.items():
                r, s = result.get(k + j, (math.inf, -math.inf))
                result[k + j] = min(r, x + a), max(s, y + b)
        states = result
    limits = np.sum([v[0] for v in items], axis=0)
    n, m, x, y, any_cap, increase, orig_cap, orig_up, orig_n = limits
    assert n > 0
    return dict(
        clips=len(items),
        local_checks=sum(v[2] for v in items),
        attainable_counts=len(states),
        discrete_min=min(v[0] / k for k, v in states.items()),
        discrete_max=max(v[1] / k for k, v in states.items()),
        min_n=int(n),
        max_n=int(m),
        sum_lower=x,
        sum_upper=y,
        continuous_lower=x / (n if x < 0 else m),
        continuous_upper=y / (m if y < 0 else n),
        selective_upper=any_cap / n,
        upward_upper=increase / n,
        selective=orig_cap / orig_n,
        upward=orig_up / orig_n,
    )


def main(root, out):
    ref = json.loads((out / "omissions.json").read_text())["transfer"]["all"]["shift20"]
    theta = weights(out)
    by = {}
    per_clip = {}
    for name, duration, base, pool in source(root, out):
        f = file_bounds(duration, base, pool, theta)
        date = "2018-05-" + ("20" if name.startswith("sw140") else "23")
        by.setdefault(date, []).append(f)
        per_clip[name] = f
        print(name, len(pool), f[2], flush=True)
    results = {k: combine(v) for k, v in by.items()}
    results["combined"] = combine([f for rows in by.values() for f in rows])
    raw = np.load(out / "clock-private.npz")
    for k, h in results.items():
        old = ref[k]["brier"]
        h["fit_error"] = max(abs(h["discrete_" + t] - old[t]) for t in ("min", "max"))
        assert h["fit_error"] < 1e-7
        used = raw["dates"] == k if k != "combined" else np.ones(len(raw["ym"]), bool)
        original_err = (raw["ym"] - expit(raw["may_before"])) ** 2 * raw["test"][:, -1]
        assert abs(h["selective"] - original_err[used].mean()) < 1e-7
        assert abs(h["upward"] - (original_err * raw["ym"])[used].mean()) < 1e-7
        print(k, h, flush=True)
    deletions(out, per_clip, results, combine)
    (out / "continuous.json").write_text(
        json.dumps(results, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    opt = cli.parse_args()
    main(opt.root, opt.out)
