"""W01 against a missed click: checks added after the second independent review.

Post hoc. None of this is in the plan (w01-missed-click-plan.md); it was added
after the frozen verdict and after two reviews. The frozen scorer
(w01_missed_click.py) is loaded unchanged for the flag, the matched summary and
the date bootstrap; closing.py supplies eligibility and the source rows.

1. Snap back and the sum of neighbours, counted separately, on real forecasts
   and on single omissions planted in four populations of S02 calls.
2. Recall of the frozen flag, the looser flag and the T/B >= 1.6 cut on those
   planted omissions, and the Poisson bound each recall gives.
3. Where the matched excess sits (clan, place, year) and what the flag removes.
4. Leave one date out, like for like.

Saved output: w01-missed-click-review-output.txt.
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import median

S = run_path(str(Path(__file__).resolve().with_name("w01_missed_click.py")))
W01, consistent, trigger = S["W01"], S["consistent"], S["trigger"]
summary, boot = S["summary"], S["boot"]


def looser(tb, nb):
    if nb is None:
        return 0.7 <= tb / 2 <= 1.3
    return 0.7 <= tb / (1 + nb) <= 1.3 and nb <= 1.5


def poisson_upper(x, level=.95):
    """One-sided upper limit for a Poisson mean after x events."""
    lo, hi = 0.0, 50.0
    for _ in range(100):
        mu = (lo + hi) / 2
        cdf = sum(math.exp(-mu) * mu ** j / math.factorial(j) for j in range(x + 1))
        lo, hi = (mu, hi) if cdf > 1 - level else (lo, mu)
    return (lo + hi) / 2


def load(path):
    """Forecast rows as in the scorer, plus clan, place and year of the call."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        meta = list(csv.DictReader(stream))
    calls = [(day, g, pace, meta[row - 2])
             for row, (day, g, pace) in W01["numbered_calls"]("pacific", path)]
    by_day = defaultdict(list)
    for day, g, pace, m in calls:
        by_day[day].append((g, pace, m))
    rows = []  # day, hit, left, flag, tb, nb, ref, T, B, N, group
    for day, group in sorted(by_day.items()):
        for g, pace, m in group:
            k = trigger(g)
            if k is None:
                continue
            elapsed = sum(g[:k])
            peers = sorted((abs(sum(h[:k]) - elapsed) + 4 * abs(other - pace), len(h) - k)
                           for h, other, _ in group
                           if len(h) >= k and max(h[7:k]) < .100
                           and abs(sum(h[:k]) - elapsed) <= .100 and abs(other - pace) <= .010)
            ref = sum(left <= 2 for _, left in peers[:3]) / len(peers[:3]) if peers else None
            flag, tb, nb = consistent(g, k)
            n = g[k] if len(g) > k else None
            rows.append((day, len(g) - k <= 2, len(g) - k, flag, tb, nb, ref,
                         g[k - 1], g[k - 2], n, (m["clan_name"], m["loc"], m["year"])))
    return calls, rows


def oe(rows):
    return sum(r[1] - r[6] for r in rows if r[6] is not None)


def planted(calls):
    """Single omissions that create the first trigger at the fused gap.

    untriggered: calls that never trigger, fuse gaps i and i+1 (i >= 8, as in
    the scorer's --posthoc control). before trigger: triggered calls, fuse two
    gaps ahead of the real trigger, which stays intact after them. last gap:
    calls ending on their trigger, fuse the trigger with the gap before it.
    """
    out = defaultdict(list)  # population -> [(T, B, N or None)]
    for _, g, _, _ in calls:
        k = trigger(g)
        if k is None:
            spots = [("untriggered", i) for i in range(8, len(g) - 1)]
        else:
            spots = [("before trigger", i) for i in range(8, k - 2)]
            if len(g) == k and k - 2 >= 8:
                spots.append(("last gap", k - 2))
        for name, i in spots:
            h = g[:i] + [g[i] + g[i + 1]] + g[i + 2:]
            if trigger(h) != i + 1:
                continue
            after = len(h) > i + 1
            label = f"{name}, {'click follows' if after else 'fused gap last'}"
            out[label].append((h[i], h[i - 1], h[i + 1] if after else None))
    return out


def describe(label, xs, flag_rule=True):
    tb = [t / b for t, b, _ in xs]
    nb = [n / b for _, b, n in xs if n is not None]
    ts = [t / (b + n) for t, b, n in xs if n is not None]
    line = f"  {label}: n {len(xs)}, median T/B {median(tb):.2f}"
    if nb:
        line += (f", median N/B {median(nb):.2f}, N <= 1.25 B {sum(x <= 1.25 for x in nb)}/{len(nb)}"
                 f", median T/(B+N) {median(ts):.2f}, T/(B+N) in [0.8, 1.2] "
                 f"{sum(.8 <= x <= 1.2 for x in ts)}/{len(ts)}")
    print(line)
    if flag_rule:
        flags = [consistent([b, t] + ([n] if n is not None else []), 2)[0] for t, b, n in xs]
        loose = [looser(t / b, n / b if n is not None else None) for t, b, n in xs]
        print(f"    caught by frozen flag {sum(flags)}/{len(xs)}, looser {sum(loose)}/{len(xs)}, "
              f"T/B >= 1.6 {sum(t / b >= 1.6 for t, b, _ in xs)}/{len(xs)}")
        return sum(flags) / len(xs)
    return None


def main(path):
    calls, rows = load(path)
    assert [r[:7] for r in rows] == S["forecasts"]("pacific", path), "differs from the scorer"
    print(f"S02: {len(rows)} forecasts (identical to the scorer), "
          f"{sum(r[3] for r in rows)} flagged by the frozen rule")

    print("\n1. Snap back and the sum of neighbours, real forecasts")
    s12 = [r for r in rows if r[2] in (1, 2)]
    snap = [r for r in s12 if r[9] <= 1.25 * r[8]]
    both = [r for r in snap if .8 <= r[7] / (r[8] + r[9]) <= 1.2]
    print(f"  one or two clicks left: {len(s12)}; snap back N <= 1.25 B {len(snap)}; "
          f"snap back and T within 20% of B + N {len(both)}")
    for r in snap:
        print(f"    {r[0]} left {r[2]} B {r[8] * 1e3:.0f} T {r[7] * 1e3:.0f} N {r[9] * 1e3:.0f} ms, "
              f"T/(B+N) {r[7] / (r[8] + r[9]):.2f}")
    real_after = [(r[7], r[8], r[9]) for r in rows if r[9] is not None]
    real_last = [(r[7], r[8], None) for r in rows if r[9] is None]
    describe("real forecasts, click follows", real_after, flag_rule=False)
    describe("real forecasts, ending on the trigger", real_last, flag_rule=False)

    print("\n2. Single omissions planted in S02 calls (fused gap becomes the trigger)")
    flagged_after = sum(r[3] for r in rows if r[9] is not None)
    upper = poisson_upper(flagged_after)
    for label, xs in sorted(planted(calls).items()):
        recall = describe(label, xs)
        if "click follows" in label:
            print(f"    real forecasts with a click after: {flagged_after}/{len(real_after)} flagged; "
                  f"one-sided 95% Poisson upper {upper:.2f}, at this recall at most "
                  f"{upper / recall:.1f} omission-like ({upper / recall / len(real_after):.0%})")
            ts = [.8 <= t / (b + n) <= 1.2 for t, b, n in xs]
            real_ts = sum(.8 <= t / (b + n) <= 1.2 for t, b, n in real_after)
            bound = poisson_upper(real_ts) / (sum(ts) / len(ts))
            print(f"    sum of neighbours alone: real {real_ts}/{len(real_after)}, at its recall "
                  f"at most {bound:.1f} omission-like ({bound / len(real_after):.0%})")

    print("\n3. Where the matched excess sits (clan, place, year), |O - E| >= 0.5")
    m = [r for r in rows if r[6] is not None]
    groups = defaultdict(list)
    for r in m:
        groups[r[10]].append(r)
    for key, xs in sorted(groups.items(), key=lambda kv: -oe(kv[1])):
        if abs(oe(xs)) < .5:
            continue
        print(f"  {' '.join(key)}: {sum(r[1] for r in xs)}/{len(xs)} vs {sum(r[6] for r in xs):.2f} "
              f"(O - E {oe(xs):+.2f}), flagged {sum(r[3] for r in xs)}, ending on the trigger "
              f"{sum(r[2] == 0 for r in xs)}, median T/B {median(r[4] for r in xs):.2f}, "
              f"T/B >= 1.6 {sum(r[4] >= 1.6 for r in xs)}")
    top = [r for r in m if r[10] in {("PALI", "GAL", "2013"), ("SH", "JPN_Og", "2007"),
                                     ("SH", "JPN_Og", "2008")}]
    print(f"  PALI GAL 2013 and SH JPN_Og 2007-08: {len(top)} matched, O - E {oe(top):.2f} "
          f"of {oe(m):.2f}, flagged {sum(r[3] for r in top)}")
    gone = [r for r in m if r[3]]
    print(f"  the {len(gone)} matched forecasts the flag removes carry O - E {oe(gone):.2f} of {oe(m):.2f}")
    z = [r for r in m if r[2] == 0]
    zs = [r for r in z if r[4] < 1.6]
    print(f"  matched ending on the trigger: {len(z)}, O - E {oe(z):.2f}; "
          f"of these with T/B < 1.6: {len(zs)}, O - E {oe(zs):.2f}")

    print("\n4. Leave one date out, like for like (kept and full both without the date)")
    kept = [r for r in rows if not r[3]]
    shares = []
    for d in sorted({r[0] for r in m}):
        f, k = summary([r for r in rows if r[0] != d]), summary([r for r in kept if r[0] != d])
        shares.append((k[3] / f[3], k[3], f[3], d))
    low = min(shares)
    print(f"  lowest retained share {low[0]:.2f} without {low[3]} "
          f"(kept {low[1]:.4f}, full {low[2]:.4f})")
    low_kept = min(shares, key=lambda s: s[1])
    print(f"  lowest kept advantage/case {low_kept[1]:.4f} without {low_kept[3]}; full without it "
          f"{low_kept[2]:.4f}, share {low_kept[0]:.2f}")
    d = low_kept[3]
    for name, sub in (("full", rows), ("kept", kept)):
        s = summary([r for r in sub if r[0] != d])
        lo, hi, nd = boot([r for r in sub if r[0] != d])
        print(f"    {name} without {d}: {s[1]}/{s[0]} vs {s[2]:.2f}, advantage/case {s[3]:.4f}, "
              f"date bootstrap [{lo:.2f}, {hi:.2f}] on {nd} dates")
    print(f"  {d} alone: {sum(r[0] == d for r in m)} matched, O - E {oe([r for r in m if r[0] == d]):.2f} "
          f"of {oe(m):.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    main(ap.parse_args().pacific)
