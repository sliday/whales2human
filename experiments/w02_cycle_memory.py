"""W02 previous excursion below 10 m on the fixed 45-row manifest."""
import argparse
import csv
import hashlib
import itertools
from collections import defaultdict
from math import floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
MANIFEST_SHA = "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"
RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
    "sw119a": 33470, "sw119b": 31620,
}


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def digest_map():
    out = {}
    for line in (HERE / "inputs.sha256").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2:
            out[parts[1]] = parts[0]
    return out


def exact_file(path, relative, pins):
    expected = pins.get(relative)
    if expected is None or sha(path) != expected:
        raise ValueError(f"digest mismatch or missing pin: {relative}")


def visits_for_depth(depth):
    shallow = np.asarray(depth <= 10, dtype=np.int8)
    run = np.convolve(shallow, np.ones(50, dtype=np.int64), mode="valid") == 50
    return np.flatnonzero(run & ~np.r_[False, run[:-1]])


def load_tag(path, tag, pins):
    relative = f"S06/{path.name}"
    exact_file(path, relative, pins)
    data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    if float(data["fs"]) != 10:
        raise ValueError(f"{tag}: expected 10 Hz")
    raw = np.asarray(data["p"], dtype=float)
    if raw.ndim != 1 or not np.isfinite(raw).all():
        raise ValueError(f"{tag}: pressure is not a finite vector")
    if tag in RELEASE:
        raw = raw[:10 * (RELEASE[tag] - 30)]
    raw = raw.copy()
    raw[0] = raw[1]
    depth = np.roll(median_filter(raw, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    return depth, visits_for_depth(depth)


def summarize(cases, predictor="sound"):
    by_date = defaultdict(list)
    for c in cases:
        by_date[c["date"]].append(c)
    dates = sorted(by_date)
    date_diff = {}
    for date in dates:
        rows = by_date[date]
        date_diff[date] = sum(c[predictor] == c["away"] for c in rows) / len(rows) - sum(c["memory"] == c["away"] for c in rows) / len(rows)
    observed = sum(date_diff.values()) / len(dates)
    permuted = []
    for signs in itertools.product((-1, 1), repeat=len(dates)):
        permuted.append(sum(s * date_diff[d] for s, d in zip(signs, dates)) / len(dates))
    p = sum(abs(x) >= abs(observed) - 1e-12 for x in permuted) / len(permuted)
    sound_stable = all(sum(date_diff[d] for d in dates if d != leave) / (len(dates) - 1) > 0 for leave in dates)
    memory_stable = all(sum(date_diff[d] for d in dates if d != leave) / (len(dates) - 1) < 0 for leave in dates)
    if observed > 0 and p <= .05 and sound_stable:
        verdict = "sound-favoring"
    elif observed < 0 and p <= .05 and memory_stable:
        verdict = "memory-favoring"
    else:
        verdict = "inconclusive"
    return by_date, date_diff, observed, p, verdict


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dialogues", type=Path)
    ap.add_argument("tags", type=Path)
    args = ap.parse_args()
    pins = digest_map()
    exact_file(args.dialogues, "S01/sperm-whale-dialogues.csv", pins)
    manifest_path = HERE / "dive-events.csv"
    if sha(manifest_path) != MANIFEST_SHA:
        raise ValueError("W02 manifest digest mismatch")
    with manifest_path.open(encoding="utf-8", newline="") as f:
        events = list(csv.DictReader(f))
    with args.dialogues.open(encoding="utf-8-sig", newline="") as f:
        source = {i: r for i, r in enumerate(csv.DictReader(f), start=2)}

    by_tag = defaultdict(list)
    for event in events:
        by_tag[event["tag"]].append(event)
    cases, excluded = [], []
    for tag, rows in by_tag.items():
        date = rows[0]["date"]
        if any(r["date"] != date for r in rows):
            raise ValueError(f"{tag}: manifest spans dates")
        name = f"sw{date[2:4]}_{tag[2:]}prh10.mat"
        depth, visits = load_tag(args.tags / name, tag, pins)
        for event in rows:
            row = int(event["dialogue_row"])
            call = source[row]
            if call["Whale"].strip() != "1" or call["REC"].strip()[:6] != tag or int(call["nClicks"]) < 5:
                raise ValueError(f"source assignment mismatch at S01 row {row}")
            span = sum(float(call[f"ICI{k}"]) for k in range(1, 5))
            t = float(call["TsTo"])
            fifth = floor(10 * (t + span))
            if fifth < 0 or fifth >= len(depth) or not depth[fifth] > 10:
                raise ValueError(f"W02 fifth-click gate mismatch at row {row}")
            if fifth + 12050 > len(depth):
                raise ValueError(f"W02 follow-up coverage mismatch at row {row}")
            measured_fast = int(span < .5)
            speed = (depth[round((t - 1) * 10)] - depth[round((t - 6) * 10)]) / 5
            measured_down = int(speed >= .9)
            if measured_fast != int(event["fast"]) or measured_down != int(event["descending"]):
                raise ValueError(f"W02 predictor mismatch at row {row}")
            prior = visits[visits < fifth]
            if len(prior) < 2:
                excluded.append((row, tag, "no two prior visit starts"))
                continue
            v0, v1 = map(int, prior[-2:])
            depart = next((i for i in range(v0 + 50, v1) if depth[i] > 10), None)
            if depart is None:
                excluded.append((row, tag, "no prior >10m departure"))
                continue
            duration = (v1 - depart) / 10
            cases.append({
                "date": event["date"], "tag": tag, "row": row,
                "memory": int(duration >= 1200), "sound": int(event["fast"]),
                "maximum_depth": float(depth[depart:v1+1].max()),
                "movement": int(event["descending"]), "away": int(event["away"]),
            })
    if len(cases) != 41 or len(excluded) != 4:
        raise ValueError(f"frozen cohort mismatch: {len(cases)} kept, {len(excluded)} excluded")
    print(f"eligible {len(cases)}/45; excluded: " + ", ".join(f"{r}:{tag}:{reason}" for r, tag, reason in excluded))
    by_date, date_diff, observed, p, verdict = summarize(cases)
    print("date,n,memory_hits,sound_hits,movement_hits,sound_minus_memory")
    for d in sorted(by_date):
        rs = by_date[d]
        mh = sum(c["memory"] == c["away"] for c in rs)
        sh = sum(c["sound"] == c["away"] for c in rs)
        vh = sum(c["movement"] == c["away"] for c in rs)
        print(f"{d},{len(rs)},{mh},{sh},{vh},{date_diff[d]:+.6f}")
    for model in ("memory", "sound", "movement"):
        print(f"overall {model}: {sum(c[model] == c['away'] for c in cases)}/{len(cases)}")
        print(f"misses {model}: " + ", ".join(f"{c['date']}:{c['tag']}:{c['row']}" for c in cases if c[model] != c["away"]))
    print(f"equal-date sound-minus-memory={observed:+.6f}; exact sign-flip p={p:.6f}; verdict={verdict}")
    print("leave-one-date-out sound-minus-memory: " + ", ".join(f"{d}={sum(date_diff[x] for x in date_diff if x != d)/(len(date_diff)-1):+.6f}" for d in sorted(date_diff)))
    no_march = [c for c in cases if c["date"] != "2015-03-31"]
    bm, _, bmean, bp, bverdict = summarize(no_march)
    print("without 2015-03-31: " + "; ".join(f"{m}={sum(c[m] == c['away'] for c in no_march)}/{len(no_march)}" for m in ("memory", "sound", "movement")))
    print(f"  equal-date sound-minus-memory={bmean:+.6f}; exact date sign-flip p={bp:.6f}; verdict={bverdict}")
    for d in sorted(bm):
        print(f"  {d}: n={len(bm[d])}")
    # Post-score description only. Depth never enters the forecast.
    for limit in (50, 300):
        print("excursions not deeper than", limit, sum(c["maximum_depth"] <= limit for c in cases))
    print("deeper than 300 m and at least 20 minutes",
          sum(c["maximum_depth"] > 300 and c["memory"] for c in cases))
    print("misses following excursions no deeper than 300 m",
          sum(c["maximum_depth"] <= 300 and c["memory"] != c["away"] for c in cases))
    for panel, subset in (("all", cases), ("without March 31", no_march)):
        for model in ("sound", "movement"):
            _, diffs, gain, tail, _ = summarize(subset, model)
            k = sum(abs(x) > 1e-12 for x in diffs.values())
            print(panel, model, "minus excursion", f"{gain:+.6f}", "p", f"{tail:.6f}",
                  "tied dates", len(diffs) - k, "minimum two-sided p", min(1, 2 ** (1-k)))


if __name__ == "__main__":
    main()
