"""Post-score upper bound, partner swaps and a time-domain calculation."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
from math import lcm
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rough as r


def ceiling(x, w, n):
    # One threshold; it must satisfy the first n negative columns separately.
    t = max(r.bound(zip(x[:, j], w, strict=True)) for j in range(1, n + 1))

    def mass(col, inclusive=False):
        return sum(
            p for v, p in zip(col, w, strict=True) if (v >= t if inclusive else v > t)
        )

    rates = [mass(col) for col in x.T]
    assert 10 * max(rates[1 : n + 1]) <= sum(w)
    assert 10 * max(mass(col, True) for col in x.T[1 : n + 1]) > sum(w)
    return t, rates


def rank(x, w, keys, level):
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        groups[key[:level]].append(i)
    left = right = Fraction()
    for group in groups.values():
        pos = Counter()
        neg = Counter()
        for i in group:
            pos[x[i, 0]] += w[i]
            neg[x[i, 3]] += w[i]
        mass = sum(pos.values())
        echo = sorted(neg)
        cumulative = list(accumulate((neg[v] for v in echo), initial=0))
        count = sum(
            p * (cumulative[bisect_left(echo, s)] + cumulative[bisect_right(echo, s)])
            for s, p in pos.items()
        )
        left += Fraction(count, 2 * mass)
        # Reverse the integration: walk ascending scores, counting wins for echoes.
        below = 0
        loss = 0
        for s in sorted(pos.keys() | neg.keys()):
            loss += neg[s] * (2 * below + pos[s])
            below += pos[s]
        right += mass - Fraction(loss, 2 * mass)
    assert left == right
    return [float(t / sum(w)) for t in (left, right)]


def complement(z):
    u, v = z[..., :-2, :], z[..., 2:, :]
    dot = np.sum(u.conj() * v, axis=-1)
    den = (np.sum(abs(u) ** 2, axis=-1) * np.sum(abs(v) ** 2, axis=-1)).sum(axis=-1)
    return 1 - (abs(dot) ** 2).sum(axis=-1) / den


def check(items, keys, w, z):
    # Share verified isolated windows, not the choice of carrier or frequency shifts.
    # Construct all five arms on a zero-extended time axis, then transform.
    loc = {k: i for i, k in enumerate(keys)}
    assert len(loc) == len(keys)
    counts = Counter(k[0] for k, _ in items)
    for (rec, i, j), pair in items:
        sides = []
        for side in pair:
            donors = []
            for k, signal in side:
                x = np.pad(signal, ((0, 240), (0, 0)))
                norm = np.sqrt(np.sum(abs(np.fft.fft(x, axis=0)[12:101]) ** 2))
                donors.append((k, x / norm, norm))
            sides.append(donors)
        for l, h in product(*sides):
            first = 0 if l[2] >= h[2] else 1
            (ka, a, na), (kb, b, nb) = sorted([l, h], key=lambda q: -q[2])
            denom = (
                counts[rec]
                * len(sides[0])
                * len(sides[1])
                * 3
                * (len(sides[first]) - 1)
            )
            for kc, c, _ in sides[first]:
                if kc == ka:
                    continue
                for d in (2, 5, 8):
                    row = loc.pop((rec, i, j, first, ka, kb, kc, d))
                    assert w[row] == Fraction(1, denom)
                    added = np.roll(
                        np.stack([b, a * 0, a, np.flip(a, axis=1), c]), d, axis=1
                    )
                    x = np.stack([a + ratio * added for ratio in (0.25, nb / na)])
                    spec = np.fft.fft(x, axis=2)[:, :, 12:101]
                    values = np.stack([complement(spec), complement(abs(spec))], axis=1)
                    if np.max(abs(values - z[row])) > 6e-13:
                        raise ValueError(keys[row])
    assert not loc
    print("matched time-domain rows, scalar scores (within 6e-13)", len(keys), z.size)


def held(z, weights, groups):
    # Weighted ascending order statistic, complementary to a descending cutoff.
    ans = np.zeros_like(z, dtype=bool)
    for g in sorted(set(groups)):
        ix = [i for i, name in enumerate(groups) if name != g]
        mass = sum(weights[i] for i in ix)
        ts = []
        for col in (1, 2, 3):
            upto = 0
            for i in sorted(ix, key=lambda j: z[j, col]):
                upto += weights[i]
                if 10 * upto >= 9 * mass:
                    ts.append(z[i, col])
                    break
        mask = np.array(groups) == g
        ans[mask] = z[mask] > max(ts)
    return ans


def main(root):
    items = list(r.inventory(root, False))
    keys, w, z = r.panel(items)
    check(items, keys, w, z)
    common = lcm(*(p.denominator for p in w))
    weights = [int(p * common) for p in w]
    groups = [k[0] for k in keys]
    print(
        "alarms: X alone copy mirror same; vs mirror: paired within-pair within-REC global"
    )
    for i, level in enumerate(("quarter", "recorded")):
        for j, score in enumerate(("stereo", "magnitude")):
            x = z[:, i, j]
            print(level, score)
            flags = held(x, weights, groups)
            assert np.array_equal(flags, r.held_flags(x, w, groups)[1])

            def rates(cnt):
                return r.fmt([p / sum(weights) for p in cnt])

            print(
                "held",
                rates(
                    [
                        sum(p for p, ok in zip(weights, v, strict=True) if ok)
                        for v in flags.T
                    ]
                ),
            )
            for n in (2, 3, 4):
                t, cnt = ceiling(x, weights, n)
                print("capped", n, f"{t:.12f}", rates(cnt))
            wins = sum(
                p * (int(a > b) + int(a >= b))
                for p, a, b in zip(weights, x[:, 0], x[:, 3], strict=True)
            )
            print(
                "rank",
                r.fmt(
                    [wins / (2 * sum(weights))]
                    + [rank(x, weights, keys, k)[0] for k in (3, 1, 0)]
                ),
            )
            # The first three controls and X do not depend on the C draw.
            single = {}
            for key, row in zip(keys, flags, strict=True):
                k = key[:6] + key[-1:]
                assert np.array_equal(single.setdefault(k, row[:4]), row[:4])
            print(
                "unique X uses, alarms X alone copy mirror",
                len(single),
                *np.sum(list(single.values()), axis=0),
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
