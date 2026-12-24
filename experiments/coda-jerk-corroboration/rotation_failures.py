"""Post hoc, count overlapping endpoint failures of the native planted rotations."""

from collections import Counter
from decimal import Decimal
import json
import math
import os
from pathlib import Path
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import center, degrees, grade, magnitude, percentile, similar_norm
from score import Grid, arguments, setup


CENTER = 610
START = Decimal(61)
STOP = Decimal("61.4")
SPANS = (range(-9, -3), range(4, 10), range(10, 16))
RULES = ("M displacement at least 2 deg", "A norm within 3%",
         "M norm within 1%", "A-M angle within 2 deg")


def parents(recording):
    """Rebuild the frozen native implant panel from a quiet tag background."""
    a, m, p = recording.data()
    on, off = recording.wear
    enrolled = 0
    for t in range(5, min(off - 1, len(p) // 10), 10):
        i = 10 * t
        if t - 61 < on or i + 21 > len(p):
            continue
        segment = slice(i - 610, i + 21)
        aa, mm, pp = a[segment], m[segment], p[segment]
        if (not all(np.isfinite(channel).all() for channel in (aa, mm, pp))
                or not aa.any(axis=1).all() or not mm.any(axis=1).all()
                or min(pp[590:]) < 1):
            continue
        q = percentile(sorted(math.dist(aa[j - 1], aa[j]) * 10 for j in range(10, 510)))
        if max(math.dist(aa[j - 1], aa[j]) * 10 for j in range(600, 626)) > q:
            continue
        a0, m0 = (center(channel, CENTER, SPANS[0]) for channel in (aa, mm))
        if not magnitude(a0) or not magnitude(m0) or not 30 <= degrees(a0, m0) <= 150:
            continue
        yield aa, mm, a0, m0, q
        enrolled += 1
        if enrolled == 20:
            break


def quaternion_rotation(a0, m0):
    axis = np.cross(a0, m0)
    x, y, z = axis * (math.sin(math.radians(10)) / magnitude(axis))
    w = math.cos(math.radians(10))
    return np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)],
                     [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)],
                     [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])


def rotated(a, m, a0, m0, still=False):
    rotation = quaternion_rotation(a0, m0)
    out = (a.copy(), m.copy())
    for values, baseline in zip(out, (a0, m0), strict=True):
        if still:
            values[600:] = baseline
        values[CENTER:] = values[CENTER:] @ rotation.T
    return out


def classify(a, m, q):
    jerk = {edge: math.dist(a[edge - 1], a[edge]) * 10 for edge in range(CENTER, CENTER + 5)}
    edge = max(jerk, key=jerk.get)
    label = grade(a, m, jerk, START, STOP, q)
    if label != Grid(a, m).score((START, STOP), q)[0]:
        raise AssertionError("Scalar and native-grid classifiers disagree")
    return label, edge


def endpoint_failures(a, m, edge):
    a0, a1, a2 = (center(a, edge, span) for span in SPANS)
    m0, m1, m2 = (center(m, edge, span) for span in SPANS)
    if not all(map(magnitude, (a0, a1, a2, m0, m1, m2))):
        return {"zero endpoint mean"}, [(False, False)] * len(RULES)
    dip = degrees(a0, m0)
    failures = [
        (degrees(m0, m1) < 2, degrees(m0, m2) < 2),
        (not similar_norm(a0, a1, .03), not similar_norm(a0, a2, .03)),
        (not similar_norm(m0, m1, .01), not similar_norm(m0, m2, .01)),
        (abs(degrees(a1, m1) - dip) > 2, abs(degrees(a2, m2) - dip) > 2),
    ]
    groups = {rule for rule, row in zip(RULES, failures, strict=True) if any(row)}
    if degrees(m1, m2) > 1:
        groups.add("later M means within 1 deg of each other")
    return groups, failures


def later_angle(m, edge):
    """Angle between the later means, using atan2 for the invariance check."""
    first, second = (center(m, edge, span) for span in SPANS[1:])
    return math.degrees(math.atan2(magnitude(np.cross(first, second)), np.dot(first, second)))


def audit(recordings):
    live = Counter()
    still = Counter()
    by_rule = Counter()
    by_endpoint = Counter()
    overlap = Counter()
    off_center = 0
    before_agreement_failures = 0
    changed_agreement = 0
    max_angle_delta = 0.0
    for recording in recordings.values():
        for a, m, a0, m0, q in parents(recording):
            aa, mm = rotated(a, m, a0, m0)
            label, edge = classify(aa, mm, q)
            live[label] += 1
            stationary = classify(*rotated(a, m, a0, m0, still=True), q)[0]
            still[label, stationary] += 1
            if label != "unclassified":
                continue
            off_center += edge != CENTER
            groups, endpoints = endpoint_failures(aa, mm, edge)
            before, after = later_angle(m, edge), later_angle(mm, edge)
            before_agreement_failures += before > 1
            changed_agreement += (before > 1) != (after > 1)
            max_angle_delta = max(max_angle_delta, abs(before - after))
            if not groups:
                raise AssertionError("Unclassified rotation passed all persistent endpoint rules")
            by_rule.update(groups)
            overlap[len(groups)] += 1
            for rule, row in zip(RULES, endpoints, strict=True):
                for endpoint, failure in enumerate(row, 1):
                    by_endpoint[rule, endpoint] += failure
    if live != {"persistent": 114, "quiet": 6, "unclassified": 300}:
        raise AssertionError(f"Native control counts changed: {live}")
    return {
        "original_background": dict(sorted(live.items())),
        "stationary_background_by_original_label": {
            label: {control: still[label, control] for control in ("persistent", "quiet", "brief", "unclassified")}
            for label in sorted(live)
        },
        "unclassified_peak_not_at_implant": off_center,
        "unclassified_later_agreement_failures_before_rotation": before_agreement_failures,
        "unclassified_later_agreement_classification_changes": changed_agreement,
        "unclassified_max_later_angle_delta_deg": max_angle_delta,
        "unclassified_rules": {rule: by_rule[rule] for rule in (*RULES,
                                "later M means within 1 deg of each other", "zero endpoint mean")},
        "unclassified_endpoint_sides": {rule: [by_endpoint[rule, 1], by_endpoint[rule, 2]] for rule in RULES},
        "unclassified_number_of_rules_failed": dict(sorted(overlap.items())),
    }


if __name__ == "__main__":
    recordings, _ = setup(arguments())
    print(json.dumps(audit(recordings), indent=2))
