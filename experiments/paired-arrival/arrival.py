"""Bound receiver order from paired marks, or find a pulse pattern in a clip.

All times in seconds on local clocks. See arrival-plan.md. The functions
neither assign a caller nor infer a direct path from arrival order.
"""

from collections import Counter
from dataclasses import dataclass
from math import inf, isfinite, ulp

import numpy as np

ROUNDING = 1e-10  # seconds, for inclusive comparisons. See arrival-plan.md.


def allowance(error, ppm, a, b, origin):
    # Treat a last-bit disagreement at a closed endpoint as uncertainty.
    padding = max(ROUNDING, 4 * ulp(a), 4 * ulp(b), 4 * ulp(origin))
    return error + ppm * 1e-6 * abs(b - origin) + padding


@dataclass(frozen=True)
class Timing:
    clock: tuple[float, float]  # add to B at the first queried B mark
    delay: tuple[float, float]  # envelope of corrected B minus A, all marks
    first: str  # A, B, ?, or conflict
    offsets: dict[str, tuple[float, float]]  # conditioned on each putative emitter

    @property
    def paths(self):
        return "".join(self.offsets) or "-"


def assess(run, earlier=(), *, clock=(-inf, inf), cap=1.0, error=0.020, ppm=50.0):
    """Run rows (a, b, min_travel_s), strictly increasing on each clock.
    Earlier rows (a, b) can come from any source. Pass a separately measured
    offset interval as clock if available. An empty path set is reported as '-'.
    """
    run, earlier = list(run), list(earlier)
    if not run or not all(map(isfinite, (cap, error, ppm))) or cap <= 0 or min(error, ppm) < 0:
        raise ValueError("Need a run, positive cap and nonnegative finite errors")
    lo, hi = clock
    if not -inf <= lo <= hi <= inf or lo == inf or hi == -inf:
        raise ValueError("Invalid prior bounds")
    a0, b0, _ = run[0]
    for a, b in earlier:
        if not (isfinite(a) and isfinite(b) and a < a0 and b < b0):
            raise ValueError("Calibration must precede the train on both clocks")
        slack = cap + allowance(error, ppm, a, b, b0)
        lo, hi = max(lo, a - b - slack), min(hi, a - b + slack)

    # Intersect offsets, not independently chosen delays for different pulses.
    bounds = {"A": (lo, hi), "B": (lo, hi)}
    low, high = inf, -inf
    prev_a = prev_b = -inf
    for a, b, minimum in run:
        if not (all(map(isfinite, (a, b, minimum))) and a > prev_a and b > prev_b and minimum >= 0):
            raise ValueError("Need ordered finite times and nonnegative path minima")
        prev_a, prev_b = a, b
        d = b - a
        r = allowance(error, ppm, a, b, b0)
        low, high = min(low, d + lo - r), max(high, d + hi + r)
        for name, start, end in (("A", minimum, cap), ("B", -cap, -minimum)):
            left, right = bounds[name]
            bounds[name] = (max(left, start - d - r), min(right, end - d + r)) if start <= end else (inf, -inf)
    if lo > hi:
        return Timing((lo, hi), (inf, -inf), "conflict", {})
    sign = "A" if low > 0 else "B" if high < 0 else "?"
    return Timing((lo, hi), (low, high), sign, {k: v for k, v in bounds.items() if v[0] <= v[1]})


def locate(pattern, times, clipped, tolerance=0.002):
    """All first-pulse placements as (time, flagged), with competing peaks retained.

    Supply sorted detector times and their clipping flags. Flag a placement
    when any subsequent pulse has multiple candidates or any member clips.
    """
    q, t = np.asarray(pattern, float), np.asarray(times, float)
    flags = np.asarray(clipped, bool)
    if not (
        isfinite(tolerance)
        and tolerance >= 0
        and q.ndim == t.ndim == 1
        and len(q) >= 2
        and flags.shape == t.shape
        and np.isfinite(q).all()
        and np.isfinite(t).all()
        and np.all(np.diff(q) > 2 * tolerance)
        and np.all(np.diff(t) > 0)
    ):
        raise ValueError("Check times, flags, tolerance and separation of query pulses")
    indices = np.arange(len(t))
    uncertain = flags.copy()
    for delta in q[1:] - q[0]:
        targets = t[indices] + delta
        left = t.searchsorted(targets - tolerance - ROUNDING)
        right = t.searchsorted(targets + tolerance + ROUNDING, side="right")
        keep = right > left
        indices = indices[keep]
        uncertain[indices] |= (right[keep] - left[keep] > 1) | flags[left[keep]]
        if not len(indices):
            break
    return [(float(t[i]), bool(uncertain[i])) for i in indices]


def corroborate(hits, prior, spacing, *, tolerance=0.002, veto=True):
    """Use disjoint patterns observed on the same clock, with known start spacing.

    Both lists contain (clip, time, flagged) triples from locate. Supply every
    placement, including clipped ones. Only a sole unflagged result merits
    manual review. veto=False reproduces a rule that missed competing peaks.
    """
    if not (isfinite(spacing) and spacing > 0 and isfinite(tolerance) and tolerance >= 0):
        raise ValueError("Check reference spacing and tolerance")
    hits, prior = list(hits), list(prior)
    counts = Counter(name for name, _, _ in hits)
    return [
        (name, t, flag or (veto and counts[name] > 1))
        for name, t, flag in hits
        if any(c == name and not bad and abs(t - p - spacing) <= 2 * tolerance + ROUNDING for c, p, bad in prior)
    ]


def event_order(cue, action):
    """Compare inclusive intervals on the receiver clock, after timing allowances."""
    a, b = cue
    c, d = action
    if not all(map(isfinite, (a, b, c, d))) or a > b or c > d:
        raise ValueError("Supply ordered finite arrival and action intervals")
    return "before" if b < c else "after" if a > d else "touch"


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "file", type=Path, help="JSON with run, optional clock, earlier, cap, error, ppm and event bounds"
    )
    args = parser.parse_args()
    try:
        inputs = json.loads(args.file.read_text(encoding="utf-8-sig"))
        if not isinstance(inputs, dict):
            raise TypeError("Expected a JSON object")
        if "arrival_at_B" in inputs or "action_at_B" in inputs:
            relation = event_order(inputs.pop("arrival_at_B"), inputs.pop("action_at_B"))
        else:
            relation = None
        fit = assess(**inputs)
    except (OSError, TypeError, ValueError, KeyError, OverflowError) as exc:
        parser.error(str(exc))
    print("First recorder", {"?": "unresolved", "conflict": "inconsistent calibration"}.get(fit.first, fit.first))
    if fit.first != "conflict":
        print("B minus A delay bounds (s)", tuple(round(x, 9) for x in fit.delay))
        print("Possible direct paths from", ", ".join(fit.offsets) or "neither")
        for tag, bounds in fit.offsets.items():
            print(f"Offsets to add to B if {tag} emitted (s)", tuple(round(x, 9) for x in bounds))
    if relation is not None:
        print("Supplied arrival interval relative to action", "uncertain" if relation == "touch" else relation)
    print("Conditional timing only. Source and hearing unverified.")


if __name__ == "__main__":
    main()
