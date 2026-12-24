#!/usr/bin/env python3
"""Score terminal cuts of the pinned S06 pressure profiles."""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "experiments" / "translator" / "sensors.sha256"
CUTS = (0, 1, 2, 5, 10, 30, 60, 120, 300)
RELEASE_FLAGS = {
    "sw15_061b": 26830, "sw15_078a": 35600, "sw15_085a": 34260,
    "sw15_090b": 32485, "sw14_106a": 30655, "sw14_106b": 32175,
    "sw14_114b": 23390, "sw14_119a": 33470, "sw14_119b": 31620,
}
DATES = {
    "sw14_106a": "2014-04-16", "sw14_106b": "2014-04-16",
    "sw14_114a": "2014-04-24", "sw14_114b": "2014-04-24",
    "sw14_119a": "2014-04-29", "sw14_119b": "2014-04-29",
    "sw15_061b": "2015-03-02", "sw15_078a": "2015-03-19",
    "sw15_078b": "2015-03-19", "sw15_078c": "2015-03-19",
    "sw15_085a": "2015-03-26", "sw15_090a": "2015-03-31",
    "sw15_090b": "2015-03-31", "sw15_091a": "2015-04-01",
    "sw15_091b": "2015-04-01", "sw15_097a": "2015-04-07",
    "sw15_100a": "2015-04-10", "sw15_100b": "2015-04-10",
    "sw16_103a": "2016-04-12", "sw16_115b": "2016-04-24",
    "sw16_133a": "2016-05-12",
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_manifest():
    rows = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, name = line.split(maxsplit=1)
        rows[Path(name).name] = expected.lower()
    return rows


def depth_trace(raw):
    raw = np.asarray(raw, dtype=float)
    if raw.ndim != 1 or raw.size < 2 or not np.isfinite(raw).all():
        raise ValueError("p must be a finite 1-D vector with at least two samples")
    raw = raw.copy()
    raw[0] = raw[1]
    depth = np.roll(median_filter(raw, size=5, mode="nearest"), 2)
    depth[:4] = np.nan
    return depth


def events(depth):
    # No minimum dive depth: any >10 m excursion between confirmed shallow runs qualifies.
    shallow = np.asarray(depth <= 10.0, dtype=np.int8)
    if shallow.size < 50:
        return []
    run = np.convolve(shallow, np.ones(50, dtype=np.int16), mode="valid") == 50
    starts = np.flatnonzero(run)
    if starts.size == 0:
        return []
    components = []
    first = previous = int(starts[0])
    for item in starts[1:]:
        item = int(item)
        if item != previous + 1:
            components.append((first, previous + 49))
            first = item
        previous = item
    components.append((first, previous + 49))
    result = []
    for (left_start, left_end), (right_start, _) in zip(components, components[1:]):
        start = left_end + 1
        end = right_start
        if start < end:
            result.append((start, end))
    return result


def load_profiles(data):
    manifest = parse_manifest()
    listed = sorted(manifest)
    missing = [name for name in listed if not (data / name).is_file()]
    if missing:
        raise SystemExit("missing pinned S06 files: " + ", ".join(missing))
    wrong = [(name, manifest[name], sha256(data / name)) for name in listed
             if sha256(data / name) != manifest[name]]
    if wrong:
        raise SystemExit("S06 SHA-256 mismatch: " + repr(wrong))
    names = [name for name in listed if name.endswith("prh10.mat")]
    if len(names) != 21:
        raise SystemExit(f"expected 21 prh10 files, found {len(names)}")
    profiles = []
    exclusions = []
    for name in names:
        path = data / name
        tag = name.removesuffix("prh10.mat")
        date = DATES.get(tag)
        if date is None:
            raise SystemExit(f"missing frozen date mapping for {tag}")
        loaded = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        fs = float(loaded["fs"])
        if fs != 10.0:
            exclusions.append((tag, date, f"fs={fs:g}, expected 10"))
            continue
        try:
            depth = depth_trace(loaded["p"])
        except ValueError as exc:
            exclusions.append((tag, date, str(exc)))
            continue
        found = events(depth)
        if not found:
            exclusions.append((tag, date, "no paired 5-second shallow boundaries"))
            continue
        start, end = found[-1]
        profiles.append((tag, date, depth, start, end))
    return profiles, exclusions, len(listed)


def calculate(profiles):
    cases = []
    for tag, date, depth, start, end in profiles:
        n = len(depth)
        for k in CUTS:
            prefix_n = n - 10 * k
            if prefix_n < 5:
                prefix_n = max(0, prefix_n)
                prefix = depth[:prefix_n]
                current = []
                usable = False
            else:
                prefix = depth[:prefix_n]
                current = events(prefix)
                usable = True
            confirmed = any(b == end for _, b in current)
            exact = any(a == start and b == end for a, b in current)
            last_time = (prefix_n - 1) / 10 if prefix_n else float("nan")
            bias = last_time - end / 10 if prefix_n else float("nan")
            last_depth = float(prefix[-1]) if prefix_n and np.isfinite(prefix[-1]) else float("nan")
            cases.append({"tag": tag, "date": date, "k": k, "confirmed": int(confirmed),
                          "exact": int(exact), "usable": int(usable), "bias": bias,
                          "last_depth": last_depth})
    return cases


def write_results(cases, path):
    grouped = defaultdict(list)
    for case in cases:
        grouped[(case["date"], case["k"])].append(case)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("date", "cut_s", "profiles", "unresolved", "exact_end", "median_bias_s", "q1_bias_s", "q3_bias_s", "min_bias_s", "max_bias_s"))
        for (date, k), group in sorted(grouped.items()):
            biases = np.asarray([r["bias"] for r in group if np.isfinite(r["bias"])], dtype=float)
            if biases.size:
                stats = [float(np.median(biases)), float(np.quantile(biases, .25)),
                         float(np.quantile(biases, .75)), float(np.min(biases)), float(np.max(biases))]
                vals = [f"{v:.3f}" for v in stats]
            else:
                vals = ["NA"] * 5
            writer.writerow((date, k, len(group), sum(1-r["confirmed"] for r in group),
                             sum(r["exact"] for r in group), *vals))


def release_overlaps(profiles):
    rows = []
    for tag, date, depth, start, end in profiles:
        if tag not in RELEASE_FLAGS:
            continue
        flag = RELEASE_FLAGS[tag]
        guard = flag - 30
        if start / 10 < guard < end / 10:
            peak = float(np.max(depth[start:end + 1]))
            rows.append({"tag": tag, "date": date, "flag": flag, "guard": guard,
                         "start": start / 10, "end": end / 10,
                         "end_after_guard": end / 10 - guard, "peak": peak})
    return rows


def write_release_overlaps(rows, path):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("date", "tag", "flag_s", "usable_stop_s", "reference_start_s",
                         "reference_end_s", "end_after_stop_s", "reference_peak_m"))
        for r in rows:
            writer.writerow((r["date"], r["tag"], r["flag"], r["guard"],
                             f"{r['start']:.1f}", f"{r['end']:.1f}",
                             f"{r['end_after_guard']:.1f}", f"{r['peak']:.1f}"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path, help="external S06 directory")
    args = parser.parse_args()
    profiles, exclusions, pinned = load_profiles(args.data)
    cases = calculate(profiles)
    output = ROOT / "experiments" / "terminal-censoring" / "results.tsv"
    write_results(cases, output)
    overlaps = release_overlaps(profiles)
    overlap_path = ROOT / "experiments" / "terminal-censoring" / "release-overlaps.tsv"
    write_release_overlaps(overlaps, overlap_path)
    affected = {row["tag"] for row in overlaps}
    remaining = [profile for profile in profiles if profile[0] not in affected]
    release_cases = calculate(remaining)
    release_output = ROOT / "experiments" / "terminal-censoring" / "release-excluded.tsv"
    write_results(release_cases, release_output)
    print(f"S06 v2: {pinned} pinned files hash-verified; 21 10-Hz files; 134a/prh13 excluded by plan")
    print(f"Eligible full-profile references: {len(profiles)}; excluded profiles: {len(exclusions)}")
    for tag, date, reason in exclusions:
        print(f"EXCLUDE {date} {tag}: {reason}")
    print("cut_s eligible unresolved exact_end median_bias_s q1_bias_s q3_bias_s min_bias_s max_bias_s")
    for k in CUTS:
        group = [r for r in cases if r["k"] == k]
        biases = np.asarray([r["bias"] for r in group if np.isfinite(r["bias"])], dtype=float)
        vals = (np.median(biases), np.quantile(biases, .25), np.quantile(biases, .75),
                np.min(biases), np.max(biases)) if biases.size else [float("nan")] * 5
        fmt = " ".join(f"{v:.3f}" for v in vals)
        print(f"{k:>5} {len(group):>8} {sum(1-r['confirmed'] for r in group):>10} {sum(r['exact'] for r in group):>9} {fmt}")
    print(f"Aggregate date-by-cut table: {output.relative_to(ROOT).as_posix()}")
    print(f"Release flags strictly inside last reference dive: {len(overlaps)}")
    for r in overlaps:
        print(f"RELEASE {r['date']} {r['tag']} flag={r['flag']}s guard={r['guard']}s "
              f"dive={r['start']:.1f}..{r['end']:.1f}s end_after_guard={r['end_after_guard']:.1f}s "
              f"peak={r['peak']:.1f}m")
    print(f"Release-excluded profiles: {len(remaining)}; cut conditions: {len(release_cases)}")
    for k in CUTS:
        group = [r for r in release_cases if r["k"] == k]
        biases = np.asarray([r["bias"] for r in group if np.isfinite(r["bias"])], dtype=float)
        med = f"{np.median(biases):.3f}" if biases.size else "NA"
        print(f"RELEASE-EXCLUDED cut={k:>3}s profiles={len(group)} unresolved={sum(1-r['confirmed'] for r in group)} "
              f"exact={sum(r['exact'] for r in group)} median_bias_s={med}")
    print(f"Release overlap table: {overlap_path.relative_to(ROOT).as_posix()}")
    print(f"Release-excluded aggregates: {release_output.relative_to(ROOT).as_posix()}")
    for tag in ("sw15_078c", "sw15_100a"):
        profile = next(r for r in profiles if r[0] == tag)
        peak = float(np.max(profile[2][profile[3]:profile[4] + 1]))
        print(f"SHALLOW pressure-defined excursion {tag}: peak={peak:.1f}m; no minimum depth")


if __name__ == "__main__":
    main()
