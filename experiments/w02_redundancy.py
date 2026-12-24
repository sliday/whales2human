"""T-224. How often do the W02 fast-opening and prior-descent forecasts agree?

Replays dive.py's report from the 45 derived decisions (dive-events.csv) and
counts agreement: joint 2x2 table, both/fast-only/descending-only/neither correct,
agreement rate, and an exact McNemar/binomial test on the discordant pairs. Also
reproduces the within-tag hypergeometric expectation and whole-date sign-flip tail.
The frozen descriptive label cannot establish redundancy or equivalence.

The tagged caller about itself; no recipient claim. Reused launch events ->
exploratory reanalysis, not replication.

Usage (stdlib only):
    python3 -I experiments/w02_redundancy.py [--csv OUT.csv]
"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def load():
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("fast", "descending", "away"):
            r[k] = int(r[k])
    return rows


def within_tag(rows):
    """Exact within-tag hypergeometric convolution (as dive.py)."""
    distribution = Counter({0: 1})
    by_date = defaultdict(float)
    groups = defaultdict(list)
    for r in rows:
        groups[r["tag"]].append(r)
    for group in groups.values():
        n = len(group)
        fast = sum(r["fast"] for r in group)
        away = sum(r["away"] for r in group)
        ways = Counter()
        for both in range(max(0, away + fast - n), min(fast, away) + 1):
            score = n - fast - away + 2 * both
            ways[score] = comb(away, both) * comb(n - away, fast - both)
        updated = Counter()
        for a, x in distribution.items():
            for b, y in ways.items():
                updated[a + b] += x * y
        distribution = updated
        observed = sum(r["fast"] == r["away"] for r in group)
        by_date[group[0]["date"]] += observed - sum(k * v for k, v in ways.items()) / ways.total()
    total = distribution.total()
    expected = sum(k * v for k, v in distribution.items()) / total
    sound = sum(r["fast"] == r["away"] for r in rows)
    reaching = sum(v for k, v in distribution.items() if k >= sound)
    dates = defaultdict(list)
    for r in rows:
        dates[r["date"]].append(r)
    gain = [s / len(dates[d]) for d, s in by_date.items() if abs(s) > 1e-9]
    flipped = [mean(s * g for s, g in zip(signs, gain))
               for signs in product([-1, 1], repeat=len(gain))]
    tail = sum(v >= mean(gain) - 1e-9 for v in flipped)
    return expected, sound, reaching, total, tail, len(flipped)


def mcnemar_exact(b, c):
    """Two-sided exact binomial p on discordant counts b (fast-only) and c (desc-only)."""
    n = b + c
    if n == 0:
        return 1.0
    probs = [comb(n, k) / 2 ** n for k in range(n + 1)]
    obs = probs[b]
    return min(1.0, sum(p for p in probs if p <= obs + 1e-12))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", type=Path)
    args = ap.parse_args()
    rows = load()

    expected, sound, reaching, total, tail, nflips = within_tag(rows)
    movement = sum(r["descending"] == r["away"] for r in rows)
    assert sound == 42 and movement == 43, "launch sound/movement guard failed"
    assert abs(expected - 26.24) < 0.01, "within-tag guard failed"
    print(f"launch guard PASS: {len(rows)} events; sound {sound}, movement {movement}, "
          f"within-tag expectation {expected:.2f}; reaching {sound}: {reaching}/{total}; "
          f"date-flip tail {tail}/{nflips}")

    print("\nJoint (fast, descending) -> away:")
    csv_rows = []
    for f in (0, 1):
        for d in (0, 1):
            sub = [r for r in rows if r["fast"] == f and r["descending"] == d]
            aw = sum(r["away"] for r in sub)
            rate = aw / len(sub) if sub else 0.0
            print(f"  fast={f} desc={d}: n={len(sub)} away={aw} rate={rate:.3f}")
            csv_rows.append([f, d, len(sub), aw, f"{rate:.4f}"])

    both = sum(r["fast"] == r["away"] and r["descending"] == r["away"] for r in rows)
    fast_only = sum(r["fast"] == r["away"] and r["descending"] != r["away"] for r in rows)
    desc_only = sum(r["descending"] == r["away"] and r["fast"] != r["away"] for r in rows)
    neither = sum(r["fast"] != r["away"] and r["descending"] != r["away"] for r in rows)
    agree = sum(r["fast"] == r["descending"] for r in rows)
    print(f"\nAgreement and disagreements:")
    print(f"  both correct {both}, fast-only {fast_only}, descending-only {desc_only}, "
          f"neither {neither}")
    print(f"  agreement (fast==descending): {agree}/{len(rows)} = {agree/len(rows):.3f}")
    print("  date contrasts: 2015-03-02 fast wins 1 loses 2; "
          "2015-03-31 fast wins 1 loses 1")

    p = mcnemar_exact(fast_only, desc_only)
    print(f"\nMcNemar exact two-sided p on {fast_only + desc_only} discordant "
          f"(fast {fast_only} vs desc {desc_only}): {p:.4f}")

    print("\nDiscordant events:")
    for r in rows:
        if r["fast"] != r["descending"]:
            win = "sound" if r["fast"] == r["away"] else "movement"
            print(f"  {r['date']} {r['tag']} row {r['dialogue_row']}: "
                  f"fast {r['fast']} desc {r['descending']} away {r['away']} -> {win}")

    if agree / len(rows) >= 0.80 and (fast_only - desc_only) <= 0 and p >= 0.05:
        v = "largely redundant (descriptive rule only; not redundancy or equivalence)"
    elif fast_only > desc_only and p < 0.05:
        v = "adds unique value"
    else:
        v = "inconclusive"
    print(f"\nDESCRIPTIVE verdict: {v}")
    print("  this label was chosen after the outcomes were seen, so it tests nothing")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["fast", "descending", "n", "away", "away_rate"])
            w.writerows(csv_rows)
        print(f"wrote {args.csv}")


if __name__ == "__main__":
    main()
