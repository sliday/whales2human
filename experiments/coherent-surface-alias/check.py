"""Independently recount the primary frozen fit from scalar knot-path checks."""
import argparse
from bisect import bisect_left, bisect_right
from hashlib import sha256
from itertools import product
import json
from math import ceil, isfinite
import os
from pathlib import Path
from statistics import median

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

from scipy.io import loadmat


FILES = (
    ("data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    ("dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    ("echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
)
GROUPS = (1, 2, 19, 20)
CLASSES = ("surface", "prey", "bottom")
FLAGS = ("credited", "independent", "ordered", "coherent")


def load_inputs(base):
    inputs = []
    for suffix, field, digest in FILES:
        path = base / f"sw17_196a_{suffix}.mat"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
        rows = loadmat(path)[field][0]
        if len(rows) != 27:
            raise ValueError(field)
        inputs.append(rows)
    return zip(*inputs)


def depth_at(time, stamps, depth):
    hi = bisect_left(stamps, time)
    if time == stamps[hi]:
        return depth[hi]
    lo = hi - 1
    fraction = (time - stamps[lo]) / (stamps[hi] - stamps[lo])
    return depth[lo] + fraction * (depth[hi] - depth[lo])


def extract(cell, clicks, stamps, depth):
    if cell.ndim != 2 or cell.shape[0] < 2 or cell.shape[1] != 3:
        return "shape"
    times = [float(row[0]) for row in cell]
    delays = [float(row[1]) for row in cell]
    arrivals = [t + d for t, d in zip(times, delays)]
    if (any(not isfinite(t) for t in times + delays + arrivals)
            or any(d <= 0 for d in delays)
            or any(b <= a for a, b in zip(arrivals, arrivals[1:]))):
        return "arrival"
    credited = []
    for t in times:
        lo = bisect_left(clicks, t - .002)
        hi = bisect_right(clicks, t + .002)
        hits = [i for i in range(lo, hi) if abs(t - clicks[i]) <= .001]
        if len(hits) != 1:
            return "index"
        credited.append(hits[0])
    if any(b <= a for a, b in zip(credited, credited[1:])):
        return "index"
    if any(not a - 3 <= clicks[j] < a for a, j in zip(arrivals, credited)):
        return "travel"
    for a in arrivals:
        left, right = (a - 3) - .04, a + .04
        if left < stamps[0] or right > stamps[-1]:
            return "pressure"
        first = bisect_right(stamps, left) - 1
        last = bisect_left(stamps, right)
        if any(not isfinite(z) or z < 0 for z in depth[first:last + 1]):
            return "pressure"

    knots = []
    for a, j in zip(arrivals, credited):
        at_return = depth_at(a, stamps, depth)
        residuals = {}
        for k in range(bisect_left(clicks, a - 3), bisect_left(clicks, a)):
            e = clicks[k]
            residuals[k] = (1500 * (a - e) - depth_at(e, stamps, depth) - at_return) / 2
        knots.append((j, residuals))
    return knots


def records(base):
    selected = {}
    exclusions = {}
    for number, (whale, pressure, echo) in enumerate(load_inputs(base), 1):
        clicks = echo["CLclean"].reshape(-1).tolist()
        if (echo["dive_no"].item() != number or whale["dive_no"].item() != number
                or pressure["name"].item() != "sw17_196a"
                or clicks != whale["CLclean"].reshape(-1).tolist()):
            raise ValueError(f"Bad identity or click join in {number}")
        if number not in GROUPS:
            continue
        start = pressure["dive_start"].item()
        end = pressure["dive_end"].item()
        depth = pressure["depth_data"].reshape(-1).tolist()
        if (not all(isfinite(x) for x in [start, end, *clicks]) or not clicks or end <= start
                or any(b <= a for a, b in zip(clicks, clicks[1:]))
                or pressure["depth_fs"].item() != 25
                or abs(len(depth) - 1 - (end - start) * 25) > 1):
            raise ValueError(f"Bad sample clock in {number}")
        stamps = [start + i / 25 for i in range(len(depth))]
        selected[number], exclusions[number] = {}, {}
        for kind in CLASSES:
            cells = echo[kind]
            if cells.dtype.kind != "O":
                raise ValueError(f"Invalid {kind} array in {number}")
            counts = dict.fromkeys(("eligible", "shape", "arrival", "index", "travel", "pressure"), 0)
            accepted = []
            for cell in cells.flatten(order="F"):
                track = extract(cell, clicks, stamps, depth)
                if isinstance(track, str):
                    counts[track] += 1
                else:
                    counts["eligible"] += 1
                    accepted.append(track)
            selected[number][kind] = accepted
            exclusions[number][kind] = counts
    return selected, exclusions


def primary_flags(track, center, bound, span):
    values = [residuals[j] for j, residuals in track]
    credit_ok = (min(values) >= center - bound and max(values) <= center + bound
                 and max(values) - min(values) <= span)
    possibilities = [
        [(k - j, k, r) for k, r in residuals.items() if k != j and abs(r - center) <= bound]
        for j, residuals in track
    ]
    independent = all(possibilities)
    shift_ok = False
    sequence_ok = False
    for path in product(*possibilities):
        shifts, indices, ranges = zip(*path)
        if max(ranges) - min(ranges) > span:
            continue
        if shifts.count(shifts[0]) == len(shifts):
            shift_ok = sequence_ok = True
            break
        if ((min(shifts) > 0 or max(shifts) < 0)
                and all(a < b for a, b in zip(indices, indices[1:]))):
            sequence_ok = True
    return credit_ok, independent, sequence_ok, shift_ok


def fit(groups):
    local = {
        n: [[residuals[j] for j, residuals in track] for track in groups[n]["surface"]]
        for n in GROUPS
    }
    tallies = {}
    for omitted in GROUPS:
        other = [local[n] for n in GROUPS if n != omitted]
        if min(map(len, other)) < 20:
            tallies[omitted] = None
            continue
        donor = [values for pool in other for values in pool]
        center = median(median(v) for v in donor)
        rank = ceil(len(donor) * .975) - 1
        bound = max(1.0, sorted(max(abs(r - center) for r in v) for v in donor)[rank])
        span = max(1.0, sorted(max(v) - min(v) for v in donor)[rank])
        tallies[omitted] = {}
        for kind in CLASSES:
            tracks = groups[omitted][kind]
            counts = dict.fromkeys(FLAGS, 0)
            for track in tracks:
                for flag, truth in zip(FLAGS, primary_flags(track, center, bound, span)):
                    counts[flag] += truth
            tallies[omitted][kind] = {"n": len(tracks), **counts}
    return tallies


def reduction(tallies, dives):
    if not dives:
        return None
    values = [tallies[n]["prey"] for n in dives]
    return round(sum((row["independent"] - row["coherent"]) / row["n"] for row in values) / len(values), 12)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--show", action="store_true", help="Print the independent counts before comparing.")
    args = parser.parse_args()
    groups, exclusions = records(args.input_dir)
    tallies = fit(groups)
    passing = [
        n for n, t in tallies.items() if t is not None
        and t["surface"]["n"] >= 20 and t["prey"]["n"] >= 50
        and t["surface"]["credited"] / t["surface"]["n"] >= .9
    ]
    reproducible = {
        "eligibility": exclusions, "primary": tallies, "scored_dives": passing,
        "equal_dive_reduction": reduction(tallies, passing),
        "drop_one_reduction": {n: reduction(tallies, [v for v in passing if v != n]) for n in passing},
    }
    actual = json.loads(json.dumps(reproducible))
    if args.show:
        print(json.dumps(actual, indent=2))
    expected = json.loads(Path(__file__).with_name("primary.json").read_text(encoding="utf-8"))
    if expected != actual:
        raise SystemExit("Independent primary results disagree. Run with --show to inspect counts.")
    cells = sum(exclusions[n][kind]["eligible"] for n in GROUPS for kind in CLASSES)
    print(f"Independent primary recount agrees for {cells} eligible tracks and {len(GROUPS)} dives.")


if __name__ == "__main__":
    main()
