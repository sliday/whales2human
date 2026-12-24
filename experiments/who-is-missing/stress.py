"""Additional T01 diagnostics. Keep calibration failure separate from no calls."""

import csv
import hashlib
import sys
from itertools import product
from pathlib import Path
import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid
from audit import flags, info
from score import duplicate, marks, outcomes


def bounded(data, original, mode="wear"):
    table = data / "deployments.csv"
    assert (
        hashlib.sha256(table.read_bytes()).hexdigest()
        == "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
    )
    with table.open() as f:
        bounds = {
            r["tag"][-4:]: (10 * int(r["on_whale_s"]), 10 * int(r["off_whale_s"]) - 1)
            for r in csv.DictReader(f)
            if r["tag"][-4:] in original
        }
    trace = {}
    jumps = set()
    for a, (lo, hi, z, down, level) in original.items():
        (path,) = (data / "S06").glob("sw??_" + a + "prh10.mat")
        p = loadmat(path, squeeze_me=True, variable_names=["p"])["p"].astype(float)
        if mode in ("median", "upper"):
            p[0] = p[1]
            # The output at i+25 uses samples i..i+49 for an even 50-sample window.
            from scipy.ndimage import rank_filter

            middle = grid.median_filter(p, 50)
            if mode == "median":
                middle = (middle + rank_filter(p, 24, size=50)) / 2
            deep = np.flatnonzero(middle[25 : len(p) - 24] > 20) + 49
            lo, hi = deep[0], deep[-1]
        if mode == "mask":
            p[:20] = np.nan
            down, level = down.copy(), level.copy()
            down[:84] = level[:84] = False
            if a == "078b":
                p[35240:35280] = np.nan
                down[35240:35344] = level[35240:35344] = False
            deep = np.flatnonzero(p > 20)
            lo, hi = deep[0], deep[-1]
        l, h = bounds[a]
        first, last = max(lo, l), min(hi, h)
        steps = int(np.sum(abs(np.diff(p[first : last + 1])) > 5))
        if steps:
            jumps.add(a)
        print(mode, a, "first last (10Hz)", first, last, "steps", steps)
        trace[a] = (first, last, z, down, level)
    return trace, jumps


def recalibrate(trace, calls, offsets, view, pairs):
    from measure import clocks

    kept = []
    for a, row in view.items():
        sub = [p for p in pairs if p[0][0] == a]
        if not sub:
            continue
        t = row["t"]
        div = trace[a][3][10 * t] & (row["z"] >= 2) & (row["z"] < 200)
        div &= 10 * t >= trace[a][0] + 64
        onset = calls[a][0]
        keep = np.ones(len(onset), bool)
        for s in {b[2] for pair in sub for b in pair}:
            last = t[(row["start"] == s) & div][-1]
            keep &= (onset < s - 30) | (onset > last + 31)
        reduced = dict(calls)
        reduced[a] = tuple(x[keep] for x in calls[a])
        new = clocks(reduced, 4)
        links = [edge for edge in offsets if edge[0] == a]
        lost = [b for k, b in links if (k, b) not in new]
        if lost:
            print(a, "removed", sum(~keep), "lost", lost, "abstain", len(sub))
            continue
        y = grid.assign(trace, new)[a]["y"]
        stable = [
            pair
            for pair in sub
            if all(np.all(y[i : i + 10] == state) for _, i, _, state, _ in pair)
        ]
        print(
            a,
            "removed",
            sum(~keep),
            "max drift",
            max(abs(new[e] - offsets[e]) for e in links),
            "stable",
            len(stable),
            "/",
            len(sub),
        )
        kept.extend(stable)
    return kept


def thin(pairs, m):
    def order(p):
        x, y = p
        return abs(x[1] - y[1]), abs(x[4] - y[4]), x[0], x[1], y[1]

    used = set()
    keep = []
    for x, y in sorted(pairs, key=order):
        ids = {(x[0], x[2]), (y[0], y[2])}
        if len(ids) == 2 and not used.intersection(ids):
            used.update(ids)
            keep.append((x, y))
    print("one pair per descent", info(keep, m))
    expected = np.zeros((2, 3))
    dist = np.ones(1)
    for x, y in keep:
        pool = [(s, j) for s, j in pairs if (s[0], s[2], j[2]) == (x[0], x[2], y[2])]
        means = np.array([(outcomes(b, m) > 0).mean(0) for b in zip(*pool)])
        expected += means
        prob = means[1, 2]
        dist = np.convolve(dist, [1 - prob, prob])
    print("expected S J", expected, "distribution J", dist, "at most one", dist[:2].sum())
    rows = []
    for day in sorted({x[0][:3] for x, y in keep}):
        sub = [(x, y) for x, y in keep if x[0][:3] == day]
        print(day, info(sub, m))
        s, j = [(outcomes(b, m) > 0).sum(0) for b in zip(*sub)]
        rows.append(j - s)
    if rows:
        signs = np.array(list(product([-1, 1], repeat=len(rows))))
        print("absolute tails", (abs(signs @ rows) >= abs(np.sum(rows, 0))).sum(0), "/", len(signs))


def main(data, repo):
    original = grid.sensors(data, repo)
    calls, offsets = grid.read(data, repo)
    bad = duplicate(calls)
    for mode in ("wear", "median", "upper", "mask"):
        trace, jumps = bounded(data, original, mode)
        view = grid.assign(trace, offsets)
        blocks, pairs = grid.subsets(view)
        m = marks(view, calls, set())
        clean = marks(view, calls, bad)
        print(mode, "pairs", info(pairs, m), "clean", info(pairs, clean))
        if mode != "wear":
            continue
        if jumps:
            links = {k: v for k, v in offsets.items() if not set(k).intersection(jumps)}
            _, sub = grid.subsets(grid.assign(trace, links))
            print("no jump tags", sorted(jumps), info(sub, m))
        stable = recalibrate(trace, calls, offsets, view, pairs)
        print("refit", info(stable, m), "clean", info(stable, clean))
        meta = flags(trace, calls, offsets, view, data, "S01")
        for label, p in [
            ("all", pairs),
            ("bracket-A", [r for r in pairs if all(meta[b[:2]]["A"] for b in r)]),
        ]:
            for name, matrix in [("all", m), ("clean", clean)]:
                print(label, name)
                thin(p, matrix)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
