"""Independent census of listed/unlisted opportunities and caliper support."""
import argparse
from collections import Counter
import csv
from itertools import accumulate
from math import ceil, isfinite
import os
from pathlib import Path
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat


META = Path(__file__).resolve().parent.parent / "behaviour-labels"
PANELS = (("sw14_119a", "sw14_119b"), ("sw15_078a", "sw15_078c"),
          ("sw15_090a", "sw15_090b"), ("sw15_091a", "sw15_091b"))
SKIP = {"sw15_078c": 16346, "sw15_091a": 6432}


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def catalogue(path, tag):
    out = {}
    for num, row in enumerate(rows(path), 2):
        if row["Tag"] != tag[:2] + tag[5:]:
            continue
        try:
            t = float(row["TsTo"])
        except ValueError:
            continue
        if not isfinite(t):
            continue
        n = int(row["nClicks"]) if row["nClicks"].isdigit() else 0
        gaps = []
        for i in range(1, min(n, 41)):
            try:
                value = float(row[f"ICI{i}"])
            except ValueError:
                break
            if not isfinite(value) or value <= 0:
                break
            gaps.append(value)
        focal = row["Focal"]
        valid = 4 <= n <= 41 and len(gaps) == n-1 and focal in ("0.0", "1.0")
        out[num] = (t, focal, np.asarray(gaps), valid)
    return out


def comparable(a, b):
    if not (a[3] and b[3] and len(a[2]) == len(b[2])):
        return False
    return np.max(np.abs(a[2]-b[2])) <= .002


def clean_clicks(catalog, key):
    focus = np.asarray(list(accumulate(catalog[key][2], initial=catalog[key][0])))
    for other, (t, _, gaps, _) in catalog.items():
        if key == other or t > focus[-1]+.002 or t+sum(gaps) < focus[0]-.002:
            continue
        other_clicks = np.asarray(list(accumulate(gaps, initial=t)))
        if np.any(abs(focus[:, None] - other_clicks) <= .002):
            return False
    return True


def in_bounds(tag, low, high, wear):
    on, off = wear[tag]
    crosses_skip = low <= SKIP.get(tag, float("inf")) <= high
    fault = tag == "sw14_119b" and low <= 1023.2 and high >= 1019.2
    return low >= on+30 and high < off-30 and not (crosses_skip or fault)


def calibration(a, b, left, right, parity, wear):
    lhs = [i for i, entry in a.items() if i % 2 != parity and entry[3]]
    rhs = [j for j, entry in b.items() if entry[3]]
    edges = [(round(b[j][0]-a[i][0]), i, j) for i in lhs for j in rhs if comparable(a[i], b[j])]
    modes = Counter(edge[0] for edge in edges).most_common(2)
    if not modes or modes[0][1] < 5 or (len(modes) > 1 and modes[0][1] == modes[1][1]):
        return []
    subset = [(i, j) for k, i, j in edges if k == modes[0][0]]
    return [(i, j) for i, j in subset
            if sum(x == i or y == j for x, y in subset) == 1
            and in_bounds(left, a[i][0], a[i][0]+sum(a[i][2]), wear)
            and in_bounds(right, b[j][0], b[j][0]+sum(b[j][2]), wear)]


def classification(a, b, left, right, wear):
    result = []
    dual_focal = 0
    for fold in (0, 1):
        anchors = calibration(a, b, left, right, fold, wear)
        estimated = {}
        for i, (t, focal, gaps, valid) in a.items():
            if i % 2 != fold or focal != "1.0" or not valid:
                continue
            earlier = [(x, y) for x, y in anchors if t-180 <= a[x][0] < t-1]
            later = [(x, y) for x, y in anchors if t+1 < a[x][0] <= t+180]
            if not earlier or not later:
                continue
            x0, y0 = max(earlier, key=lambda ids: (a[ids[0]][0], ids[0]))
            x1, y1 = min(later, key=lambda ids: (a[ids[0]][0], ids[0]))
            shifts = (b[y0][0]-a[x0][0], b[y1][0]-a[x1][0])
            q = t+sum(shifts)/2
            if (abs(shifts[0]-shifts[1]) <= .15
                    and in_bounds(left, a[x0][0], a[x1][0]+sum(a[x1][2]), wear)
                    and in_bounds(right, min(b[y0][0], q), max(q, b[y1][0]+sum(b[y1][2])), wear)):
                estimated[i] = q
        neighbors = {i: [j for j in b if q-.25 <= b[j][0] <= q+.25] for i, q in estimated.items()}
        reverse = Counter(j for i, js in neighbors.items() for j in js if comparable(a[i], b[j]))
        for i, js in neighbors.items():
            if not clean_clicks(a, i):
                continue
            if js:
                first = min(js, key=lambda j: (b[j][0], j))
                if clean_clicks(b, first) and any(
                        b[j][1] == "1.0" and comparable(a[i], b[j]) for j in js):
                    dual_focal += 1
            if not js:
                result.append((i, 0, estimated[i], None))
            elif len(js) == 1:
                j = js[0]
                if b[j][1] == "0.0" and reverse[j] == 1 and clean_clicks(b, j):
                    result.append((i, 1, estimated[i], j))
    return result, dual_focal


def sensor_context(data, tag, t, span, wear, position):
    accel, depth = data["A"], data["p"]
    def index(secs):
        return ceil(10*secs-1e-8)
    start = index(t-10.5)
    end = max(t+5.5, t+span+5)
    stop = index(end)
    low = (start-50)/10
    if (start < 50 or stop > len(depth) or not in_bounds(tag, low, end, wear)
            or any(low < hi and end > lo for lo, hi in position)):
        return None
    if not np.isfinite(accel[start:stop]).all() or not np.isfinite(depth[start-50:stop]).all():
        return None
    if min(depth[start-50:stop]) < -5 or max(depth[start-50:stop]) > 1300:
        return None
    if any(abs(depth[k] - median(depth[k-50:k])) > 8 for k in range(start, stop)):
        return None
    if any(not .5 <= np.linalg.norm(sum(accel[index(t-j):index(t-j+1)])/10) <= 1.5
           for j in (4, 3, 2)):
        return None
    now = sum(depth[index(t-2):index(t-1)])/10
    old = sum(depth[index(t-7):index(t-6)])/10
    return now, (now-old)/5


def tally(args, left, right, wear, moved):
    totals = Counter()
    for a_tag, b_tag in ((left, right), (right, left)):
        a, b = (catalogue(args.retag, tag) for tag in (a_tag, b_tag))
        da, db = (loadmat(args.s06 / (tag+"prh10.mat"), variable_names=["A", "p"],
                          squeeze_me=True) for tag in (a_tag, b_tag))
        acoustic, dual_focal = classification(a, b, a_tag, b_tag, wear)
        totals["dual-focal"] += dual_focal
        totals.update(("acoustic", label) for _, label, _, _ in acoustic)
        if left == "sw15_078a":
            expected_direction = (0, 9) if a_tag == left else (1, 0)
            direction = Counter(label for _, label, _, _ in acoustic)
            assert (direction[1], direction[0]) == expected_direction
            if a_tag == left:
                unlisted = [(i, q) for i, label, q, _ in acoustic if label == 0]
                ids, times = zip(*unlisted)
                sample_index = [ceil(10*q-1e-8) for q in times]
                pressure = db["p"][sample_index]
                span = max(times) - min(times)
                assert (min(ids), max(ids)) == (1338, 1382)
                assert 75.6 < span < 75.7 and np.isfinite(pressure).all() and pressure.max() <= 1.1
                print(f"078 unlisted A rows {min(ids)}–{max(ids)}; B onset span {span:.3f} s; "
                      f"maximum onset depth {pressure.max():.3f} m; below 1 m {(pressure < 1).sum()}/{len(ids)}")
        for variant in ("kept", "no-moved"):
            eligible = {0: [], 1: []}
            for i, label, q, _ in acoustic:
                t, _, gaps, _ = a[i]
                span = float(sum(gaps))
                apos, bpos = (moved.get(tag, ()) if variant == "kept" else () for tag in (a_tag, b_tag))
                aa = sensor_context(da, a_tag, t, span, wear, apos)
                bb = sensor_context(db, b_tag, q, span, wear, bpos)
                if aa is not None and bb is not None:
                    eligible[label].append((len(gaps), t, span, aa[0], bb[0], aa[1], bb[1]))
            totals.update((variant, 1) for _ in eligible[1])
            totals.update((variant, 0) for _ in eligible[0])
            limits = (0, 60, .15, 10, 10, .3, .3)
            # A stronger zero: even with reuse, no opposite-class edge passes all calipers.
            totals[(variant, "edge")] += sum(
                all(abs(x-y) <= cap for x, y, cap in zip(l, r, limits))
                for l in eligible[1] for r in eligible[0]
            )
    return tuple(totals[key] for key in (("acoustic", 1), ("acoustic", 0), ("kept", 1),
                 ("kept", 0), ("kept", "edge"), ("no-moved", 1), ("no-moved", 0),
                 ("no-moved", "edge"), "dual-focal"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s06", type=Path, required=True)
    parser.add_argument("--retag", type=Path, required=True)
    args = parser.parse_args()
    wear = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in rows(META / "deployments.csv")}
    moved = {}
    for row in rows(META / "bouts.csv"):
        if row["tag_position"] == "moved":
            moved.setdefault(row["tag"], []).append((int(row["start_s"]), int(row["end_s"])))
    expected = ((14, 0, 11, 0, 0, 11, 0, 0, 64), (1, 9, 0, 0, 0, 1, 9, 0, 0),
                (47, 0, 0, 0, 0, 47, 0, 0, 8), (36, 0, 0, 0, 0, 36, 0, 0, 12))
    print("panel acoustic-list acoustic-unlist kept-list kept-unlist kept-edges",
          "no-moved-list no-moved-unlist no-moved-edges dual-focal")
    conflicts = []
    for (a, b), target in zip(PANELS, expected):
        actual = tally(args, a, b, wear, moved)
        print(a[5:8], *actual)
        assert actual == target, (a, b, actual, target)
        conflicts.append(actual[-1])
    print("Dual-focal ambiguity exclusions:", sum(conflicts))
    print("Verified zero comparator edges in all three encounter groups.")


if __name__ == "__main__":
    main()
