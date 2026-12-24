"""Independently rebuild candidate windows and check the scorer's counts and contrasts."""
import argparse
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
import json
from math import fsum
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
import rdata


DATES = {
    "2005-07-18": ("sw05_199a", "sw05_199b"),
    "2017-07-01": ("sw17_182a", "sw17_182b"),
    "2017-07-05": ("sw17_186a", "sw17_186b"),
    "2019-08-29": ("sw19_241a", "sw19_241b"),
    "2019-09-02": ("sw19_244a", "sw19_245a"),
    "2019-09-12": ("sw19_255b", "sw19_255c"),
    "2019-09-16": ("sw19_259a", "sw19_259b"),
}
END = {
    "2017-07-01": datetime.fromisoformat("2017-07-01T22:18:00+00:00").timestamp(),
    "2017-07-05": datetime.fromisoformat("2017-07-06T04:12:00+00:00").timestamp(),
}


def table(path, early):
    digest = ("966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
              if early else "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input digest for {path.name}")
    loaded = rdata.read_rda(path)
    raw = loaded["mtab"]
    columns = (["Tag_ID", "Start_UTC", "depth_first", "fl_rate"] if early
               else ["ind", "datetime", "depth_first", "fluken"])
    result = raw[columns].copy()
    result.columns = ["tag", "t", "depth", "stroke"]
    result["source"] = np.arange(len(raw)) + 1
    result["baseline"] = (raw.Session == "Baseline" if early else loaded["fitBool_baseline"])
    return result


def candidates(frame, tag, deadline):
    g = frame[frame.tag == tag].sort_values("t").reset_index(drop=True)
    t = g.t.to_numpy(float)
    z = g.depth.to_numpy(float)
    stroke = g.stroke.to_numpy(float)
    if not len(t) or np.any(np.diff(t) != 60):
        raise ValueError(f"Invalid minute grid on {tag}")
    valid = (g.baseline.fillna(False).to_numpy(bool) & np.isfinite(z)
             & np.isfinite(stroke) & (stroke >= 0) & (t + 60 <= deadline))
    ok = np.flatnonzero(sliding_window_view(valid, 6).all(axis=1)) + 3
    deep = np.isfinite(z) & (z >= 20)
    starts = np.flatnonzero(np.isfinite(z[:-1]) & (z[:-1] < 20) & deep[1:]) + 1
    ends = np.flatnonzero(deep[:-1] & ~deep[1:]) + 1
    pool = []
    for start in starts:
        later = ends[ends > start]
        if not len(later):
            continue
        end = later[0]
        if not np.isfinite(z[end]):
            continue
        centers = ok[(ok >= start + 8) & (ok <= end - 8) & (z[ok] >= 200)]
        for i in centers:
            change = sum(stroke[i:i + 3]) - sum(stroke[i - 3:i])
            pool.append((int(g.source.iat[i]), float(t[i]), float(t[start]), float(t[end]),
                         (int(i - start), int(end - i), float(z[i]), float((z[i] - z[i - 3]) / 3)),
                         int(change > 0) - int(change < 0)))
    return t, pool


def replacement(pool, target, fixed):
    selected = []
    for candidate in pool:
        if candidate[3] <= fixed[2] or fixed[3] <= candidate[2]:
            distances = [abs(x - y) for x, y in zip(candidate[4], target[4])]
            if all(d <= limit for d, limit in zip(distances, (3, 8, 100, 30))):
                rank = sum(d / limit for d, limit in zip(distances, (3, 8, 100, 30)))
                selected.append((rank, candidate[1], candidate))
    return min(selected)[2] if selected else None


def count(frame, labels, date):
    first, second = [candidates(frame, tag, END.get(date, float("inf"))) for tag in labels]
    anchors = [p for p in first[1] if (p[4][0] - 8) % 6 == 0]
    t = second[0]
    pool_b = {record[1]: record for record in second[1]}
    by_shift = {-60: {}, 0: {}, 60: {}}
    eligible = 0
    for a in anchors:
        offset = a[1] - t[0]
        slot = min(max(int(np.ceil((offset - 30) / 60)), 0), len(t) - 1)
        if abs(t[slot] - a[1]) > 30:
            continue
        for shift, results in by_shift.items():
            b = pool_b.get(t[slot] + shift)
            if b is None:
                continue
            if shift == 0:
                eligible += 1
            aa = replacement(first[1], a, b)
            bb = replacement(second[1], b, a)
            if aa is None or bb is None:
                continue
            row = [a[0], b[0], aa[0], bb[0], a[5] * b[5], a[5] * bb[5], aa[5] * b[5]]
            results[a[0]] = ((a[2], b[2]), row)
    return by_shift, eligible, len(anchors)


def totals(results):
    groups = defaultdict(list)
    for pair, row in results.values():
        groups[pair].append(row[4] - (row[5] + row[6]) / 2)
    return len(results), len(groups), mean(map(mean, groups.values())) if groups else None


def check(paths, locators):
    script = Path(__file__).with_name("score.py")
    raw = subprocess.check_output([sys.executable, "-I", "-X", "utf8", str(script), *paths], text=True)
    reference = json.loads(raw)
    original, recent = (table(Path(path), early) for path, early in zip(paths, (True, False)))
    recomputed = {}
    shifted = defaultdict(dict)
    for date, pair in DATES.items():
        frame = original if date < "2019" else recent
        scans, eligible, anchors = count(frame, pair, date)
        windows, dives, gain = totals(scans[0])
        item = reference["dates"][date]
        expected = tuple(item[field] for field in ("anchors", "eligible", "windows", "dive_pairs"))
        assert (anchors, eligible, windows, dives) == expected, date
        if windows:
            assert abs(gain - item["gain"]) < 1e-12, date
            recomputed[date] = (windows, dives, gain)
        shared = set.intersection(*(set(scan) for scan in scans.values()))
        for shift, scan in scans.items():
            if locators is not None:
                assert [row for _, row in scan.values()] == locators[date][str(shift)], (date, shift)
            shifted[shift][date] = totals({i: value for i, value in scan.items() if i in shared})

    total = reference["total"]
    assert sum(v[0] for v in recomputed.values()) == total["windows"]
    assert sum(v[1] for v in recomputed.values()) == total["dive_pairs"]
    assert len(recomputed) == total["dates"]
    gains = [v[2] for v in recomputed.values()]
    overall = mean(gains)
    assert abs(overall - total["gain"]) < 1e-12
    for date, expected in reference["without_date"].items():
        assert abs(mean(v[2] for d, v in recomputed.items() if d != date) - expected) < 1e-12

    rng = np.random.default_rng(354)
    resampled = [fsum(gains[i] for i in row) / len(gains)
                 for row in rng.integers(len(gains), size=(10000, len(gains)))]
    interval = np.quantile(resampled, [.025, .975])
    np.testing.assert_allclose(interval, reference["interval"], rtol=0, atol=1e-12)
    shift_effects = {}
    coverage = total["dive_pairs"] >= 30 and sum(v[1] >= 2 for v in recomputed.values()) >= 5
    for shift, stats in shifted.items():
        selected = [v for v in stats.values() if v[0]]
        expected = reference["clock_common"][str(shift)]
        assert (sum(v[0] for v in selected), sum(v[1] for v in selected), len(selected)) == (
            expected["windows"], expected["dive_pairs"], expected["dates"])
        shift_effects[shift] = mean(v[2] for v in selected)
        assert abs(shift_effects[shift] - expected["gain"]) < 1e-12
        coverage &= expected["dive_pairs"] >= 20 and expected["dates"] >= 5

    gates = [overall >= .1, interval[0] > 0,
             all(mean(gains[:i] + gains[i + 1:]) > 0 for i in range(len(gains))),
             shift_effects[-60] > 0 and shift_effects[60] > 0]
    verdict = "inconclusive coverage" if not coverage else "supported" if all(gates) else "unsupported"
    assert verdict == reference["verdict"]
    print(f"{total['windows']} windows, {total['dive_pairs']} dive pairs, "
          f"{total['dates']} dates, gain {overall:+.6f}, {verdict}")
    if locators is not None:
        print("All actual and replacement row locators and sign scores agree at the three alignments.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("early")
    parser.add_argument("late")
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    locators = None
    if args.private_cases:
        locators = json.loads(args.private_cases.read_text(encoding="utf-8"))
    check([args.early, args.late], locators)


if __name__ == "__main__":
    main()
