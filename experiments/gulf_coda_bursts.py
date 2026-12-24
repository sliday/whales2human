#!/usr/bin/env python3
"""Conditional within-hour clustering check for the accepted S6 coda table."""
import bisect
import csv
import hashlib
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUTS = {
    "gulf-codas.csv": "de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d",
    "gulf-codas-second.csv": "dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e",
    "gulf-codas-hours.csv": "d29ba21d5b6f6b3b6d1149b8a6410cffc5d43ebfd46f610082bfba98ccf81ceb",
    "gulf-codas-sources.csv": "8927428ede446bd5edaf12bc8334c8515a46188846fb76d8b9a963a80ef2c3e0",
}
SEED = 4901765
DRAWS = 100_000
WINDOW_START = 50.0
WINDOW_END = 3600.0
LAG_MIN = 8.0
LAG_MAX = 60.0
KEY_FIELDS = ("hour", "start", "clicks")


def read_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def inputs():
    for name, expected in INPUTS.items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"input hash mismatch: {name} {actual}")
    hours = {r["hour"]: int(r["encounter"]) for r in read_csv("gulf-codas-hours.csv")}
    votes = set()
    for r in read_csv("gulf-codas-second.csv"):
        if r["what"] in {"loud", "run", "both"} and int(r["yes"]) == 2:
            votes.add((r["hour"], round(float(r["start"]), 3), int(r["clicks"])))
    per_hour = defaultdict(set)
    for r in read_csv("gulf-codas.csv"):
        key = (r["hour"], round(float(r["start"]), 3), int(r["clicks"]))
        if r["kind"] == "coda" and key in votes and r["hour"] in hours:
            t = float(r["start"])
            if not 0 <= t < WINDOW_END:
                raise SystemExit(f"out-of-hour start: {r['hour']}")
            if t >= WINDOW_START:
                per_hour[r["hour"]].add(t)
    if len(hours) != 40 or len(set(hours.values())) != 36:
        raise SystemExit("unexpected hour/encounter manifest size")
    if sum(map(len, per_hour.values())) > 82:
        raise SystemExit("more accepted coda keys than documented")
    # The vote-key/coda join must recover the documented table before the
    # first-50-second screening window is omitted.
    all_keys = set()
    for r in read_csv("gulf-codas.csv"):
        key = (r["hour"], round(float(r["start"]), 3), int(r["clicks"]))
        if r["kind"] == "coda" and key in votes and r["hour"] in hours:
            all_keys.add(key)
    if len(all_keys) != 82:
        raise SystemExit(f"expected 82 accepted coda keys, found {len(all_keys)}")
    groups = {enc: [t for h, ts in per_hour.items() if hours[h] == enc for t in ts]
              for enc in sorted(set(hours.values()))}
    return hours, {h: sorted(ts) for h, ts in per_hour.items()}, groups


def pairs(times):
    times = sorted(times)
    total = 0
    for i, t in enumerate(times):
        lo = bisect.bisect_right(times, t + LAG_MIN, i + 1)
        hi = bisect.bisect_left(times, t + LAG_MAX, lo)
        total += hi - lo
    return total


def expected(n):
    length = WINDOW_END - WINDOW_START
    prob = 2 * (LAG_MAX - LAG_MIN) / length - (LAG_MAX**2 - LAG_MIN**2) / length**2
    return n * (n - 1) / 2 * prob


def main():
    hours, observed, groups = inputs()
    t_obs = sum(pairs(ts) for ts in observed.values())
    total = sum(map(len, observed.values()))
    null = []
    rng = random.Random(SEED)
    for _ in range(DRAWS):
        sim = 0
        for ts in observed.values():
            n = len(ts)
            if n > 1:
                sim += pairs(WINDOW_START + rng.random() * (WINDOW_END - WINDOW_START) for _ in range(n))
        null.append(sim)
    null.sort()
    mean = sum(null) / DRAWS
    p = (1 + sum(x >= t_obs for x in null)) / (DRAWS + 1)
    lo, hi = null[int(.025 * DRAWS)], null[int(.975 * DRAWS)]
    print(f"hours={len(hours)} encounters={len(groups)} accepted_all=82 after_first_50={total}")
    analytic = sum(expected(len(ts)) for ts in observed.values())
    print(f"pairs_8_to_60s={t_obs} analytic_expected={analytic:.6f} null_MC_mean={mean:.6f} null_95=[{lo},{hi}] p_one_sided={p:.6f} ratio_MC={t_obs/mean if mean else float('nan'):.6f}")
    print("draw order: hour first appearance in gulf-codas.csv, then accepted events per hour; pinned CSV hash fixes this order")
    print("leave_one_encounter_out observed/expected ratios:")
    for enc in sorted(groups):
        obs = t_obs - pairs(groups[enc])
        n = total - len(groups[enc])
        # Expected must remain hour-specific when omitting an encounter.
        exp = sum(expected(len(ts)) for h, ts in observed.items() if hours[h] != enc)
        print(f"  {enc}: {obs}/{exp:.6f} = {obs/exp if exp else float('nan'):.6f}")
    print("decision=" + ("candidate excess" if p <= .025 and all(
        (t_obs - pairs(groups[e])) / sum(expected(len(ts)) for h, ts in observed.items() if hours[h] != e) > 1
        for e in groups) else "no supported excess under frozen criterion"))


if __name__ == "__main__":
    main()
