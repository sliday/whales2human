"""Independent recount from hunts.csv and the two localizations. No scorer imports."""
import csv
import hashlib
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np


def distance(a, b):
    delta = abs(a - b) % 360
    return min(delta, 360 - delta)


def is_echo(four, vicinity):
    delays = [[t - s for s, v, _, y in vicinity
               if .008 <= t - s <= 1.25 and distance(x, v) >= 12 and y > z]
              for t, x, _, z in four]
    return any(max(triple) - min(triple) <= .01
               for group in combinations(delays, 3) for triple in product(*group))


def scan(points, p, bearing, height, lower=0):
    block, vetoed = [], 0
    first, any_fit = None, False
    for point in points:
        t, x, y, _ = point
        if not p-65 <= t < p-5 or abs(y - height) > 8:
            continue
        if not lower <= distance(bearing, x) < lower + 6:
            continue
        if block and t - block[-1][0] < .25:
            continue
        block = block[-3:] + [point]
        if len(block) < 4 or any(not .25 < b[0] - a[0] < 1.6 for a, b in zip(block, block[1:])):
            continue
        if any(distance(a[1], b[1]) > 4 or abs(a[2] - b[2]) > 6 for a, b in combinations(block, 2)):
            continue
        any_fit = True
        if is_echo(block, points):
            vetoed += 1
        elif first is None:
            first = block
    return first, any_fit, vetoed


def marker_counts(strong, bearing, at, direction):
    cells = Counter()
    for t, a, _, _ in strong:
        if distance(a, bearing) < 6:
            cell = int((t-at) // 5)
            if -24 <= cell < 24:
                cells[cell if direction == "start" else -1-cell] += 1
    return min(cells, default=-1) >= 0 and cells[0] >= 2 and sum(v >= 2 for v in cells.values()) >= 10


def examine(r, row, a, b, source, seen):
    name = row["recording"]
    if (name, row["recorder"]) != (r["recording"], r["deployment"]):
        raise ValueError(name)
    with np.load(source / "arrivals" / (name + ".npz"), allow_pickle=False) as z:
        strong, relaxed, clip, seconds, noise = (z[k] for k in ("strong", "relaxed", "clip", "seconds", "noise"))
    az, bz, p, q, h = int(a[1]), int(b[1]), 5*int(a[3]), 5*int(b[3]), float(b[4])
    left, right = min(p, q), max(p, q)
    reasons = []
    if left < 120 or right+120 > seconds:
        reasons.append("edge")
    if any(left-120 <= x < right+120 for x in clip):
        reasons.append("clip")
    marks = strong.tolist()
    if not marker_counts(marks, az, p, "stop"):
        reasons.append("A")
    if not marker_counts(marks, bz, q, "start"):
        reasons.append("B")
    if r["audit"] != ("+".join(reasons) or "ok") or int(r["lag"]) != q-p:
        raise ValueError("eligibility")
    if reasons:
        return
    window = right - left
    med = [np.median(noise[t:t+window]) for t in (left-window, left, right)]
    if not np.isfinite(med).all() or abs(float(r["noise_dB"]) - (med[1] - (med[0]+med[2])/2)) > .00000051:
        raise ValueError("noise")
    points = sorted(v for v in relaxed.tolist() if p-67 <= v[0] < p-5)
    control_flags = []
    for k in range(24):
        angle = (bz + k * 15) % 360
        if k and (distance(angle, az) < 90 or any(q-120 <= t < q and distance(x, angle) < 6
                                                 for t, x, _, _ in marks)):
            control_flags.append("-")
            continue
        first, any_fit, vetoed = scan(points, p, angle, h)
        edge = scan(points, p, angle, h, 6)[0]
        bits = "".join("1" if b else "0" for b in (first, first and p-first[-1][0] > 10, any_fit, edge))
        if k:
            control_flags.append(bits)
        else:
            if bits != "".join(r[c] for c in ("prior", "earlier", "no_veto", "outside")) or vetoed != int(r["vetoes"]):
                raise ValueError("real bearing")
            key = (r["line"], r["A"], r["B"], str(p), str(q))
            if first != seen.pop(key, None):
                raise ValueError("first train")
            if first and abs(float(r["lead_s"]) - (p-first[-1][0])) > .00000051:
                raise ValueError("lead")
    if control_flags != r["rotated"].split():
        raise ValueError("rotations")
    n = sum(x != "-" for x in control_flags)
    if n != int(r["controls"]):
        raise ValueError("number of rotations")
    if n >= 3 and q > p:
        return int(r["prior"]) - Fraction(sum(x.startswith("1") for x in control_flags), n)


def main(root):
    table = root / "hunts.csv"
    if hashlib.sha256(table.read_bytes()).hexdigest() != "ea7c00c57a0f61654468caa7495196d8db852dc74f71babaf83800d965658435":
        raise ValueError("wrong hunts release")
    with (root / "cases.csv").open() as f:
        cases = list(csv.DictReader(f))
    with (root / "witnesses.csv").open() as f:
        seen = {}
        for w in list(csv.reader(f))[1:]:
            seen.setdefault(tuple(w[:5]), []).append(list(map(float, w[5:])))
    pending = {(c["line"], c["A"], c["B"], c["p"], c["q"]): c for c in cases}
    scores = []
    with table.open() as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            events = [x.split(":") for x in row["events"].split()]
            for x, y in combinations(events, 2):
                if x[2] == y[2] or x[0] == y[0] or max(float(x[4]), float(y[4])) >= 45:
                    continue
                if distance(float(x[1]), float(y[1])) < 90 or abs(int(x[3])-int(y[3])) not in range(4, 12):
                    continue
                a, b = (x, y) if x[2] == "stop" else (y, x)
                r = pending.pop((str(line), a[0], b[0], str(5*int(a[3])), str(5*int(b[3]))))
                try:
                    diff = examine(r, row, a, b, root, seen)
                except ValueError as err:
                    raise ValueError(f"line {line}, IDs {a[0]} {b[0]}: {err}") from err
                if diff is not None:
                    scores.append(diff)
    if pending or seen or len(cases) != 86:
        raise ValueError("unmatched rows")
    print("Verified", len(cases), "pairs including all rotations and first trains")
    print("Matched forwards", len(scores), "net", sum(scores, Fraction()) / len(scores))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
