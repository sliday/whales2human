"""Effects of adding detector candidates. Attribution remains unresolved."""

import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import U, may, probabilities, sheets, prefix
from joint import choices, worst
from evaluate import classification
from geometry import aggregate, cell_stats
from stress import interval_sets
from clock import STEP, fit, one_record
from calibration import decomposition, shrink


def candidates(out):
    found, length = {}, {}
    with (out / "candidates-private.csv").open() as f:
        for r in csv.DictReader(f):
            key, mark = r["record"], r["review"]
            if mark == "meta":
                found[key] = []
                length[key] = int(r["frames"]) * U // 60000
            else:
                # U has no factor 3. Round down once, to < 3e-42 s on this clock.
                # Non-integer thirds cannot coincide with the 200 ms grid.
                x = tuple(int(a) * U // 60000 for a in r["samples"].split())
                assert len(x) >= 4 and x[0] >= 0 and x[-1] < length[key]
                found[key].append((mark, x))
    assert len(found) == 19
    return found, length


def possible(cases, pool, base_width, add_width):
    # Original and additional marks vary separately. Additional marks are optional.
    old = interval_sets(cases, base_width)
    a = old.copy()
    h = add_width * U // 1000
    for j, (file, t) in enumerate(zip(cases.idx, cases.times)):
        for marks in pool[file]:
            if marks[0] + h >= t - U and marks[0] - h < t:
                if marks[2] - h < t:
                    a[2, j] = True
                if marks[2] + h >= t and (old[0, j] or old[1, j]):
                    a[1, j] = True
    return a


def relaxed(p, first, a):
    # For a fixed winning class, allowing different copies to disagree can
    # only make the stress test more severe than any coherent role assignment.
    n, d = choices(p, first, a)
    lo = int((~a[0, first]).sum()) - np.sum(p * (a[1] | a[2]))
    b = worst(n, d, 0)
    ratio = None
    if b >= 0 and lo > 1e-9:
        left, r = 0.0, 1.0
        for _ in range(55):
            mid = (left + r) / 2
            if worst(n, d, mid) >= 0:
                left = mid
            else:
                r = mid
        ratio = left
    return dict(
        excess_lower=lo, gap_lower=b, half_margin=worst(n, d, 0.5), ratio_floor=ratio
    )


def insert(cases, z, pool):
    new = z.copy()
    for j, (file, t) in enumerate(zip(cases.idx, cases.times)):
        for marks in pool[file]:
            if t - U <= marks[0] < t:
                new[j] = max(new[j], 1 + int(marks[2] < t))
    return new


def risk(root, pools):
    cases = may(root)
    assert set(pools) == set(cases.other)
    f = cases.first
    z = classification(cases)
    out = {}
    for title, accept in [("yes", "y"), ("accepted", "yp"), ("all", "ypns")]:
        pool = {
            name: [m for k, m in rows if k in accept] for name, rows in pools.items()
        }
        labels = insert(cases, z, pool)
        sub = dict(
            n=sum(map(len, pool.values())),
            changed=int((labels != z).sum()),
            changed_winners=int((labels[f] != z[f]).sum()),
            E_to_G=int(((labels[f] == 2) & (z[f] == 1)).sum()),
        )
        pos = {
            (u, v): possible(cases, pool, u, v) for u, v in ((0, 0), (0, 20), (20, 20))
        }
        assert np.all(pos[0, 0][labels, np.arange(len(labels))])
        assert np.all(pos[0, 0] <= pos[0, 20]) and np.all(pos[0, 20] <= pos[20, 20])
        for name, uniform in (("adjusted", False), ("uniform", True)):
            p = probabilities(cases, uniform)
            g, a, b = aggregate(p, f, [labels == 2, labels == 1, labels == 0])
            table = cell_stats(a, g, b, labels[f] == 2, labels[f] == 1)
            sub[name] = dict(insert_all=table)
            for (u, v), arr in pos.items():
                item = relaxed(p, f, arr)
                if item["ratio_floor"] is not None:
                    assert item["ratio_floor"] <= table["share"] + 1e-8
                sub[name][f"old{u}_add{v}"] = item
        out[title] = sub
    return out


def extremes(rows, score):
    # One row per recording, one possible (tick, event, gain1, gain2) vector
    # per local scenario. Select a single scenario per recording.
    assert sum(r[:, 0].min() for r in rows) > 0
    result = {}
    for sign, name in [(1, "min"), (-1, "max")]:

        def pick(lam):
            return np.array(
                [r[np.argmin(sign * (r[:, score] - lam * r[:, 0]))] for r in rows]
            ).sum(axis=0)

        y = pick(0)
        for _ in range(50):
            ratio = y[score] / y[0]
            x = pick(ratio)
            if abs(x[score] - ratio * x[0]) < 1e-11:
                break
            y = x
        assert abs(x[score] - ratio * x[0]) < 1e-10
        result[name] = float(ratio)
        result[name + "_n"] = int(y[0])
        result[name + "_events"] = int(y[1])
    return result


def panel(rows):
    num = math.prod(len(x) for x in rows)
    baseline = np.array([r[0] for r in rows]).sum(0)
    out = dict(
        assignments=num,
        profiles=sum(map(len, rows)),
        n=int(baseline[0]),
        events=int(baseline[1]),
    )
    for j, title in [(2, "brier"), (3, "nats")]:
        out[title] = dict(original=baseline[j] / baseline[0], **extremes(rows, j))
    out["shrink"] = shrink(rows)
    if num <= 500000:
        table = np.zeros((1, 6))
        for r in sorted(rows, key=len):
            table = (table[:, None, :] + r[None, :, :6]).reshape(-1, 6)
        assert (
            abs(out["shrink"]["min_zero"] - np.min(table[:, 4] / table[:, 5])) < 1e-10
        )
        for j, title in [(2, "brier"), (3, "nats")]:
            ratios = table[:, j] / table[:, 0]
            assert (
                max(
                    abs(out[title][k] - v)
                    for k, v in [("min", ratios.min()), ("max", ratios.max())]
                )
                < 1e-12
            )
        out["cross_checked"] = num
    return out


def replay_grid(root, out, pools, length):
    stored = np.load(out / "clock-private.npz", allow_pickle=False)
    betas = [fit(stored["train"][:, :j], stored["y"]) for j in (-1, None)]
    old = {
        k: stored[k]
        for k in ("record", "ticks", "test", "ym", "may_before", "may_after")
    }
    eligible = {
        f["stem"]: f
        for f in sheets(root)
        if f["stem"] in pools and f["stem"] not in ("sw140b_Coda_27", "sw143a_Coda_8")
    }
    assert len(eligible) == 17
    cache = {}

    def local(key, records):
        entry = eligible[key]
        if key not in cache:
            b, a = [
                [
                    prefix(sorted(r["times"]))
                    for r in entry["rows"]
                    if r["focal"] == k and r["times"]
                ]
                for k in (1, 0)
            ]
            cache[key] = (b, a, {})
        b, a, memo = cache[key]
        if records in memo:
            return memo[records]
        full_b = b + [q for kind, q in records if kind == "B"]
        full_a = a + [q for kind, q in records if kind == "A"]
        obs = one_record(full_b, full_a, 3 * U, length[key] - STEP, entry["date"], key)
        if not obs:
            assert records or not (old["record"] == key).any()
            return (
                0,
                0,
                0.0,
                0.0,
                0.0,
                0.0,
                len(full_a) - len(a),
                len(full_b) - len(b),
            )
        idx, _, _, h, c, y, _ = map(np.asarray, zip(*obs))
        x = np.column_stack((h, c[:, 1, :]))
        left = x[:, :-1] @ betas[0]
        right = x @ betas[1]
        if not records:
            use = old["record"] == key
            for a0, b0 in [
                (old["ticks"][use], idx),
                (old["test"][use], x),
                (old["ym"][use], y),
            ]:
                assert np.array_equal(a0, b0)
            assert np.max(abs(old["may_before"][use] - left)) < 1e-8
            assert np.max(abs(old["may_after"][use] - right)) < 1e-8
        diff = np.sum((expit(left) - y) ** 2 - (expit(right) - y) ** 2)
        gain = np.sum(
            np.logaddexp(0, left) - np.logaddexp(0, right) - y * (left - right)
        )
        step = expit(right) - expit(left)
        linear = 2 * step @ (y - expit(left))
        square = step @ step
        assert abs(linear - square - diff) < 1e-10
        memo[records] = (
            len(obs),
            int(sum(y)),
            float(diff),
            float(gain),
            linear,
            square,
            len(full_a) - len(a),
            len(full_b) - len(b),
        )
        return memo[records]

    result = {}
    for title, accept in [("accepted", "yp"), ("all", "ypns")]:
        section = {}
        for delays in ((0,), (-20, 0, 20)):
            data = {}
            count = 0
            for name, entry in eligible.items():
                options = []
                for mark, ts in pools[name]:
                    if mark not in accept:
                        continue
                    count += 1
                    choices = [None]
                    for d in delays:
                        m = tuple(v + d * U // 1000 for v in ts)
                        if m[0] >= 0 and m[-1] < length[name]:
                            choices.extend([("A", m), ("B", m)])
                    options.append(choices)
                assert math.prod(len(r) for r in options) <= 100000
                profiles = np.array(
                    [
                        local(name, tuple(v for v in scenario if v))
                        for scenario in itertools.product(*options)
                    ]
                )
                data.setdefault(entry["date"], []).append(profiles)
            stats = {k: panel(t) for k, t in data.items()}
            stats["combined"] = panel([r for day in data.values() for r in day])
            assert stats["combined"]["n"] == 4756
            stats["finds"] = count
            section["fixed" if len(delays) == 1 else "shift20"] = stats
        result[title] = section
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    opt = cli.parse_args()
    pools, length = candidates(opt.out)
    matched = risk(opt.root, pools)
    for k, t in matched.items():
        print(
            k,
            t["n"],
            t["adjusted"]["insert_all"]["share"],
            t["adjusted"]["old0_add0"],
            flush=True,
        )
    transfer = replay_grid(opt.root, opt.out, pools, length)
    work = decomposition(np.load(opt.out / "clock-private.npz"))
    (opt.out / "calibration.json").write_text(
        json.dumps(work, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    for pool, data in transfer.items():
        for mode, panels in data.items():
            for k, e in panels.items():
                if isinstance(e, dict):
                    print(
                        pool,
                        mode,
                        k,
                        e["assignments"],
                        e["brier"]["min"],
                        e["brier"]["max"],
                    )
    (opt.out / "omissions.json").write_text(
        json.dumps(
            dict(matched=matched, transfer=transfer),
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    )
