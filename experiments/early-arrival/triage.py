"""What source readings suffice to determine the sign of a small update?"""

import itertools
from collections import defaultdict

import numpy as np
from scipy.special import expit
from fractions import Fraction as F
from independent import generate

from continuous import S, envelope, source


def characterize(signs):
    unresolved = sum(s == "?" for s in signs.values())

    def split(indices):
        cells = defaultdict(set)
        for code, v in signs.items():
            cells["".join(code[i] for i in indices)].add(v)
        return {r: next(iter(v)) if len(v) == 1 else "?" for r, v in cells.items()}

    smallest = []
    for k in range(4):
        smallest = [
            [i + 1 for i in ix]
            for ix in itertools.combinations(range(3), k)
            if "?" not in split(ix).values()
        ]
        if smallest:
            break
    return dict(
        uncertain=unresolved,
        negative=[k for k, v in signs.items() if v == "-"],
        positive=sum(s == "+" for s in signs.values()),
        minimum_sets=smallest,
        one_reading={str(i + 1): split([i]) for i in range(3)},
    )


def refine(focus, beta, rest, discrete):
    stop, base, pool = focus
    h = S // 50
    ticks = list(range(3 * S, stop - S // 5 + 1, S // 5))

    def breaks(x):
        return sorted(
            {-h, h}
            | {
                off
                for t in ticks
                for off in (t - 4 * S // 5 - x[0], t - h - x[0], t - h - x[2])
                if -h <= off <= h
            }
        )

    def move(x, d):
        return tuple(a + d for a in x)

    nearby = [
        t for t in ticks if any(t - 16 * S - h <= x[0] < t + S // 5 + h for x in pool)
    ]
    frozen = rest + np.array(
        [envelope(base, t, beta, True)[2:4] for t in set(ticks) - set(nearby)]
    ).sum(axis=0)
    stack = [
        (a, c, 0, h, 0) for a, c in itertools.product(breaks(pool[0]), breaks(pool[2]))
    ]
    initial = len(stack)
    resolved = []
    while stack:
        a, c, b, r, depth = stack.pop()
        rows = base + [
            (0, move(pool[0], a), 0),
            (1, move(pool[1], b), r),
            (0, move(pool[2], c), 0),
        ]
        lo, hi = frozen + np.array(
            [envelope(rows, t, beta, True)[2:4] for t in nearby]
        ).sum(axis=0)
        if lo > 1e-8 or hi < -1e-8 or depth == 12:
            resolved.append((lo, hi, depth))
        else:
            assert r % 2 == 0
            stack.extend(
                (a, c, b + inc, r // 2, depth + 1) for inc in (-r // 2, r // 2)
            )
    lower = min(q[0] for q in resolved)
    upper = max(q[1] for q in resolved)
    assert lower - 1e-9 <= min(discrete) <= max(discrete) <= upper + 1e-9
    # Probe intermediate shifts using the independent Fraction reader and
    # event-first enumeration, never the interval evaluator.
    probe = []
    grid = [-h, -h // 2, 0, h // 2, h]
    for offsets in itertools.product(grid, repeat=3):
        moving = [(b, move(x, d), 0) for b, x, d in zip((0, 1, 0), pool, offsets)]
        entries = [(F(x[0], S), b, [F(i, S) for i in x]) for b, x, _ in base + moving]
        designs = generate(entries, 3, F(stop, S) - F(1, 5), F)
        x = np.array([r[1] for r in designs])
        y = np.array([r[2] for r in designs])
        p, q = expit(beta[:2] @ x.T)
        trial = rest.mean() + 2 * (y - p) @ (q - p)
        assert lower - 1e-9 <= trial <= upper + 1e-9
        probe.append(trial)
    return dict(
        initial_cells=initial,
        final_cells=len(resolved),
        depth=max(x[2] for x in resolved),
        lower=lower,
        upper=upper,
        trials=len(probe),
        probe_low=min(probe),
        probe_high=max(probe),
    )


def inspect_roles(root, out, beta, approved):
    fixed = defaultdict(list)
    shifted = defaultdict(list)
    for r in approved:
        shifted[r["code"]].append(r["slope"])
        if r["fixed"]:
            fixed[r["code"]].append(r["slope"])
    assert len(fixed) == len(shifted) == 27
    totals = {code: np.zeros(2) for code in fixed}
    rest = np.zeros(2)
    focus = None
    # Unlike the primary route, step through *all* ticks in each file.
    for k, stop, base, pool in source(root, out):
        if not k.startswith("sw143a"):
            continue
        active = k == "sw143a_Coda_2"
        if active:
            assert len(pool) == 3
            focus = (stop, base, pool)

        def contribution(added):
            a = b = 0.0
            for t in range(3 * S, stop - S // 5 + 1, S // 5):
                low, high = envelope(base + added, t, beta, True)[2:4]
                a += low
                b += high
            return np.array([a, b])

        base_only = contribution([])
        if not active:
            rest += base_only
        for code in totals:
            if active:
                added = [
                    (int(c == "B"), x, S // 50) for c, x in zip(code, pool) if c != "-"
                ]
                totals[code] += contribution(added)
            else:
                totals[code] += base_only
    for code, v in shifted.items():
        assert totals[code][0] - 1e-9 <= min(v) <= max(v) <= totals[code][1] + 1e-9
    results = {}
    for name, table in [("fixed", fixed), ("three", shifted), ("continuous", totals)]:
        signs = {
            k: ("+" if min(v) > 1e-8 else "-" if max(v) < -1e-8 else "?")
            for k, v in table.items()
        }
        results[name] = characterize(signs)
        results[name]["unresolved"] = [k for k, v in signs.items() if v == "?"]
    assert focus is not None
    narrow = refine(focus, beta, rest, shifted["ABA"])
    assert (
        totals["ABA"][0] - 1e-9
        <= narrow["lower"]
        <= narrow["upper"]
        <= totals["ABA"][1] + 1e-9
    )
    changed = {**totals, "ABA": (narrow["lower"], narrow["upper"])}
    results["refined"] = characterize(
        {
            k: ("+" if min(v) > 1e-8 else "-" if max(v) < -1e-8 else "?")
            for k, v in changed.items()
        }
    )
    results["ABA"] = narrow
    return results
