"""Check sensor coverage for a first-listed-coda latency comparison."""
import argparse
import csv
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import unicodedata

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter


def read_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def date_key(value):
    s = unicodedata.normalize("NFKC", value).strip().casefold()
    months = {"מרץ": "03", "מאי": "05"}
    parts = s.split("-")
    if len(parts) == 3:
        month = months.get(parts[1], parts[1])
        if len(month) == 1:
            month = "0" + month
        return f"{parts[2]}-{month}-{int(parts[0]):02d}"
    return s


# Suspected release times from dive.py. The post hoc cutoff is 30 s earlier.
RELEASE_FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
                 "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
                 "sw119a": 33470, "sw119b": 31620}
CLASSES = ("full", "edge", "short", "long_tail")


def read_pressure(path):
    data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    if float(data["fs"]) != 10:
        raise ValueError(f"{path.name}: fs is not 10 Hz")
    p = np.asarray(data["p"], dtype=float)
    if p.ndim != 1 or len(p) < 4 or not np.isfinite(p).all():
        raise ValueError(f"{path.name}: invalid pressure vector")
    return p


def depth_series(p):
    p = p.copy()
    p[0] = p[1]
    z = np.roll(median_filter(p, 5, mode="nearest"), 2)
    z[:4] = np.nan
    return z


def runs(x, pred, width=50):
    out = []
    streak = 0
    for i, value in enumerate(x):
        streak = streak + 1 if np.isfinite(value) and pred(value) else 0
        if streak == width:
            out.append(i - width + 1)
    return out


def shallow_runs(z):
    shallow = runs(z, lambda x: x <= 10)
    deep = runs(z, lambda x: x > 100)
    result = {}
    previous = None
    repeated = 0
    for t in shallow:
        earlier_deep = [d for d in deep if d + 49 < t]
        if not earlier_deep:
            continue
        if previous is not None and earlier_deep[-1] < previous + 50:
            repeated += 1
        previous = t
        next_deep = next((d for d in deep if d >= t + 50), None)
        complete = next_deep is not None and any(s >= next_deep + 50 for s in shallow)
        tail = (len(z) - t) / 10
        result[t] = "full" if complete else ("short" if tail < 120 else "edge" if tail <= 900 else "long_tail")
    return result, repeated


def display(counts):
    return " ".join(f"{k}={counts[k]}" for k in CLASSES)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True, type=Path)
    ap.add_argument("--tags", required=True, type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--release-cutoffs", action="store_true", help="also recount with the nine post hoc W02 cutoffs")
    args = ap.parse_args()
    retag_sha = hashlib.sha256(args.retag.read_bytes()).hexdigest()
    if retag_sha != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("S19A retag CSV checksum mismatch")
    expected = {line.split()[1].split("/")[-1]: line.split()[0] for line in Path("experiments/surface-event-latency-inputs.sha256").read_text().splitlines()}
    by_tag = {name[5:9]: name for name in expected}
    rows = read_rows(args.retag)
    grouped = {}
    for suffix, filename in by_tag.items():
        tag = "sw" + suffix
        year = "20" + filename[2:4]
        eligible = [r for r in rows if r["Tag"].strip() == tag and date_key(r["Date"]).startswith(year)]
        if eligible:
            grouped[(tag, filename)] = eligible
    print(f"MATCHED_TAG_YEAR_PROFILES {len(grouped)}")
    print(f"S06_SUFFIXES {sorted(by_tag)}")
    totals, trimmed, transitions = Counter(), Counter(), Counter()
    per_date = defaultdict(Counter)
    repeated = 0
    cut_profiles = 0
    for (tag, filename), tagrows in grouped.items():
        path = args.tags / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected[filename]:
            raise ValueError(f"checksum mismatch: {path.name}")
        pressure = read_pressure(path)
        raw, repeats = shallow_runs(depth_series(pressure))
        totals.update(raw.values())
        repeated += repeats
        if args.details:
            date_times = [(float(r["TsTo"]), date_key(r["Date"])) for r in tagrows if r.get("TsTo", "").strip()]
            for start, kind in raw.items():
                day = min(date_times, key=lambda x: abs(x[0] - start / 10))[1] if date_times else "undated"
                per_date[day][kind] += 1
        if args.release_cutoffs:
            if tag in RELEASE_FLAGS:
                cut_profiles += 1
                end = 10 * (RELEASE_FLAGS[tag] - 30)
                cut, _ = shallow_runs(depth_series(pressure[:end]))
                for start, kind in raw.items():
                    other = cut.get(start, "removed")
                    if other != kind:
                        transitions[kind, other] += 1
                if not cut.keys() <= raw.keys():
                    raise AssertionError("Trimming introduced a new shallow run")
                for start, kind in cut.items():
                    if kind == "edge":
                        print(f"POST_HOC_EDGE {filename} follow_up_s={(end - start) / 10:.1f} raw_class={raw[start]}")
            else:
                cut = raw
            trimmed.update(cut.values())
    for day, counts in sorted(per_date.items()):
        print(f"DATE_COUNTS {day.encode('unicode_escape').decode()} {display(counts)}")
    print(f"TOTAL {display(totals)} SHALLOW_RUNS {sum(totals.values())} REPEATED_WITHOUT_NEW_DEEP_RUN {repeated}")
    if args.release_cutoffs:
        print(f"POST_HOC_RELEASE_CUTOFFS {cut_profiles} PROFILES {display(trimmed)}")
        for (before, after), count in sorted(transitions.items()):
            print(f"POST_HOC_CHANGE {before} -> {after}: {count}")
    if not totals["edge"]:
        print("The frozen coverage gate leaves no edge group for a first-listed-coda latency score.")


if __name__ == "__main__":
    main()
