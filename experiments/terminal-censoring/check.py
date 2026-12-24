#!/usr/bin/env python3
"""Independent pure-Python check of terminal-censoring aggregates."""
import csv
import hashlib
import math
import statistics
import sys
from pathlib import Path

from scipy.io import loadmat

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


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as src:
        while True:
            data = src.read(1 << 20)
            if not data:
                return value.hexdigest()
            value.update(data)


def manifest_rows():
    out = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            out[Path(name).name] = h.lower()
    return out


def get_depth(p):
    x = [float(v) for v in p]
    if len(x) < 2 or any(not math.isfinite(v) for v in x):
        raise ValueError("invalid pressure vector")
    x[0] = x[1]
    y = [float("nan")] * len(x)
    for i in range(4, len(x)):
        window = sorted(x[i - 4:i + 1])
        y[i] = window[2]
    return y


def bouts(z):
    # No minimum dive depth: any >10 m excursion between confirmed shallow runs qualifies.
    shallow_segments = []
    i = 0
    while i < len(z):
        if math.isfinite(z[i]) and z[i] <= 10.0:
            j = i + 1
            while j < len(z) and math.isfinite(z[j]) and z[j] <= 10.0:
                j += 1
            if j - i >= 50:
                shallow_segments.append((i, j - 1))
            i = j
        else:
            i += 1
    found = []
    for left, right in zip(shallow_segments, shallow_segments[1:]):
        a, b = left[1] + 1, right[0]
        if a < b:
            found.append((a, b))
    return found


def quantile(values, prob):
    q = sorted(values)
    if not q:
        return float("nan")
    at = (len(q) - 1) * prob
    lo = int(math.floor(at))
    hi = int(math.ceil(at))
    return q[lo] + (q[hi] - q[lo]) * (at - lo)


def summary_rows(cases):
    grouped = {}
    for date, k in sorted({(r[1], r[2]) for r in cases}):
        group = [r for r in cases if r[1] == date and r[2] == k]
        errors = [r[5] for r in group if math.isfinite(r[5])]
        stats = [statistics.median(errors), quantile(errors, .25), quantile(errors, .75),
                 min(errors), max(errors)] if errors else [float("nan")] * 5
        grouped[(date, k)] = (len(group), sum(not r[3] for r in group),
                              sum(r[4] for r in group), stats)
    lines = ["date\tcut_s\tprofiles\tunresolved\texact_end\tmedian_bias_s\tq1_bias_s\tq3_bias_s\tmin_bias_s\tmax_bias_s"]
    for (date, k), (n, unknown, exact, stats) in grouped.items():
        cells = [f"{v:.3f}" for v in stats] if math.isfinite(stats[0]) else ["NA"] * 5
        lines.append("\t".join(map(str, (date, k, n, unknown, exact, *cells))))
    return lines


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I experiments/terminal-censoring/check.py DATA/S06")
    data = Path(sys.argv[1])
    pins = manifest_rows()
    names = sorted(pins)
    if len(names) != 22:
        raise SystemExit(f"manifest has {len(names)} files, expected 22")
    for name in names:
        f = data / name
        if not f.is_file() or digest(f) != pins[name]:
            raise SystemExit(f"missing or mismatched pinned file: {name}")
    active = [name for name in names if name.endswith("prh10.mat")]
    if len(active) != 21:
        raise SystemExit(f"manifest has {len(active)} prh10 files, expected 21")
    refs = []
    exclusions = []
    for name in active:
        tag = name.removesuffix("prh10.mat")
        date = DATES[tag]
        obj = loadmat(data / name, squeeze_me=True, variable_names=["p", "fs"])
        if float(obj["fs"]) != 10.0:
            exclusions.append((tag, date, "unexpected fs"))
            continue
        try:
            z = get_depth(obj["p"])
        except ValueError as err:
            exclusions.append((tag, date, str(err)))
            continue
        ev = bouts(z)
        if not ev:
            exclusions.append((tag, date, "no paired 5-second shallow boundaries"))
            continue
        a, b = ev[-1]
        refs.append((tag, date, z, a, b))
    cases = []
    for tag, date, z, a, b in refs:
        for k in CUTS:
            n = len(z) - 10 * k
            use = n >= 5
            pre = z[:max(n, 0)]
            current = bouts(pre) if use else []
            confirmed = any(end == b for _, end in current)
            exact = any(start == a and end == b for start, end in current)
            err = (n - 1) / 10 - b / 10 if use else float("nan")
            cases.append((tag, date, k, confirmed, exact, err))
    expected = summary_rows(cases)
    output = ROOT / "experiments" / "terminal-censoring" / "results.tsv"
    actual = output.read_text(encoding="utf-8").replace("\r\n", "\n").strip().splitlines()
    if actual != expected:
        raise SystemExit("independent aggregate mismatch with results.tsv")
    release_rows = []
    for tag, date, z, a, b in refs:
        if tag in RELEASE_FLAGS:
            flag = RELEASE_FLAGS[tag]
            guard = flag - 30
            if a / 10 < guard < b / 10:
                release_rows.append((date, tag, flag, guard, a / 10, b / 10,
                                     b / 10 - guard, max(z[a:b + 1])))
    overlap_lines = ["date\ttag\tflag_s\tusable_stop_s\treference_start_s\treference_end_s\tend_after_stop_s\treference_peak_m"]
    for date, tag, flag, guard, start, end, delta, peak in release_rows:
        overlap_lines.append(f"{date}\t{tag}\t{flag}\t{guard}\t{start:.1f}\t{end:.1f}\t{delta:.1f}\t{peak:.1f}")
    overlap_path = ROOT / "experiments" / "terminal-censoring" / "release-overlaps.tsv"
    if overlap_path.read_text(encoding="utf-8").replace("\r\n", "\n").strip().splitlines() != overlap_lines:
        raise SystemExit("independent release-overlap mismatch")
    affected = {r[1] for r in release_rows}
    release_cases = [r for r in cases if r[0] not in affected]
    release_path = ROOT / "experiments" / "terminal-censoring" / "release-excluded.tsv"
    if release_path.read_text(encoding="utf-8").replace("\r\n", "\n").strip().splitlines() != summary_rows(release_cases):
        raise SystemExit("independent release-excluded aggregate mismatch")
    print(f"INDEPENDENT PASS: {len(names)} hashes checked; {len(refs)} eligible profiles; {len(exclusions)} excluded")
    print(f"Release overlap check: {len(release_rows)} guarded ends; {len(refs)-len(affected)} profiles remain")
    for date, tag, flag, guard, start, end, delta, peak in release_rows:
        print(f"RELEASE {date} {tag} flag={flag}s guard={guard}s dive={start:.1f}..{end:.1f}s "
              f"end_after_guard={delta:.1f}s peak={peak:.1f}m")
    for tag in ("sw15_078c", "sw15_100a"):
        row = next(r for r in refs if r[0] == tag)
        peak = max(row[2][row[3]:row[4] + 1])
        print(f"SHALLOW pressure-defined excursion {tag}: peak={peak:.1f}m; no minimum depth")
    for tag, date, reason in exclusions:
        print(f"EXCLUDE {date} {tag}: {reason}")
    print("cut_s eligible unresolved exact_end median_bias_s q1_bias_s q3_bias_s min_bias_s max_bias_s")
    for k in CUTS:
        group = [r for r in cases if r[2] == k]
        errors = [r[5] for r in group if math.isfinite(r[5])]
        stats = [statistics.median(errors), quantile(errors, .25), quantile(errors, .75),
                 min(errors), max(errors)] if errors else [float("nan")] * 5
        print(f"{k:>5} {len(group):>8} {sum(not r[3] for r in group):>10} {sum(r[4] for r in group):>9} "
              + " ".join(f"{v:.3f}" for v in stats))


if __name__ == "__main__":
    main()
