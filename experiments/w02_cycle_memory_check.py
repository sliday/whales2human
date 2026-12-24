"""Independent standard-library reconstruction of the W02 memory comparison."""
import argparse
import bisect
import csv
import hashlib
import itertools
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

PINS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S06/sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "S06/sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "S06/sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "S06/sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "S06/sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "S06/sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "S06/sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "S06/sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "S06/sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "S06/sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "S06/sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "S06/sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
}
MANIFEST_SHA = "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"
RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
    "sw119a": 33470, "sw119b": 31620,
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def make_depth_and_visits(path, tag):
    if digest(path) != PINS[f"S06/{path.name}"]:
        raise ValueError(f"digest mismatch: {path.name}")
    m = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    if float(m["fs"]) != 10:
        raise ValueError(f"fs mismatch: {path.name}")
    raw = np.asarray(m["p"], dtype=float).reshape(-1).tolist()
    if len(raw) < 2 or any(not math.isfinite(x) for x in raw):
        raise ValueError(f"bad pressure: {path.name}")
    if tag in RELEASE:
        del raw[10 * (RELEASE[tag] - 30):]
    raw[0] = raw[1]
    depth = [math.nan] * len(raw)
    visits = []
    run = 0
    for i in range(4, len(raw)):
        depth[i] = sorted(raw[i - 4:i + 1])[2]
        if depth[i] <= 10:
            run += 1
            if run == 50:
                visits.append(i - 49)
        else:
            run = 0
    return depth, visits


def signflip(cases):
    grouped = defaultdict(list)
    for c in cases:
        grouped[c["date"]].append(c)
    dates = sorted(grouped)
    differences = {}
    for d, rows in grouped.items():
        n = len(rows)
        differences[d] = sum(r["sound"] == r["away"] for r in rows) / n - sum(r["memory"] == r["away"] for r in rows) / n
    observed = sum(differences.values()) / len(dates)
    count = 0
    for mask in range(1 << len(dates)):
        value = 0.0
        for bit, d in enumerate(dates):
            value += (1 if mask & (1 << bit) else -1) * differences[d]
        value /= len(dates)
        count += abs(value) >= abs(observed) - 1e-12
    return grouped, differences, observed, count / (1 << len(dates))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dialogues", type=Path)
    ap.add_argument("tags", type=Path)
    args = ap.parse_args()
    if digest(args.dialogues) != PINS["S01/sperm-whale-dialogues.csv"]:
        raise ValueError("S01 digest mismatch")
    manifest_path = Path(__file__).resolve().parent / "dive-events.csv"
    if digest(manifest_path) != MANIFEST_SHA:
        raise ValueError("W02 manifest digest mismatch")
    with manifest_path.open(encoding="utf-8", newline="") as f:
        manifest = list(csv.DictReader(f))
    with args.dialogues.open(encoding="utf-8-sig", newline="") as f:
        calls = {i: r for i, r in enumerate(csv.DictReader(f), start=2)}
    grouped_events = defaultdict(list)
    for e in manifest:
        grouped_events[e["tag"]].append(e)
    cases, excluded = [], []
    for tag, events in grouped_events.items():
        date = events[0]["date"]
        path = args.tags / f"sw{date[2:4]}_{tag[2:]}prh10.mat"
        depth, visits = make_depth_and_visits(path, tag)
        for e in events:
            row = int(e["dialogue_row"])
            call = calls[row]
            span = sum(float(call[f"ICI{k}"]) for k in range(1, 5))
            t0 = float(call["TsTo"])
            fifth = math.floor(10 * (t0 + span))
            if call["Whale"].strip() != "1" or call["REC"].strip()[:6] != tag or int(call["nClicks"]) < 5:
                raise ValueError(f"source attribution mismatch at {row}")
            if fifth >= len(depth) or not depth[fifth] > 10 or fifth + 12050 > len(depth):
                raise ValueError(f"W02 depth/coverage gate mismatch at {row}")
            fast = int(span < .5)
            down = int((depth[round((t0 - 1) * 10)] - depth[round((t0 - 6) * 10)]) / 5 >= .9)
            stop = bisect.bisect_left(visits, fifth + 12000)
            start = bisect.bisect_left(visits, fifth)
            away = int(stop == start)
            if (fast, down, away) != tuple(int(e[k]) for k in ("fast", "descending", "away")):
                raise ValueError(f"W02 source-label mismatch at {row}")
            before = bisect.bisect_left(visits, fifth)
            if before < 2:
                excluded.append((row, tag))
                continue
            v0, v1 = visits[before - 2], visits[before - 1]
            departure = next((i for i in range(v0 + 50, v1) if depth[i] > 10), None)
            if departure is None:
                excluded.append((row, tag))
                continue
            cases.append({"date": e["date"], "tag": tag, "row": row,
                          "memory": int((v1 - departure) / 10 >= 1200),
                          "sound": fast, "movement": down, "away": away})
    if len(cases) != 41 or len(excluded) != 4:
        raise ValueError(f"cohort mismatch: {len(cases)} kept, {len(excluded)} excluded")
    by_date, differences, observed, p = signflip(cases)
    print(f"INDEPENDENT CHECK: {len(cases)}/45 eligible; excluded {sorted(r for r, _ in excluded)}")
    print("date,n,memory_hits,sound_hits,movement_hits,sound_minus_memory")
    for d in sorted(by_date):
        rows = by_date[d]
        vals = [sum(r[m] == r["away"] for r in rows) for m in ("memory", "sound", "movement")]
        print(f"{d},{len(rows)},{vals[0]},{vals[1]},{vals[2]},{differences[d]:+.6f}")
    for model in ("memory", "sound", "movement"):
        misses = [f"{r['date']}:{r['tag']}:{r['row']}" for r in cases if r[model] != r["away"]]
        print(f"{model}={sum(r[model] == r['away'] for r in cases)}/{len(cases)}; misses=" + ",".join(misses))
    print(f"equal-date sound-minus-memory={observed:+.6f}; exact date sign-flip p={p:.6f}")
    no_march = [r for r in cases if r["date"] != "2015-03-31"]
    _, _, no_march_mean, no_march_p = signflip(no_march)
    print("without 2015-03-31: " + "; ".join(f"{m}={sum(r[m] == r['away'] for r in no_march)}/{len(no_march)}" for m in ("memory", "sound", "movement")))
    print(f"  equal-date sound-minus-memory={no_march_mean:+.6f}; exact date sign-flip p={no_march_p:.6f}")


if __name__ == "__main__":
    main()
