"""Look for coherent two-link swaps but incoherent three-link rotations."""

import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import blend


def margins(s, check=False):
    x, y, z = s.diagonal().tolist()
    ans = tuple(
        map(
            int,
            (
                x + y - s[0, 1] - s[1, 0],
                x + z - s[0, 2] - s[2, 0],
                y + z - s[1, 2] - s[2, 1],
                x + y + z - s[0, 1] - s[1, 2] - s[2, 0],
                x + y + z - s[0, 2] - s[1, 0] - s[2, 1],
            ),
        )
    )
    if check:
        totals = {
            p: sum(int(s[i, j]) for i, j in enumerate(p))
            for p in permutations(range(3))
        }
        alt = tuple(
            totals[0, 1, 2] - totals[p]
            for p in [(1, 0, 2), (2, 1, 0), (0, 2, 1), (1, 2, 0), (2, 0, 1)]
        )
        assert alt == ans
    assert sum(ans[:3]) == sum(ans[3:])
    return ans


def classify(d):
    if min(d[:3]) <= 0:
        return "other"
    best = min(d[3:])
    return "cycle" if best < 0 else "tie" if best == 0 else "stable"


def edges(events, levels, check=False):
    if check:
        return [
            (i, j)
            for j, (t, _, z) in enumerate(events)
            for i, (p, _, f) in enumerate(events[:j])
            if 10000 <= t - p <= 300000
            and abs(z - f - t + p) <= 20
            and all(
                0 < min(v, w) and max(v, w) <= min(v, w) * 10**0.1
                for v, w in zip(levels[i], levels[j], strict=True)
            )
        ]
    out = []
    for i, (x, _, z) in enumerate(events):
        if min(levels[i]) <= 0:
            continue
        for j in range(i + 1, len(events)):
            b, _, f = events[j]
            if b - x > 300000:
                break
            if (
                b - x >= 10000
                and abs((f - b) - (z - x)) <= 20
                and min(levels[j]) > 0
                and max(abs(10 * np.log10(levels[i] / levels[j]))) <= 1
            ):
                out.append((i, j))
    return out


def triples(options, check=False):
    adj = defaultdict(set)
    for i, j in options:
        adj[i].add(j)
    if check:
        pairs = set(options)
        return sorted(
            (i, j, k)
            for i, targets in adj.items()
            for j, k in combinations(sorted(targets), 2)
            if (j, k) in pairs
        )
    return sorted((i, j, k) for i, j in options for k in adj[i] & adj[j])


def greedy(choices):
    keep = []
    used = set()
    for c in sorted(choices):
        if used.isdisjoint(c):
            keep.append(c)
            used.update(c)
    return keep


def graph(s, ratio, span, check):
    points, _ = a.t.links(*map(a.t.peaks, s), ratio, span)

    def powers(pts, alt):
        p = np.zeros((len(pts), 2))
        if len(pts):
            for k, j in enumerate((0, 2)):
                waves = [s[j, t[j] - 50 : t[j] + 50] for t in pts]
                p[:, k] = (
                    a.v.features(waves)[1]
                    if alt
                    else [sum(a.t.powers(u)) for u in waves]
                )
        return p

    p = powers(points, False)
    opts = edges(points, p)
    tri = triples(opts)
    choice = greedy(opts)
    assert choice == a.pair(points, p)
    if check:
        alt = a.v.independent(list(map(a.v.marks, s)), ratio, span, links_only=True)
        assert alt == points
        opts2 = edges(alt, powers(alt, True), True)
        assert sorted(opts2) == opts and triples(opts2, True) == tri
        assert greedy(opts2) == a.pair(alt, powers(alt, True), True)
    return (
        np.asarray(points, int).reshape(-1, 3),
        tri,
        (len(points), len(opts), len(choice)),
    )


def matrices(x, loc, tri, check):
    if not tri:
        return np.empty((0, 2, 3, 3), np.int64)

    def calc(alt):
        u, v, w = [
            a.bins(a.cuts(h, loc[:, k], alt)[0], alt)
            for h, k in zip(x, (0, 2, 2), strict=True)
        ]
        out = np.empty((len(tri), 2, 3, 3))
        for i, ii in enumerate(np.asarray(tri).T):
            for j, jj in enumerate(np.asarray(tri).T):
                result = (
                    a.compare(u[ii], v[jj], alt) + a.compare(u[ii], w[jj], alt)
                ) / 2
                out[:, :, i, j] = result[:, [1, 0]]
        if not np.isfinite(out).all():
            raise ArithmeticError("invalid score")
        return np.rint(out * a.SCALE).astype(np.int64)

    out = calc(False)
    if check:
        np.testing.assert_array_equal(out, calc(True))
    return out


def tally(loc, tri, mat, check):
    strict = tie = 0
    defeat = []
    examples = []
    for t, s in zip(tri, mat, strict=True):
        d = margins(s, check)
        label = classify(d)
        strict += label != "other"
        tie += label == "tie"
        if label == "cycle":
            defeat.append(t)
            examples.append((tuple(int(loc[k, 0]) for k in t), s.ravel().tolist(), d))
    return (strict, tie, len(defeat), len(greedy(defeat))), examples


def select(*args):
    loc, tri, counts = graph(*args)
    return loc, (tri, counts)


def analyze(args):
    key, loc, x, _, (tri, counts) = a.load(args, select)
    z = matrices(x, loc, tri, args[2])
    return (
        key,
        (*counts, len(tri)),
        [tally(loc, tri, z[:, i], args[2]) for i in range(2)],
        [
            ((*key, *(int(loc[i, 0]) for i in t)), margins(x), margins(y))
            for t, (x, y) in zip(tri, z, strict=True)
        ],
    )


def report(rows, check):
    print(
        "file group rank links edges greedy triangles; for mag then wave: all_pairs_strict cycle_tie cycle_better greedy_disjoint"
    )
    groups = defaultdict(lambda: np.zeros(12, np.int64))
    seen = set()
    for key, counts, methods, _ in rows:
        assert key not in seen
        seen.add(key)
        nums = (*counts, *methods[0][0], *methods[1][0])
        print("file", *key, *nums)
        groups[key[0]] += nums
    for g, line in groups.items():
        print("group", g, *line)
    print("all", *sum(groups.values()))
    print(
        "witness method group rank qA qB qC matrix-row-major margins-AB-AC-BC-forward-backward (1e-8)"
    )
    for k, label in enumerate(("mag", "wave")):
        for key, _, methods, _ in rows:
            for ticks, values, d in methods[k][1]:
                print("witness", label, *key, *ticks, *values, *d)

    blend.report([entry for *_, records in rows for entry in records], check)


def main(argv):
    args = a.args(argv)
    for name, items in [("training", a.training()), ("transfer", a.transfers())]:
        if args.calibrate and name == "transfer":
            return
        inputs = [(args.data, item, args.check) for item in items]
        print(name, flush=True)
        if args.jobs == 1:
            report(list(map(analyze, inputs)), args.check)
        else:
            with ProcessPoolExecutor(args.jobs) as pool:
                report(list(pool.map(analyze, inputs)), args.check)


if __name__ == "__main__":
    main(sys.argv[1:])
