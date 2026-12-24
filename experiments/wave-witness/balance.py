"""Negative controls using the same marginal sets of offered and reference pairs."""

import sys
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
import witness as w


def mask(check):
    if check:
        pairs = [{0, 1}, {2, 1}, {0, 3}, {2, 3}]
        overlap = np.array([[len(a & b) for b in pairs] for a in pairs])
    else:
        overlap = 1 + np.eye(4) - np.eye(4)[:, ::-1]
    out = [overlap == j for j in (2, 1, 0)]
    for x, n in zip(out, (1, 2, 1), strict=True):
        assert (x.sum(axis=0) == n).all() and (x.sum(axis=1) == n).all()
    return out


def rates(score, edge, masks):
    keep = abs(score) > edge
    oriented = np.where(abs(score) <= 1e-9, 0.5, score > 0)
    return np.array(
        [(keep * oriented)[masks[0]].mean(), *(keep[x].mean() for x in masks)]
    )


def tight(events, check):
    if check:
        return all(
            10000 <= abs(a[0] - b[0]) <= 300000 and abs(a[2] - b[2] + b[0] - a[0]) <= 20
            for a, b in combinations(events, 2)
        )
    times = sorted(e[0] for e in events)
    lags = [e[2] - e[0] for e in events]
    return (
        times[-1] - times[0] <= 300000
        and min(b - a for a, b in pairwise(times)) >= 10000
        and max(lags) - min(lags) <= 20
    )


def cross(fs, events, check):
    a, b, z, d = events
    views = [fs[j] - fs[i] for i, j in [(a, b), (z, b), (a, d), (z, d)]]
    if check:
        return np.array(
            [[w.vote((q, r, q), f, True)[2] for _, _, f in views] for q, r, _ in views]
        )
    near = np.array([(w.unit(q) + w.unit(r)) / 2 for q, r, _ in views])
    far = np.array([w.unit(f) for _, _, f in views])
    return near @ far.T


def original(box, edge):
    use = abs(box) > edge
    hits = np.where(abs(box[:, 0]) <= 1e-9, 0.5, box[:, 0] > 0)
    return np.array(
        [
            (use[:, 0] * hits).mean(),
            use[:, 0].mean(),
            use[:, 1:3].mean(),
            use[:, 3].mean(),
        ]
    )


def tally(boxes, g, edge, check):
    masks = mask(check)
    for nuisance in [np.eye(4)[0], np.eye(4)[0][:, None]]:
        assert np.all(rates(nuisance + np.zeros((4, 4)), 0.5, masks) == 0.25)
    files = []
    n = m = 0
    for (_, group), rows in boxes.items():
        if group != g or not rows:
            continue
        pairs = []
        for box in rows:
            n += 1
            m += len(box)
            first = original(box[:, 0, :], edge)
            if check:
                crossed = np.mean([rates(x, edge, masks) for x in box], axis=0)
            else:
                keep = abs(box) > edge
                hits = np.where(abs(box) <= 1e-9, 0.5, box > 0)
                crossed = np.array(
                    [
                        (hits * keep)[:, masks[0]].mean(),
                        *(keep[:, k].mean() for k in masks),
                    ]
                )
            pairs.append([first, crossed])
        files.append(np.mean(pairs, axis=0))
    if not n:
        raise ValueError("no rectangles in group")
    return n, m, *np.mean(files, axis=0)


def collect(directory, check):
    full = {}
    boxes = {}
    print("rank group prior_pairs prior_combos tight_pairs tight_combos")
    for rank, g, channels, ratio, span, digest, name in w.t.sources((4, 5, 6, 7)):
        key = rank, g
        assert key not in full
        s = w.t.read_audio(directory / name, digest, channels)[1]
        if check:
            times = list(map(w.v.marks, s))
            events = w.v.independent(times, ratio, span, links_only=True)
            pairs = w.v.independent(times, ratio, span)[1]
        else:
            events, _ = w.t.links(*map(w.t.peaks, s), ratio, span)
            pairs = w.t.pairs(events)
        fs, levels = w.features(s, events, check)
        del s
        rows = w.build(events, pairs, fs, levels, check)
        full[key] = [x.boxes[:, :, 2] for x in rows if x.combos]
        boxes[key] = []
        for x in rows:
            fits = []
            for j, zw in enumerate(x.combos):
                ids = x.pair + zw
                if tight(ids, check):
                    scores = cross(fs, ids, check)
                    assert np.max(abs(scores[0] - x.boxes[j, :, 2])) < 1e-9
                    fits.append(scores)
            if fits:
                boxes[key].append(np.array(fits))
        print(
            *key,
            len(full[key]),
            sum(map(len, full[key])),
            len(boxes[key]),
            sum(map(len, boxes[key])),
            flush=True,
        )
    return full, boxes


def main(directory, check):
    full, boxes = collect(directory, check)
    report = Path(__file__).with_name("scores.txt").read_text().splitlines()
    groups = sorted({k[1] for k in boxes if boxes[k]})
    n = m = 0
    results = []
    if len(groups) < 5:
        print("inconclusive: missing group")
        return
    print("view group pairs rectangles correct accepted single double gap")
    for g in groups:
        edge = panel.edge_for(
            {k: v for k, v in full.items() if k[1] != g}, "double", check
        )
        # Recount the unrestricted test with nested means, no flat weights.
        prior = np.mean(
            [
                np.mean([original(b, edge) for b in rows], axis=0)
                for k, rows in full.items()
                if k[1] == g and rows
            ],
            axis=0,
        )
        a, b, c, d = prior
        assert f"C double {g} {edge:.8f} " + w.fmt([a, b - a, c, d, c - d]) in report
        count, num, orig, balanced = tally(boxes, g, edge, check)
        n += count
        m += num
        results.append([orig, balanced])
        for label, row in [("tight", orig), ("balanced", balanced)]:
            print(label, g, count, num, w.fmt([*row, row[2] - row[3]]))
    for j, label in enumerate(["tight", "balanced"]):
        vals = np.array(results)[:, j, :]
        avg = vals.mean(axis=0)
        gap = avg[2] - avg[3]
        print(label, "all", n, m, w.fmt([*avg, gap]))
        for i, g in enumerate(groups):
            row = np.delete(vals, i, axis=0).mean(axis=0)
            print(label, "omit" + g, "-", "-", w.fmt([*row, row[2] - row[3]]))
        if j == 1:
            higher = int(np.sum(vals[:, 2] > vals[:, 3]))
            print(
                "balanced verdict",
                "inconclusive"
                if n < 100
                else ("supported" if gap >= 0.05 and higher >= 4 else "reject"),
                higher,
                len(groups),
            )


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[2:] not in ([], ["--check"]) or not __debug__:
        raise SystemExit("Use python -I balance.py DATA [--check] without -O")
    main(Path(sys.argv[1]), len(sys.argv) == 3)
