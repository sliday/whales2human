"""Subtract leave-dyad-out file means without changing the assignment contrast."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a

METHODS = ("raw", "left", "right", "both")


def separated(x):
    return (
        np.minimum(x[..., 0, 0], x[..., 1, 1]) - np.maximum(x[..., 0, 1], x[..., 1, 0])
        > 1e-12
    )


def scores(left, right, check=False):
    if len(left) < 8:
        return np.empty((0, 4, 2, 2))

    def versions(x):
        z = x.reshape(-1, 2, x.shape[-1])
        mean = (x.sum(axis=0) - z.sum(axis=1)) / (len(x) - 2)
        return z, z - mean[:, None, :]

    l, lc = versions(left)
    r, rc = versions(right)
    out = np.stack(
        [u @ v.transpose(0, 2, 1) for u, v in [(l, r), (lc, r), (l, rc), (lc, rc)]],
        axis=1,
    )
    contrast = out[:, :, 0, 0] + out[:, :, 1, 1] - out[:, :, 0, 1] - out[:, :, 1, 0]
    if not np.isfinite(out).all() or abs(contrast - contrast[:, :1]).max() > 1e-10:
        raise ArithmeticError("assignment invariant")
    if check:
        for i, row in enumerate(out):
            ref = np.arange(len(left)) // 2 != i
            m, n = left[ref].mean(axis=0), right[ref].mean(axis=0)
            x, y = left[~ref], right[~ref]
            t = x @ y.T
            b = m @ y.T
            c = (x @ n)[:, None]
            alt = np.array([t, t - b, t - c, t - b - c + m @ n])
            np.testing.assert_allclose(row, alt, atol=1e-10, rtol=0)
            np.testing.assert_array_equal(
                np.rint(row * a.SCALE), np.rint(alt * a.SCALE)
            )
            np.testing.assert_array_equal(separated(row), separated(alt))
    return out


def analyze(args):
    key, loc, x, _, _ = a.load(args)
    if len(loc) < 8:
        return key, loc, np.empty((0, 4, 2, 2))
    u, v, w = [
        a.bins(a.cuts(h, loc[:, i])[0]) for h, i in zip(x, (0, 2, 2), strict=True)
    ]
    matrix = scores(abs(u), (abs(v) + abs(w)) / 2, args[2])
    if args[2]:
        np.testing.assert_array_equal(
            np.rint(matrix[:, 0] * a.SCALE),
            np.rint(a.grid(u, v, w, True)[:, 1] * a.SCALE),
        )
    return key, loc, matrix


def verdict(per, sizes, train_n):
    if train_n != 5 or sum(n >= 3 for n in sizes) < 8 or sum(sizes) < 100:
        return "LOW", "LOW"
    gain = per[:, 3, 0] - per[:, 0, 0]
    good = gain.mean() >= 0.1 - 1e-12 and 3 * (gain > 1e-12).sum() >= 2 * len(per)
    robust = True
    for i in range(-1, len(per)):
        score = per if i < 0 else np.delete(per, i, axis=0)
        z = score.mean(axis=0)
        good = good and z[3, 0] - z[0, 0] > 1e-12
        robust = robust and z[3, 2] >= 0.5 - 1e-12 and z[3, 3] <= 0.1 + 1e-12
    return tuple("PASS" if b else "FAIL" for b in (good, robust))


def quant(data):
    return {k: np.rint(x * a.SCALE).astype(np.int64) for k, x in data.items()}


def summary(data, edges, check):
    by = {}
    for (g, k), x in data.items():
        if len(x):
            by.setdefault(g, []).append(separated(x).mean(axis=0))
    ordered = np.mean([np.mean(v, axis=0) for v in by.values()], axis=0)
    if check:
        alt = np.zeros(len(edges))
        for (g, _), x in data.items():
            for event in x:
                for i, ((p, q), (r, t)) in enumerate(event):
                    if all(u - v > 1e-12 for u in (p, t) for v in (q, r)):
                        alt[i] += 1 / (len(by) * len(by[g]) * len(x))
        np.testing.assert_allclose(alt, ordered, atol=1e-12, rtol=0)
    return np.column_stack((ordered, a.scored(quant(data), edges, check)))


def report(rows, edges, check, train_n):
    data = {}
    total = 0
    for key, loc, z in rows:
        n = len(loc) // 2
        assert len(z) == (n if n >= 4 else 0) and key not in data
        data[key] = z
        total += n
        print("file", *key, n, len(z))
    x = np.concatenate(list(data.values()))
    print("dyads retained lost", total, len(x), total - len(x))
    if not len(x):
        print("decision LOW LOW")
        return
    clean = separated(x)
    print("raw: ordered win tie loss true_accept false_accept both_true_neither_false")
    for i, name in enumerate(METHODS):
        print(
            "all",
            name,
            clean[:, i].sum(),
            *a.counts(np.rint(x[:, i] * a.SCALE).astype(np.int64), edges[i]),
        )
    print(
        "both vs raw gained lost",
        sum(clean[:, 3] & ~clean[:, 0]),
        sum(clean[:, 0] & ~clean[:, 3]),
    )
    print("rates: ordered forced true_accept false_accept both_true_neither_false")

    def show(label, d):
        score = summary(d, edges, check)
        for name, line in zip(METHODS, score, strict=True):
            print(label, name, *(f"{x:.6f}" for x in line))
        return score

    names = sorted({g for (g, _), z in data.items() if len(z)})
    per = []
    sizes = []
    for g in names:
        sub = {k: y for k, y in data.items() if k[0] == g}
        sizes.append(sum(map(len, sub.values())))
        print("support", g, sizes[-1])
        per.append(show("group " + g, sub))
    np.testing.assert_allclose(
        show("mean", data), np.mean(per, axis=0), rtol=0, atol=1e-12
    )
    if train_n is None:
        return
    if len(names) > 1:
        for i, g in enumerate(names):
            omit = show("omit " + g, {k: y for k, y in data.items() if k[0] != g})
            np.testing.assert_allclose(
                omit, np.delete(per, i, axis=0).mean(axis=0), rtol=0, atol=1e-12
            )
    print("decision", *verdict(np.asarray(per), sizes, train_n))
    print("switch group rank qA qB gain/loss rawAA AB BA BB centeredAA AB BA BB")
    for (g, k), loc, matrices in rows:
        if not len(matrices):
            continue
        for (p, q), u in zip(loc[:, 0].reshape(-1, 2), matrices, strict=True):
            if separated(u[0]) != separated(u[3]):
                print(
                    "switch",
                    g,
                    k,
                    p,
                    q,
                    "gain" if separated(u[3]) else "loss",
                    *(f"{z:.10f}" for z in u[[0, 3]].flat),
                )


def main(argv):
    args = a.args(argv)

    def run(items):
        specs = [(args.data, item, args.check) for item in items]
        if args.jobs == 1:
            return list(map(analyze, specs))
        with ProcessPoolExecutor(args.jobs) as pool:
            return list(pool.map(analyze, specs))

    rows = run(a.training())
    data = quant({key: x for key, _, x in rows})
    assert len(data) == len(rows) == 20
    groups = len({g for (g, _), x in data.items() if len(x)})
    if not groups:
        print("decision LOW LOW")
        return
    edges = [a.edge(a.one(data, i)) for i in range(4)]
    if args.check:
        assert edges == [a.edge(a.one(data, i), True) for i in range(4)]
    print("strict edges", *edges, flush=True)
    report(rows, edges, args.check, None)
    if args.calibrate:
        return
    if edges != list(map(int, (a.HERE / "center-edges.txt").read_text().split())):
        raise ValueError("calibration changed")
    print("transfer", flush=True)
    other = run(a.transfers())
    assert len(other) == 30
    report(other, edges, args.check, groups)


if __name__ == "__main__":
    main(sys.argv[1:])
