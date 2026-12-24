"""Measure stereo direction change on matched digital additions, not whale identities."""

import runpy
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import numpy as np

BINS = np.arange(12, 101)
DELAYS = (2, 5, 8)
PARENT = Path(__file__).resolve().parents[1] / "click-bend"


def fft(w):
    return np.fft.rfft(w, n=480, axis=0)[BINS]


def unit(a):
    n = np.linalg.norm(a)
    if n == 0:
        raise ValueError("empty donor")
    return a / n


def cut(w, n):
    if n < 60 or n + 60 >= len(w):
        return None
    block = w[n - 60 : n + 61].astype(float)
    peak = n - 60 + int(np.argmax(np.sum(block**2, axis=1)))
    if peak < 120 or peak + 120 > len(w):
        return None
    samples = w[peak - 120 : peak + 120].astype(float)
    if samples.min() <= -32768 or samples.max() >= 32767:
        return None
    x = (samples - samples.mean(axis=0)) * np.hanning(240)[:, None]
    if not np.linalg.norm(fft(x)):
        return None
    return peak, x


def isolated(marks, key):
    return all(abs(t - marks[key]) > 10000 for k, t in marks.items() if k != key)


def delay(a, d):
    return a * np.exp((-2j * np.pi * d / 480) * BINS[:, None])


def arms(a, b, c, d, r):
    return np.stack(
        [
            a + r * delay(b, d),
            a,
            a + r * delay(a, d),
            a + r * delay(a[:, ::-1], d),
            a + r * delay(c, d),
        ]
    )


def score(z):
    u, v = z[..., :-2, :], z[..., 2:, :]
    area = u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]
    power = np.sum(abs(z) ** 2, axis=-1)
    den = (power[..., :-2] * power[..., 2:]).sum(axis=-1)
    if np.any(den <= 0):
        raise ValueError("no spectral support")
    return np.sum(abs(area) ** 2, axis=-1) / den


def ranks(z):
    delta = z[:, 0, None] - z[:, 1:]
    return (delta > 0) + 0.5 * (delta == 0)


def bound(values):
    mass = Counter()
    for score, w in values:
        mass[score] += w
    total = sum(mass.values())
    run = 0
    for s in sorted(mass, reverse=True):
        run += mass[s]
        if 10 * run > total:
            return s
    raise ValueError("no training controls")


def train(z, weights, groups, held):
    indices = [i for i, g in enumerate(groups) if g != held]
    return max(bound((z[i, j], weights[i]) for i in indices) for j in (1, 2, 3))


def inventory(root, verbose=True):
    f = runpy.run_path(str(PARENT / "fingerprint.py"))
    rows, panels, clips, hashes = f["raw"](root)
    pairs = sorted(
        {(i, j) for i, j, *_ in f["nearby"](panels["fit"]) if i in clips and j in clips}
    )
    if len(pairs) != 18:
        raise ValueError("changed crop panel")
    seen = set()
    for i, j in pairs:
        rec = rows[i]["REC"]
        pair = (i, j)
        marks = {(c.i, k): t for c in panels["fit"][rec] for k, t in enumerate(c.ts, 1)}
        raw = [f["load"](root, clips[h], hashes, rows[h]) for h in pair]
        if None in raw:
            if verbose:
                print("duration", i, j)
            continue
        (a, width), (b, width2) = raw
        if width != 4 or width2 != 4:
            raise ValueError("expected stereo PCM16")
        rough = round((Decimal(rows[j]["TsTo"]) - Decimal(rows[i]["TsTo"])) * 120000)
        offset = f["align"](a, b, rough, width)
        if offset is None:
            if verbose:
                print("alignment", i, j)
            continue
        times = []
        sides = []
        counts = []
        for h, pcm, shift in [(i, a, 0), (j, b, offset)]:
            data = np.frombuffer(pcm, dtype="<i2").reshape(-1, 2)
            candidates = [k for key, k in marks if key == h and isolated(marks, (h, k))]
            side = []
            for k in candidates:
                result = cut(data, f["sample"](rows[h], k))
                if result is None:
                    continue
                peak, w = result
                if (h, k) in seen or any(abs(peak + shift - t) < 240 for t in times):
                    raise ValueError("donor reuse")
                seen.add((h, k))
                times.append(peak + shift)
                side.append((k, w))
            counts.append((sum(v == h for v, _ in marks), len(candidates), len(side)))
            sides.append(side)
        if verbose:
            print("support", rec, i, j, offset, *counts)
        if min(map(len, sides)) >= 2:
            yield (rec, i, j), sides


def pair_mass(keys):
    counts = Counter(k[0] for k in set(keys))
    return [F(1, counts[k[0]]) for k in keys]


def combinations(sides):
    n = len(sides[0]) * len(sides[1])
    for (x, l), (y, h) in product(*sides):
        side = int(np.linalg.norm(h) > np.linalg.norm(l))
        (i, a), (j, b) = ((x, l), (y, h))[:: 1 - 2 * side]
        options = [(k, c) for k, c in sides[side] if k != i]
        for (k, c), d in product(options, DELAYS):
            yield (side, i, j, k, d), a, b, c, F(1, n * len(options) * len(DELAYS))


def held_flags(z, weights, groups):
    t = {g: train(z, weights, groups, g) for g in sorted(set(groups))}
    cutoffs = np.array([t[g] for g in groups])
    return cutoffs, z > cutoffs[:, None]


def panel(items):
    keys = []
    weights = []
    results = []
    for (key, sides), mass in zip(
        items, pair_mass([key for key, _ in items]), strict=True
    ):
        spectra = [[(i, fft(w)) for i, w in side] for side in sides]
        for origin, a, b, c, p in combinations(spectra):
            keys.append(key + origin)
            weights.append(p * mass)
            ratio = np.linalg.norm(b) / np.linalg.norm(a)
            a, b, c = map(unit, (a, b, c))
            z = np.stack([arms(a, b, c, origin[-1], r) for r in (0.25, ratio)])
            results.append(np.stack([score(z), score(abs(z))], axis=1))
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate trial")
    return keys, weights, np.asarray(results).round(12)


def fmt(values):
    return " ".join(f"{v:.6f}" for v in values)


def report(keys, weights, scores):
    groups = [key[0] for key in keys]
    recs = sorted(set(groups))
    w = np.array(list(map(float, weights)))
    print(
        "trials with C",
        len(keys),
        "cross pairs",
        len({(rec, i, j, s, a, b) for rec, i, j, s, a, b, _, _ in keys}),
    )
    print(
        "alarm order: X alone copy mirror same. Rank: X vs alone copy mirror same. Side 0 = earlier row."
    )
    passes = []
    specific = []
    for level, name in enumerate(("quarter", "recorded")):
        stats = []
        for feature, score_name in enumerate(("stereo", "magnitude")):
            print(name, score_name)
            z = scores[:, level, feature]
            cuts, flags = held_flags(z, weights, groups)
            values = np.column_stack((flags, ranks(z)))
            means = []
            for g in recs:
                ix = np.array(groups) == g
                assert (
                    sum(p for p, k in zip(weights, groups, strict=True) if k == g) == 1
                )
                avg = np.average(values[ix], weights=w[ix], axis=0)
                means.append(avg)
                print(
                    g,
                    f"{cuts[ix][0]:.12f}",
                    int(sum(ix)),
                    *flags[ix].sum(axis=0),
                    "|",
                    fmt(avg),
                )
            mean = np.mean(means, axis=0)
            stats.append(mean)
            print("pool", len(z), *flags.sum(axis=0), "mean", fmt(mean))
            for g in recs:
                print(
                    "omit",
                    g,
                    fmt(
                        np.mean(
                            [m for k, m in zip(recs, means, strict=True) if k != g],
                            axis=0,
                        )
                    ),
                )
            misses = np.flatnonzero(~flags[:, 0])
            if len(misses):
                i = misses[0]
                print("first miss", *keys[i], fmt(z[i]), f"cut {cuts[i]:.12f}")
        a, b = stats
        passes.append(a[0] >= 0.75 and max(a[1:4]) <= 0.10 and a[7] > b[7])
        specific.append(a[4] <= 0.10)
    print("separation", all(passes), "specificity", all(passes + specific))


def main(root):
    items = list(inventory(root))
    n = len({k[0] for k, _ in items})
    print("REC pairs usable", n, len(items), sum(len(s) for _, p in items for s in p))
    if len(items) < 10 or n < 5:
        print("inconclusive")
        return
    report(*panel(items))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
