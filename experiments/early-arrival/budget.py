"""How many missing one-second opportunities can matter? Fixed risk sets only."""

import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
import itertools
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, may, s19a, probabilities
from evaluate import classification
from geometry import aggregate


def ordered(keys, times):
    # A window covering the first remaining point can be extended right up to
    # (but excluding) one second later. The next start is never in another stream.
    order = np.array(
        sorted(range(len(times)), key=lambda i: (keys[i], times[i])), dtype=int
    )
    points = [(keys[i], times[i]) for i in order]
    nxt = np.array([bisect_left(points, (s, t + U)) for s, t in points], int)
    return order, nxt


def sweep(index, weights, budget):
    order, nxt = index
    assert np.min(weights) >= -1e-12
    acc = np.r_[0.0, np.cumsum(np.maximum(0, weights[order]))]
    gain = acc[nxt] - acc[:-1]
    best = np.zeros_like(acc)
    for _ in range(budget):
        val = gain + best[nxt]
        best[:-1] = np.maximum.accumulate(val[::-1])[::-1]
        yield float(best[0])


def protect(index, weights, margin):
    before = 0.0
    for k, bound in enumerate(sweep(index, weights, 150), 1):
        if bound >= margin - 1e-8:
            return dict(
                guaranteed=k - 1, last_loss=before, first_uncertified=k, next_loss=bound
            )
        before = bound
    return dict(guaranteed=150, last_loss=before, first_uncertified=None)


def totals(p, z, f):
    e, o = aggregate_raw(p, z, f)
    cap = np.divide(e, e + o, out=np.zeros_like(e), where=e + o > 0)
    return (z[f] == 1).sum() - cap.sum(), float(o.sum() - (z[f] == 0).sum())


def aggregate_raw(p, z, f):
    return np.add.reduceat(p * (z == 1), f), np.add.reduceat(p * (z == 0), f)


def prices(p, z, f, rate):
    # If x of O disappears, the maximum increase of the cap is x/(e+o).
    # The linear term refunds rate*x. The changed winner needs a separate charge.
    _, e, o = aggregate(p, f, [z == 2, z == 1, z == 0])
    reciprocal = np.divide(1.0, e + o, out=np.zeros_like(e), where=e + o > 0)
    inverse = np.repeat(reciprocal, np.diff(np.r_[f, len(p)]))
    price = p * (z == 0) * (inverse - rate)
    price[f] += (z[f] == 1) + rate * (z[f] == 0)
    return np.maximum(0, price)


def opportunities(cases, z):
    index = defaultdict(list)
    for i, (key, time) in enumerate(zip(cases.idx, cases.times)):
        index[key].append((time, i))
    for entries in index.values():
        entries.sort()
    targets = sorted(
        (cases.dates[i], cases.idx[v], cases.times[v])
        for i, v in enumerate(cases.first)
        if z[v] == 1
    )
    point, group, update = [], [], []
    for k, (_, key, center) in enumerate(targets):
        t = center - U // 2
        # Only search moments (t,t+1] in this recording. Third at t+.3 s.
        rows = index[key]
        left = bisect_right(rows, (t, len(z)))
        r = bisect_right(rows, (t + U, len(z)))
        for v, j in rows[left:r]:
            label = 2 if v > t + 3 * U // 10 else 1
            if z[j] < label:
                point.append(j)
                group.append(k)
                update.append(label)
    return tuple(np.asarray(a, int) for a in (point, group, update))


def attack(p, z, f, options, rate, how):
    point, group, update = options
    n = int(group.max()) + 1
    assert n == (z[f] == 1).sum()
    sets = np.searchsorted(f, point, side="right") - 1
    sparse = point == f[sets]
    slot = group * len(f) + sets

    def table(v):
        return np.bincount(slot, weights=v, minlength=n * len(f)).reshape(n, -1)

    state = z.copy()
    chosen = np.zeros(n, bool)
    for k in range(n):
        if how == "greedy":
            e, o = aggregate_raw(p, state, f)
            old = state[point]
            new = np.maximum(old, update)
            a = e[None, :] + table(p[point] * ((new == 1).astype(int) - (old == 1)))
            b = o[None, :] - table(p[point] * ((old == 0) & (new > 0)))
            mass = a + b
            cap = np.divide(a, mass, out=np.zeros_like(a), where=mass > 1e-13)
            price = np.bincount(
                group,
                weights=sparse
                * ((old == 1).astype(int) - (new == 1) + rate * (old == 0)),
                minlength=n,
            )
            prior = price + (cap + rate * b).sum(axis=1)
            j = int(np.argmax(np.where(chosen, -np.inf, prior)))
        else:
            j = k if how == "forward" else n - 1 - k
        chosen[j] = True
        pos = point[group == j]
        state[pos] = np.maximum(state[pos], update[group == j])
        num, den = totals(p, state, f)
        if den <= 0 or num - rate * den <= 0:
            # Check the full union directly, including any overlaps.
            check = z.copy()
            take = chosen[group]
            np.maximum.at(check, point[take], update[take])
            assert np.array_equal(state, check)
            assert den > 0 and num - rate * den < -1e-8
            return dict(trains=k + 1, gap=num, excess=den, ratio=num / den)
    return {"trains": None}


def study(cases):
    z = classification(cases)
    p = probabilities(cases)
    f = cases.first
    index = ordered(cases.idx, cases.times)
    initial, den = totals(p, z, f)
    options = opportunities(cases, z)
    out = {"positive_excess": protect(index, p * (z == 0), den)}
    for name, t in [("half", 0.5), ("zero", 0)]:
        w = prices(p, z, f, t)
        guard = protect(index, w, initial - t * den)
        witnesses = {
            k: attack(p, z, f, options, t, k) for k in ("forward", "backward", "greedy")
        }
        hits = [r["trains"] for r in witnesses.values() if r["trains"] is not None]
        lower = min(guard["guaranteed"], out["positive_excess"]["guaranteed"])
        if hits:
            assert min(hits) > lower
        out[name] = dict(
            initial_margin=initial - t * den,
            protected=lower,
            bound=guard,
            witnesses=witnesses,
        )
    return out


def check():
    rng = np.random.default_rng(304)
    dp = loss = 0
    for n in range(1, 8):
        for _ in range(20):
            keys = rng.integers(0, 2, size=n).tolist()
            times = [int(v) * U // 2 for v in rng.integers(0, 6, size=n)]
            w = rng.integers(0, 11, size=n)
            windows = [
                (np.asarray(keys) == key) & np.array([t - U < x <= t for x in times])
                for key, t in zip(keys, times)
            ]
            for k, result in enumerate(sweep(ordered(keys, times), w, 3), 1):
                brute = max(
                    w[np.logical_or.reduce(combo)].sum()
                    for combo in itertools.combinations_with_replacement(windows, k)
                )
                assert result == brute
                dp += 1
    for n in (1, 2, 3, 4):
        p = np.arange(1, n + 1, dtype=float)
        p /= p.sum()
        f = np.array([0])
        for original in itertools.product(range(3), repeat=n):
            z = np.array(original)
            a, b = totals(p, z, f)
            for t in (0, 0.5, 1):
                w = prices(p, z, f, t)
                for new in itertools.product(*(range(q, 3) for q in original)):
                    r = np.array(new)
                    c, d = totals(p, r, f)
                    assert (a - t * b) - (c - t * d) <= w[z != r].sum() + 1e-12
                    loss += 1
    return dict(cover_cases=dp, margin_cases=loss)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    opt = cli.parse_args()
    result = {"tests": check()}
    for name, source in [("S19A", s19a), ("S04", may)]:
        r = study(source(opt.root))
        result[name] = r
        print(name, r, flush=True)
    (opt.out / "budget.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
