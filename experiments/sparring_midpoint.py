"""T02 #1790. Retrospective timing on the four S130 panels. No audio."""
import argparse
import runpy
from bisect import bisect_right
from collections import Counter
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median

import numpy as np

reader = runpy.run_path(str(Path(__file__).with_name("sparring_tempo.py")))
NAMES = ("Ali", "Daren")


def rotations(points):
    gaps = [b - a for a, b in pairwise(points)]
    for k in range(len(gaps)):
        yield list(accumulate(gaps[k:] + gaps[:k], initial=points[0]))


def decompose(scene, tracks, scale, left, start, end):
    rows = []
    for second in range(start, end, 2):
        x, y = [[p for p in track if second <= start + (p-left)*scale/1000 < second+2]
                for track in tracks.values()]
        if min(len(x), len(y)) < 3:
            continue
        def longest(a, b):
            return max(j-i for i, j in pairwise(sorted(a+b)))

        mesh = np.array([[longest(a, b) for b in rotations(y)] for a in rotations(x)]) * scale
        actual, grand = mesh[0, 0], mesh.mean()
        ali, daren = grand - mesh[0].mean(), grand - mesh[:, 0].mean()
        row = np.array([actual, grand, ali, daren, grand-actual-ali-daren])
        print("window", scene, second, len(x), len(y), mesh.size, *row.round(4))
        rows.append(row)
    return np.mean(rows, axis=0)


def pace(history, scale):
    gaps = [j-i for i, j in pairwise(history)]
    if len(gaps) == 3 and 50 <= min(gaps)*scale and max(gaps)*scale <= 600:
        return median(gaps)


def forecast(t, b_history, partner, right, scale):
    b = pace(b_history, scale)
    if b is None:
        return "B history"
    k = bisect_right(partner, t - 100/scale)
    if not k or (t-partner[k-1])*scale > 600:
        return "A age"
    p = pace(partner[max(0, k-4):k], scale)
    if p is None:
        return "A history"
    if (right-t)*scale < 600:
        return "edge"

    def update(a):
        phase = (t+b-a) % p
        return max(-b, min(b, p/2-phase)) if phase else 0

    a = partner[k-1]
    d = update(a)
    change = t - 2*b_history[-2] + b_history[-3]
    return a, b, d, update(a+p/2), d*change <= 0


def score(tracks, keys, right, scale, scene, verbose=False, rows=False):
    decisions, blocks = {}, []
    for name, other in (NAMES, NAMES[::-1]):
        own, partner = tracks[name], tracks[other]
        excluded, cases = Counter(), []
        for j, t in enumerate(own):
            history = own[max(0, j-3):j+1]
            pred = forecast(t, history, partner, right, scale)
            if isinstance(pred, str):
                excluded[pred] += 1
                continue
            a, b, d, fake, fresh = pred
            key = name, keys[name][j]
            sign = (d > 0) - (d < 0)
            decisions[key] = sign
            if verbose:
                prefix = partner[:bisect_right(partner, t)]
                assert pred == forecast(t, history, prefix, right, scale)
            if j+1 == len(own) or (own[j+1]-t)*scale > 600:
                excluded[f"censored {sign:+}"] += 1
                continue
            y = own[j+1]-t
            cases.append((b, d, fake, y, fresh))
            if rows:
                print("case", scene, name, key[1], "A", keys[other][partner.index(a)],
                      "b d fake y (px)", b, d, fake, y, "fresh", fresh)
        data = np.array(cases, dtype=float).reshape(-1, 5)
        b, d, fake, y, fresh = data.T
        err = b-y
        base = abs(err)
        step = abs(err+d/4)
        slope = np.where(err == 0, abs(d), np.sign(err)*d)
        # Each other update occurs once at this position across nonzero shifts.
        n = len(cases)
        rotated = ((abs(err[:, None]+d/4).sum(axis=1)-step)/(n-1) if n > 1 else step)
        block = np.column_stack((base, step, abs(err-d/4), abs(err+fake/4),
                                 rotated, slope, np.where(fresh, base-step, np.nan),
                                 err, d)) * scale
        blocks.append(block)
        if verbose:
            print("flow", scene, name, len(own), dict(excluded))
            describe(scene, name, block)
    pooled = np.vstack(blocks)
    if verbose:
        describe(scene, "both", pooled)
    return decisions, pooled


def describe(scene, label, block):
    base, step, *_, fresh = block[:, :7].T
    sub = fresh[np.isfinite(fresh)]
    print(scene, label, len(block), "MAEs + slope", *block[:, :6].mean(axis=0).round(5),
          "W/T/L", sum(step < base), sum(step == base), sum(step > base),
          "fresh", len(sub), round(sub.mean(), 5) if len(sub) else "-")


def best_saving(block):
    """Post hoc upper bound for a single weight on this draw."""
    err, d = block[:, -2:].T
    corners = -err[d != 0] / d[d != 0]
    weights = np.r_[0, 1, corners[(corners > 0) & (corners < 1)]]
    losses = abs(err + weights[:, None]*d).mean(axis=1)
    return losses[0] - losses.min()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    plots = reader["read"](args.pdf)
    rng = np.random.default_rng(789)
    parts, primary, nominal, draws = {}, [], {}, {s: [] for s in plots}
    for trial in range(200):
        for scene in sorted(plots):
            _, _, (left, start), (right, end), _ = reader["PLOTS"][scene]
            scale = 1000*(end-start)/(right-left)
            tracks, keys = {}, {}
            for name in NAMES:
                points = plots[scene][name].astype(float)
                if trial:
                    points += rng.uniform(-.5, .5, len(points))
                keep = (points >= left) & (points < right)
                tracks[name] = points[keep].tolist()
                keys[name] = (np.flatnonzero(keep)+1).tolist()
            if not trial:
                parts[scene] = decompose(scene, tracks, scale, left, start, end)
                print("parts", scene, *parts[scene].round(5))
            decisions, block = score(tracks, keys, right, scale, scene, not trial,
                                     args.rows and not trial)
            if not trial:
                nominal[scene] = decisions
                if scene in (3, 8):
                    primary.append(block[:, :6].mean(axis=0))
            else:
                fixed = nominal[scene]
                flips = sum(fixed[k]*decisions[k] < 0 for k in fixed.keys() & decisions.keys())
                draws[scene].append(((block[:, 0]-block[:, 1]).mean(),
                                     len(fixed.keys() ^ decisions.keys()), flips, best_saving(block)))
    print("primary", *np.mean(primary, axis=0).round(5))
    for omit in (None, *parts):
        print("omit", omit, *np.mean([v for s, v in parts.items() if s != omit], axis=0).round(5))
    for scene, values in sorted(draws.items()):
        gain, changed, flips, best = np.array(values).T
        print("jitter", scene, len(nominal[scene]), np.percentile(gain, [2.5, 97.5]),
              "changed keys, reversed signs over 199", int(changed.sum()), int(flips.sum()))
        print("post hoc oracle", scene, ">=2 ms", int(sum(best >= 2)), "max", best.max())


if __name__ == "__main__":
    main()
