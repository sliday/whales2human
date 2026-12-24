"""Alternative time join, direct DFT and permutation costs; same decoding/filter."""

import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin as t


def marks(x):
    a = np.pad(x * x, (10, 9))
    power = np.lib.stride_tricks.sliding_window_view(a, 20).sum(axis=1)
    indices = find_peaks(power, distance=1000, height=np.quantile(power, 0.50) * 16)[0]
    positions = [
        max(range(p - 10, p + 10), key=lambda k: abs(x[k]))
        for p in indices
        if 10 <= p <= len(x) - 10
    ]
    return [int(m) for m in positions if 4000 <= m <= len(x) - 4000]


def independent(times, ratio, full, *, links_only=False):
    q, r, f = map(np.asarray, times)
    near = [(int(x), int(y)) for y in r for x in q[abs(q - y) <= 80]]
    ratio = Fraction(str(ratio))
    bound = Fraction(str(full)) * 100
    edges = []
    for zi in f:
        z = int(zi)
        for x, y in near:
            if abs(z - x) <= float(bound) and abs(z - x - ratio * (y - x)) <= 200:
                edges.append((x, y, z))
    left = Counter(x for x, _, _ in edges)
    right = Counter(z for _, _, z in edges)
    free = sorted(a for a in edges if max(left[a[0]], right[a[2]]) == 1)
    if links_only:
        return free
    flow = (len(q), len(r), len(f), len(near), len(edges), len(free))
    out = []
    while free:
        a = free.pop(0)
        candidates = [
            b
            for b in free
            if a[0] + 10000 <= b[0] <= a[0] + 300000
            and abs((a[2] - a[0]) - (b[2] - b[0])) <= 20
        ]
        if candidates:
            b = min(candidates)
            free.remove(b)
            out.append((a, b))
    return flow, out


j = np.arange(100)
DFT = np.exp(-2j * np.pi * np.outer(np.arange(3, 20), j) / 100) * (
    0.5 - 0.5 * np.cos(2 * np.pi * j / 99)
)


def features(cuts):
    x = np.array(cuts)
    power = abs(DFT @ (x - x.mean(axis=1, keepdims=True)).T) ** 2
    level = power.sum(axis=0)
    if level.min() <= 0:
        return None, level
    y = np.log(np.clip(power / level, 1e-12, None))
    return (y - y.mean(axis=0)).T, level


def cost(first, second):
    a, b = first[0], second[0]
    if a is None or b is None:
        return 0.5
    delta = np.sum((a - b[::-1]) ** 2) - np.sum((a - b) ** 2)
    return 0.5 if abs(delta) <= 2e-9 else int(delta > 0)


def check(item, directory):
    _, _, channels, ratio, full, digest, name = item
    raw, s = t.read_audio(directory / name, digest, channels)
    primary = list(map(t.peaks, s))
    alternative = list(map(marks, s))
    assert primary == alternative
    linked, n = t.links(*primary, ratio, full)
    expected, rows = independent(alternative, ratio, full)
    assert n == expected and t.pairs(linked) == rows
    tests = t.assign(s, raw, rows)
    assert len(tests) == len(rows) and len({x for p in rows for x in p}) == 2 * len(
        rows
    )

    def view(i, k, d=0):
        return features([s[k, m[k] + d + np.arange(-50, 50)] for m in rows[i]])

    verified = []
    for i, pair in enumerate(rows):
        q, r, f = [view(i, k) for k in range(3)]
        levels = np.array([q[1], f[1]])
        close = False
        lvl = 0.5
        if levels.min() > 0:
            diff = np.diff(10 * np.log10(levels), axis=1).ravel()
            close = np.max(abs(diff)) <= 1
            if all(diff != 0):
                lvl = int(np.sign(diff[0]) == np.sign(diff[1]))
        earlier, later = [cost(view(i, 0, d), view(i, 2, d)) for d in [-1200, 1200]]
        rotate = cost(q, view((i + 1) % len(rows), 2)) if len(rows) > 1 else 0.5
        clipped = any(
            np.any(abs(raw[np.arange(-250, 250) + 5 * x[k], k].astype(float)) >= 32760)
            for x in pair
            for k in range(3)
        )
        result = t.Result(
            pair,
            (cost(q, f), lvl, cost(q, r), earlier, later, rotate),
            bool(clipped),
            bool(close),
        )
        assert result == tests[i], (name, i, result, tests[i])
        verified.append(result)
    return verified


def weighted(data):
    files = Counter(date for (_, date), rows in data.items() if rows)
    weights = [
        (x, Fraction(1, len(files) * files[key[1]] * len(rows)))
        for key, rows in data.items()
        for x in rows
    ]
    assert weights and sum(w for _, w in weights) == 1
    return [sum(Fraction(float(x.scores[k])) * w for x, w in weights) for k in range(6)]


def main(directory):
    data = {}
    for item in t.sources():
        key = item[:2]
        assert key not in data
        data[key] = check(item, directory)
        print(*key, len(data[key]), "matched")
    assert len(data) == 10
    for label, predicate in [
        ("all", lambda x: True),
        ("wrong-level", lambda x: x.scores[1] == 0),
        ("close", lambda x: x.close),
    ]:
        d = {k: [x for x in rows if predicate(x)] for k, rows in data.items()}
        scores = weighted(d)
        np.testing.assert_allclose(
            np.array(scores, float), t.summarize(d), atol=1e-12, rtol=0
        )
        print(label, "weighted", *(f"{float(v):.7f}" for v in scores))
        print("shape - level, pp", f"{float(scores[0] - scores[1]) * 100:.5f}")
        diffs = []
        for _, part in t.views(d):
            v = weighted(part)
            differences = np.array(v, float) - t.summarize(part)
            assert max(abs(differences)) < 1e-12
            diffs.append(f"{float(v[0] - v[1]) * 100:.5f}")
        print("panels then omissions, pp", *diffs)
    print("all marks, joins, greedy pairs, six decisions, close and clip flags agree")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
