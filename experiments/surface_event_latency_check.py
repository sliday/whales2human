"""Independent profile-level recount for the surface latency coverage audit."""
import argparse
import csv
from collections import Counter
import hashlib
from pathlib import Path
import unicodedata

import numpy as np
from scipy.io import loadmat
from numpy.lib.stride_tricks import sliding_window_view


def canon_date(s):
    s = unicodedata.normalize("NFKC", s).strip().casefold()
    month = {"מרץ": "03", "מאי": "05"}.get(s.split("-")[1], s.split("-")[1])
    day, _, year = s.split("-")
    return f"{year}-{int(month):02d}-{int(day):02d}"


def starts(a, threshold, op):
    b = np.isfinite(a) & (a <= threshold if op == "le" else a > threshold)
    padded = np.concatenate(([False], b, [False]))
    edges = np.diff(padded.astype(np.int8))
    begin = np.flatnonzero(edges == 1)
    end = np.flatnonzero(edges == -1)
    return begin[end - begin >= 50]


# W02's nine retained lengths in 10 Hz samples, already including the 30 s buffer.
RETAINED_SAMPLES = {"sw061b": 268000, "sw078a": 355700, "sw085a": 342300, "sw090b": 324550,
                    "sw106a": 306250, "sw106b": 321450, "sw114b": 233600,
                    "sw119a": 334400, "sw119b": 315900}


def classify(p):
    fixed = p.copy()
    fixed[0] = fixed[1]
    depth = np.concatenate((np.full(4, np.nan), np.median(sliding_window_view(fixed, 5), axis=-1)))
    deep = starts(depth, 100, "gt")
    shallow = starts(depth, 10, "le")
    labels = {}
    repeats = 0
    previous = None
    for sample in shallow:
        prior_deep = deep[deep + 49 < sample]
        if not len(prior_deep):
            continue
        if previous is not None and not np.any(prior_deep >= previous + 50):
            repeats += 1
        previous = sample
        later = deep[deep >= sample + 50]
        if len(later) and np.any(shallow >= later[0] + 50):
            kind = "full"
        else:
            remaining = len(depth) - sample
            kind = "short" if remaining < 1200 else "edge" if remaining <= 9000 else "long_tail"
        labels[int(sample)] = kind
    last_margin = (len(depth) - 1 - int(shallow[-1])) / 10
    return labels, repeats, last_margin


def counts_text(counts):
    return ", ".join(f"{k}={counts[k]}" for k in ("full", "edge", "short", "long_tail"))


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True, type=Path)
    ap.add_argument("--tags", required=True, type=Path)
    ap.add_argument("--release-cutoffs", action="store_true", help="also recount with the nine post hoc W02 cutoffs")
    args = ap.parse_args()
    if hashlib.sha256(args.retag.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("S19A retag CSV checksum mismatch")
    with args.retag.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    manifest = {}
    for line in Path("experiments/surface-event-latency-inputs.sha256").read_text().splitlines():
        sha, rel = line.split()
        manifest[Path(rel).name] = sha
    full_file, capped_file, changes = Counter(), Counter(), Counter()
    repeat_count = 0
    edge_distances = []
    for name, sha in manifest.items():
        tag = "sw" + name[5:9]
        year = "20" + name[2:4]
        if not any(r["Tag"].strip() == tag and canon_date(r["Date"]).startswith(year) for r in rows):
            continue
        path = args.tags / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"hash mismatch {name}")
        data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        if float(data["fs"]) != 10:
            raise ValueError(f"wrong fs {name}")
        p = np.asarray(data["p"], dtype=float)
        raw, repeats, last_margin = classify(p)
        full_file.update(raw.values())
        repeat_count += repeats
        edge_distances.append(last_margin)
        if args.release_cutoffs:
            if tag in RETAINED_SAMPLES:
                end = RETAINED_SAMPLES[tag]
                capped, _, _ = classify(p[:end])
                for t, original in raw.items():
                    if capped.get(t) != original:
                        changes[(original, capped.get(t, "removed"))] += 1
                for t, kind in capped.items():
                    if kind == "edge":
                        print(f"Independent post hoc edge {name}: {(end - t) / 10:.1f} s, raw class {raw[t]}")
            else:
                capped = raw
            capped_file.update(capped.values())
    print("Independent counts: " + counts_text(full_file))
    print(f"Shallow runs {sum(full_file.values())}, repeated without new deep run {repeat_count}")
    print(f"Minimum last-shallow-run distance to final sample: {min(edge_distances):.1f} s")
    if args.release_cutoffs:
        print("Independent post hoc counts: " + counts_text(capped_file))
        for (before, after), n in sorted(changes.items()):
            print(f"Independent post hoc change {before} -> {after}: {n}")


if __name__ == "__main__":
    run()
