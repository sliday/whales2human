"""Recount the native-grid classification using scalar geometry and exact rates."""

from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
import json
import math
import os
from pathlib import Path
from statistics import mean
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

# Under python -I, import only the adjacent release readers and CLI.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import annotations, arguments, setup


def samples(start, stop, closed=True):
    lower = math.floor(start * 10)
    upper = math.ceil(stop * 10)
    for i in range(lower, upper + 1):
        t = Decimal(i) / 10
        if start <= t and (t < stop or (closed and t == stop)):
            yield i


def magnitude(v):
    return math.hypot(*v)


def difference(u, v):
    return tuple(x - y for x, y in zip(u, v))


def degrees(u, v):
    cross = (u[1] * v[2] - u[2] * v[1],
             u[2] * v[0] - u[0] * v[2],
             u[0] * v[1] - u[1] * v[0])
    dot = math.fsum(x * y for x, y in zip(u, v))
    return math.degrees(math.atan2(magnitude(cross), dot))


def center(track, edge, offsets):
    return tuple(math.fsum(float(track[edge + i, axis]) for i in offsets) / len(offsets)
                 for axis in range(3))


def similar_norm(before, after, tolerance):
    return abs(magnitude(before) - magnitude(after)) <= tolerance * magnitude(before)


def grade(a, m, jerk, start, stop, q, stride=1, phase=0):
    edge = max((i for i in samples(start, stop) if i % stride == phase), key=lambda i: jerk[i])
    if jerk[edge] <= q:
        return "quiet"
    offsets = tuple([i for i in span if i % stride == 0]
                    for span in (range(-9, -3), range(4, 10), range(10, 16)))
    a0, a1, a2 = (center(a, edge, span) for span in offsets)
    m0, m1, m2 = (center(m, edge, span) for span in offsets)
    if not all(map(magnitude, (a0, a1, a2, m0, m1, m2))):
        return "unclassified"
    above = any(magnitude(difference(a[i], a0)) >= .03 * magnitude(a0) for i in (edge - stride, edge))
    a_back = all(degrees(a0, v) <= 2 and similar_norm(a0, v, .03) for v in (a1, a2))
    m_stays = all(degrees(m0, v) <= 1 and similar_norm(m0, v, .01)
                  for v in (m1, m2, *m[edge-2:edge+3:stride]))
    if above and a_back and m_stays:
        return "brief"
    keeps_dip = all(abs(degrees(a0, m0) - degrees(aa, mm)) <= 2
                    and similar_norm(a0, aa, .03) and similar_norm(m0, mm, .01)
                    for aa, mm in ((a1, m1), (a2, m2)))
    if keeps_dip and min(degrees(m0, m1), degrees(m0, m2)) >= 2 and degrees(m1, m2) <= 1:
        return "persistent"
    return "unclassified"


def summarize(seen):
    tags = defaultdict(list)
    for day, tag, focal, pre, near in seen.values():
        tags[day, tag].append((focal, pre, near))
    day_results = defaultdict(list)
    group_counts = defaultdict(Counter)

    def group(day):
        return {"2015-04-01": "2015-03-31", "2015-04-10": "2015-04-07"}.get(day, day)

    for (day, _), rows in tags.items():
        totals = Counter(role for role, _, _ in rows)
        if len(totals) != 2:
            continue
        group_counts[group(day)].update(totals)
        numbers = []
        for kind in ("brief", "persistent"):
            by_role = Counter()
            for role, pre, near in rows:
                if near == kind:
                    by_role[role] += 1
                if pre == kind:
                    by_role[role] -= 1
            numbers.append(Fraction(by_role[1], totals[1]) - Fraction(by_role[0], totals[0]))
        day_results[day].append(numbers)
    groups = defaultdict(list)
    for day, effects in day_results.items():
        if min(group_counts[group(day)].values()) >= 10:
            groups[group(day)].append(tuple(map(mean, zip(*effects))))
    return {key: tuple(map(mean, zip(*value))) for key, value in sorted(groups.items())}


def recount(args):
    recordings, _ = setup(args)
    by_tag, _, _ = annotations(args.retag, args.dialogues)
    seen = {}
    for tag, item in recordings.items():
        if not by_tag[tag]:
            continue
        a, m, p = item.data()
        bad = ~(np.isfinite(a).all(axis=1) & np.isfinite(m).all(axis=1) & np.isfinite(p))
        bad |= ~(a.any(axis=1) & m.any(axis=1))
        jerk = [math.nan] + [math.dist(a[i - 1], a[i]) * 10 for i in range(1, len(a))]
        on, off = item.wear
        for mark in by_tag[tag]:
            start, end = mark.start, mark.end
            begin, finish = start - 61, end + 2
            if begin < on or finish > off:
                continue
            i = math.ceil(begin * 10)
            j = math.floor(finish * 10) + 1
            if i < 0 or j > len(a) or bad[i:j].any():
                continue
            left = (start - 1 - (end - start), start - 1)
            right = start, end
            if min(p[i] for i in (*samples(*left), *samples(*right))) < 1:
                continue
            sorted_history = sorted(jerk[i] for i in samples(start - 60, start - 10, closed=False))
            q = percentile(sorted_history)
            seen[mark.line] = item.day, tag, mark.focal, grade(a, m, jerk, *left, q), grade(a, m, jerk, *right, q)
    return seen


def percentile(sorted_history):
    rank = Fraction(95, 100) * (len(sorted_history) - 1)
    lo = math.floor(rank)
    return sorted_history[lo] + float(rank - lo) * (sorted_history[lo + 1] - sorted_history[lo])


def check_implants(recordings):
    tally = Counter()
    for item in recordings.values():
        a, m, p = item.data()
        on, off = item.wear
        used = 0
        for t in range(5, (len(p) - 1) // 10, 10):
            if t - 61 < on or t + 2 > off:
                continue
            i = t * 10
            a_local, m_local, p_local = a[i-610:i+21], m[i-610:i+21], p[i-610:i+21]
            if len(p_local) != 631 or min(p_local[590:]) < 1:
                continue
            if not all(np.isfinite(c).all() for c in (a_local, m_local, p_local)):
                continue
            if not a_local.any(axis=1).all() or not m_local.any(axis=1).all():
                continue
            history = sorted(math.dist(a_local[j - 1], a_local[j]) * 10 for j in range(10, 510))
            q = percentile(history)
            if max(math.dist(a_local[j-1], a_local[j]) * 10 for j in range(600, 626)) > q:
                continue
            a0 = center(a_local, 610, range(-9, -3))
            m0 = center(m_local, 610, range(-9, -3))
            if not magnitude(a0) or not magnitude(m0) or not 30 <= degrees(a0, m0) <= 150:
                continue
            # Derive a rotation matrix from a unit quaternion.
            axis = np.cross(a0, m0)
            x, y, z = axis * (math.sin(math.radians(10)) / magnitude(axis))
            w = math.cos(math.radians(10))
            rotation = np.array([[1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)],
                                 [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)],
                                 [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)]])
            for variant in ("quiet", "one sample", "two samples", "rotation"):
                aa, mm = a_local.copy(), m_local.copy()
                if variant == "rotation":
                    aa[610:] = aa[610:] @ rotation.T
                    mm[610:] = mm[610:] @ rotation.T
                if variant in ("one sample", "two samples"):
                    aa[610:611 + (variant == "two samples")] += np.array(a0) / 5
                for stride, phase in ((1, 0), (2, 0), (2, 1)):
                    history = sorted(math.dist(aa[j-stride], aa[j]) * 10 / stride
                                     for j in range(10, 510) if j % stride == phase)
                    series = {j: math.dist(aa[j-stride], aa[j]) * 10 / stride
                              for j in range(610, 615) if j % stride == phase}
                    label = grade(aa, mm, series, Decimal(61), Decimal("61.4"),
                                  percentile(history), stride, phase)
                    tally[variant, stride, phase, label] += 1
            used += 1
            if used == 20:
                break
    return tally


def run(args):
    seen = recount(args)
    if args.cases is not None:
        original = json.loads(args.cases.read_text(encoding="utf-8-sig"))
        comparison = {rec["line"]: (rec["day"], rec["tag"], rec["focal"], *rec["native"])
                      for rec in original}
        differences = [line for line in sorted(seen.keys() | comparison.keys())
                       if seen.get(line) != comparison.get(line)]
        if differences:
            raise ValueError(f"Disagreement at {len(differences)} retag rows: {differences[:10]}")
    groups = summarize(seen)
    names = ("quiet", "brief", "persistent", "unclassified")
    counts = Counter((r[2], stage, outcome) for r in seen.values()
                     for stage, outcome in enumerate(r[3:]))
    print("Native rows:", len(seen), "groups:", len(groups))
    for label in (1, 0):
        print("Focal" if label else "Nonfocal",
              [[counts[label, stage, name] for name in names] for stage in (0, 1)], names)
    for key, numbers in groups.items():
        print(key, *(f"{float(x):+.8f}" for x in (*numbers, numbers[0] - numbers[1])))
    if groups:
        brief, persistent = map(mean, zip(*groups.values()))
        print(f"Native effects: brief {float(brief):+.8f}, persistent {float(persistent):+.8f}, "
              f"contrast {float(brief - persistent):+.8f}")
    recordings, _ = setup(args)
    recovered = check_implants(recordings)
    for variant, expected in (("quiet", "quiet"), ("one sample", "brief"),
                              ("two samples", "brief"), ("rotation", "persistent")):
        print("Controls", variant, [
            (recovered[variant, step, phase, expected],
             sum(recovered[variant, step, phase, label] for label in names))
            for step, phase in ((1, 0), (2, 0), (2, 1))
        ])


if __name__ == "__main__":
    run(arguments())
