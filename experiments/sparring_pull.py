"""T-614. Can an identified partner's current speed improve a four-gap forecast?"""
import argparse
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

# Reuse T-137's pinned PDF reader even under python -I.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sparring_tempo import PLOTS, read


def history(x, end, pixel):
    if end < 4:
        return False
    gaps = np.diff(x[end-4:end+1])
    return gaps.min() > 1 and (gaps.max()+1)*pixel <= 600


def cases(a, b, pixel, label, details):
    """Work in columns. One column of span corresponds to pixel/4 ms of pace."""
    rows = []
    excluded = Counter()
    free = 0
    for j, now in enumerate(b):
        ages = (now-a[a < now])*pixel
        recent = np.flatnonzero(ages >= 100)
        if not history(b, j, pixel):
            excluded["B history"] += 1
        elif np.any(abs(ages-100) <= pixel):
            excluded["cutoff"] += 1
        elif not len(recent) or ages[recent[-1]]+pixel > 600:
            excluded["age"] += 1
        elif not history(a, recent[-1], pixel):
            excluded["A history"] += 1
        elif j+4 >= len(b):
            excluded["unknown"] += 1
        else:
            i = recent[-1]
            own, other, target = now-b[j-4], a[i]-a[i-4], b[j+4]-now
            prior = b[j-4]-b[j-8] if history(b, j-4, pixel) else np.nan
            separate = j >= free
            if separate:
                free = j+4
            clear = min(abs(b[j-4:j+1]-a[i])) > 1
            rows.append((own, other, target, prior, separate, clear, i, j))
            if details:
                update = (other-own)/4
                values = (own, other, target, own+update,
                          abs(target-own), abs(target-own-update))
                print("case", label, j+1, i+1, *(f"{v*pixel/4:.6f}" for v in values))
    if label:
        print("screen", label, len(b), dict(excluded), "kept", len(rows),
              "distinct A ends", len({row[6] for row in rows}))
    return np.array(rows)


def drop_competing(tracks, pixel, parts):
    """Post hoc. Rebuild both directions after removing one ambiguous mark."""
    savings, sizes = [], []
    lost_support = 0
    shared = set(tracks["Ali"]) & set(tracks["Daren"])
    touched = 0
    for name, rows in zip(("Ali", "Daren"), parts):
        x = tracks[name]
        z = tracks["Daren" if name == "Ali" else "Ali"]
        for i, j in rows[:, 6:].astype(int):
            touched += bool(shared.intersection(x[j-4:j+5]) or
                            shared.intersection(z[i-4:i+1]))
        for k in np.flatnonzero(abs(x[:, None]-z).min(axis=1) <= 1):
            reduced = np.delete(x, k)
            rebuilt = [cases(a, b, pixel, None, False)
                       for a, b in ((reduced, z), (z, reduced))]
            sizes.append(sum(map(len, rebuilt)))
            if sizes[-1] < 20 or min(map(len, rebuilt)) < 5:
                lost_support += 1
            b, a, y = np.vstack(rebuilt)[:, :3].T
            savings.append((abs(y-b)-abs(y-b-(a-b)/4)).mean()*pixel/4)
    print("shared columns", len(shared), "cases touching one", touched)
    print("delete one", len(sizes), "support lost", lost_support,
          "cases", min(sizes), max(sizes), "saved", min(savings), max(savings))


def diagnostics(parts, unit):
    """Post hoc. A mark reused in any role gets one common timing error."""
    slopes = Counter()
    intercept = 0
    by_direction, by_cue, deletions = [], [], []
    for role, rows in enumerate(parts):
        b, a, y, _, _, clear, i, j = rows.T
        r = y-b
        adjusted = r-(a-b)/4
        gains = (abs(r)-abs(adjusted))*unit
        by_direction.append(gains.mean())
        by_cue.append(np.mean([gains[i == k].mean() for k in set(i)]))
        for flag in (1, 0):
            subset = gains[clear == flag]
            if len(subset):
                print(("Ali", "Daren")[role], "clear" if flag else "close",
                      len(subset), "saved", subset.mean())
        # A target interval can occur at up to four successive issue marks.
        other = parts[1-role]
        ob, oa, oy = other[:, :3].T
        other_gain = (abs(oy-ob)-abs(oy-ob-(oa-ob)/4)).sum()*unit
        for start in range(int(j.min())-3, int(j.max())+1):
            keep = (j < start) | (j >= start+4)
            deletions.append((gains[keep].sum()+other_gain)/(keep.sum()+len(other)))

        # |r+e| <= c + m*e for |e| <= 2. Subtract a supporting line
        # for |adjusted + e - (delta_a - delta_b)/4|.
        m = (abs(r+2)-abs(r-2))/4
        s = np.sign(adjusted)
        intercept += ((abs(r+2)+abs(r-2))/2-abs(adjusted)).sum()
        for x, z, u, v in zip(i, j, m-s, s/4):
            # u*(delta_y - delta_b) + v*(delta_a - delta_b)
            slopes[role, z+4] += u
            slopes[role, z] -= 2*u+v
            slopes[role, z-4] += u+v
            slopes[1-role, x] += v
            slopes[1-role, x-4] -= v
    n = sum(map(len, parts))
    print("equal directions", np.mean(by_direction), "equal cues then directions",
          np.mean(by_cue), "delete four", min(deletions), max(deletions))
    print("shared quarter upper", (intercept+sum(map(abs, slopes.values()))/2)*unit/n)


def ceiling(r, d, radius):
    """Maximize mean |r| - |r-w*d|, relaxing r and d by ±radius per row."""
    # For any fixed shift the best r is at an endpoint. Move the shift as
    # close as possible to that endpoint. Each endpoint score is the minimum
    # of three lines. The sum can only bend where two lines in a row meet.
    weights = {0., 1., .25}
    for y, x in zip(r, d):
        lines = []
        for t in (y-radius, y+radius):
            lines.extend([(abs(t), 0), (abs(t)-t, x+radius), (abs(t)+t, radius-x)])
        for (c, m), (e, n) in combinations(lines, 2):
            if m != n and 0 < (e-c)/(m-n) < 1:
                weights.add((e-c)/(m-n))
    w = np.array(sorted(weights))[:, None]
    lo, hi = w*(d-radius), w*(d+radius)

    def gain(t):
        return abs(t)-abs(t-np.clip(t, lo, hi))

    gains = np.maximum(gain(r-radius), gain(r+radius)).mean(axis=1)
    best = gains.argmax()
    return w[best, 0], gains[best], gains[w[:, 0] == .25].item()


def scores(label, rows, unit):
    b, a, y = rows[:, :3].T
    errors = abs(np.array([b, b+(a-b)/4])-y)
    gain = errors[0]-errors[1]
    result = errors.mean(axis=1)*unit
    print(label, len(b), "W/T/L", sum(gain > 0), sum(gain == 0), sum(gain < 0),
          "MAE", *(f"{v:.6f}" for v in result), f"saved {gain.mean()*unit:.6f}")
    return result


def scene(tracks, number, details):
    _, _, (x0, t0), (x1, t1), _ = PLOTS[number]
    pixel = 1000*(t1-t0)/(x1-x0)
    unit = pixel/4
    parts, rotations = [], []
    for name in ("Ali", "Daren"):
        label = f"{number} {name}"
        partner = "Daren" if name == "Ali" else "Ali"
        rows = cases(tracks[partner], tracks[name], pixel, label, details)
        scores(label, rows, unit)
        parts.append(rows)
        b, a, y = rows[:, :3].T
        rotations.append(np.array([abs(4*(y-b)-(np.roll(a, k)-b)).sum()
                                   for k in range(1, len(a))]))

    rows = np.vstack(parts)
    base = scores(f"scene {number}", rows, unit)
    b, a, y, old, separate, clear = rows[:, :6].T
    for key, keep in [("disjoint", separate == 1), ("clear", clear == 1),
                      ("not closing", (b-old)*(a-b) <= 0), ("eight", np.isfinite(old))]:
        if keep.any():
            scores(key, rows[keep], unit)
    print("eight-gap MAE", np.nanmean(abs(y-(b+old)/2))*unit)
    diagnostics(parts, unit)
    if number in (3, 8):
        drop_competing(tracks, pixel, parts)
    for radius in (0, 2):
        weight, gain, quarter = ceiling(y-b, a-b, radius)
        print(f"radius {radius} weight {weight:.6f} max saving {unit*gain:.6f}",
              f"quarter {unit*quarter:.6f}")
    null = np.add.outer(*rotations).ravel()*unit/(4*len(b))
    print("rotated", len(null), null.mean(), "as good", sum(null <= base[1]+1e-9))
    return base, null


def run(pdf, details):
    plots = read(pdf)
    if details:
        print("case scene B B_index A_index b a target forecast own_error pull_error (ms)")
    for pair in [(3, 8), (4, 9)]:
        results, nulls = zip(*(scene(plots[n], n, details) for n in pair))
        simple, pull = np.mean(results, axis=0)
        first, second = nulls
        # Count ties as beating the cue. Avoid materializing the full product.
        ties_or_better = np.searchsorted(np.sort(second), 2*pull-first+1e-9, side="right").sum()
        total = len(first)*len(second)
        print("pair", pair, "MAE", simple, pull, "null", (first.mean()+second.mean())/2,
              "as good", ties_or_better, "/", total, ties_or_better/total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.pdf, args.rows)
