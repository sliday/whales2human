"""T-184. W01 ending forecast on long codas, plus two descriptive splits.

The primary set restricts eligible codas and peers to >=12 clicks, where a
forecast issued at click 9 can still miss. A length split of the launch matched
rows uses the final annotated length, which is unknown at forecast time. A
second split groups the same matched forecasts by trigger click, which is known
when the forecast is issued. The W01 rule itself is unchanged.

Caller-association timing only; S02 has no individual identity and no recipient
is claimed. Every S02 date was already used by the launch Pacific result, so this
is an exploratory reanalysis, not a replication.

Usage (inputs outside the checkout):
    python3 -I experiments/w01_long.py --pacific "$D/S02/pacific_coda_data.csv" \
        [--dominica "$D/S01/sperm-whale-dialogues.csv"] [--csv OUT.csv]
Standard library only. Checks source SHA-256 via closing.py.
"""
import argparse
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import closing  # published W01 extraction + opening rule (unchanged)


def score_group(calls):
    """Replicate closing.score's loop on a provided eligible list.

    calls: iterable of (day, gaps, pace). Returns a dict of counts. Matching is
    the launch rule: same date, same trigger click number k, up to three peers
    not yet slowed by k, elapsed within 100 ms and pace within 10 ms, ranked by
    elapsed difference + 4 * pace difference.
    """
    by_day = defaultdict(list)
    for day, gaps, pace in calls:
        by_day[day].append((gaps, pace))
    issued = hits = matched = successes = 0
    expected = 0.0
    remaining = [0, 0, 0, 0]
    date_scores = []          # (day, n_matched, observed_frac, expected_frac, O, E)
    issued_days = set()
    nontrivial = [0, 0]       # descriptive: forecasts with len-k>=3 [hits, issued]
    for day, group in sorted(by_day.items()):
        observed, reference = [], []
        day_O = day_E = 0.0
        for g, pace in group:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            issued_days.add(day)
            issued += 1
            left = len(g) - k
            remaining[min(3, left)] += 1
            hit = left <= 2
            hits += hit
            if left >= 3:
                nontrivial[1] += 1
                nontrivial[0] += hit
            elapsed = sum(g[:k])
            peers = []
            for h, other_pace in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                obs = hit
                ref = mean(left2 <= 2 for _, left2 in near)
                observed.append(obs)
                reference.append(ref)
                day_O += obs
                day_E += ref
        if observed:
            matched += len(observed)
            successes += sum(observed)
            expected += sum(reference)
            date_scores.append((day, len(observed), mean(observed),
                                mean(reference), day_O, day_E))
    eligible = sum(map(len, by_day.values()))
    return {
        "eligible": eligible, "issued": issued, "hits": hits,
        "no_forecast": eligible - issued, "matched": matched,
        "successes": successes, "expected": expected,
        "remaining": remaining, "dates_issued": len(issued_days),
        "date_scores": date_scores, "nontrivial": nontrivial,
    }


def verdict(res):
    """Frozen gates from w01-long-plan.md. No relaxation after scoring."""
    n, O, E = res["matched"], res["successes"], res["expected"]
    if n < 30 or len(res["date_scores"]) < 4:
        return "inconclusive (underpowered)", None
    D = O - E
    a = O / n - E / n
    # leave-largest-date-out
    ds = res["date_scores"]
    biggest = max(ds, key=lambda r: r[1])
    D_wo = D - (biggest[4] - biggest[5])
    up = sum(1 for r in ds if r[4] > r[5])
    down = sum(1 for r in ds if r[4] < r[5])
    if D <= 0 or a < 0.05:
        return "ceiling-driven", (D, a, D_wo, up, down)
    if D >= 5 and a >= 0.10 and D_wo > 0 and up > down:
        return "not merely a ceiling", (D, a, D_wo, up, down)
    return "inconclusive", (D, a, D_wo, up, down)


def trigger_click(gaps):
    """Published click number that closes the first >=100 ms gap from click 9."""
    k = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
    return None if k is None else k + 1


def decompose_by_trigger(calls):
    """Descriptive: split launch matched forecasts by trigger click.

    The trigger click is known when the forecast is issued. Matching keeps the
    full launch peer pool. No new decision gate.
    """
    by_day = defaultdict(list)
    for day, gaps, pace in calls:
        by_day[day].append((gaps, pace))
    classes = {
        "clicks_9_11": [0, 0.0, 0, 0, 0],  # O, E, matched, issued, misses
        "click_12_plus": [0, 0.0, 0, 0, 0],
    }
    for day, group in sorted(by_day.items()):
        for g, pace in group:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            click = k + 1
            cls = "clicks_9_11" if click <= 11 else "click_12_plus"
            hit = (len(g) - k) <= 2
            classes[cls][3] += 1
            classes[cls][4] += not hit
            elapsed = sum(g[:k])
            peers = []
            for h, other_pace in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if not peers:
                continue
            near = sorted(peers, key=lambda x: x[0])[:3]
            classes[cls][0] += hit
            classes[cls][1] += mean(left <= 2 for _, left in near)
            classes[cls][2] += 1
    return classes


def print_trigger_split(name, calls):
    print(f"\n== {name} matched forecasts grouped by trigger click (full peer pool) ==")
    print("  the length split uses the final annotated length, unknown at forecast time")
    for cls, (O, E, n, issued, misses) in decompose_by_trigger(calls).items():
        if n:
            print(f"  {cls}: forecasts {issued} misses {misses}; "
                  f"matched {O}/{n} vs {E:.4f} expected; O-E={O-E:+.4f}")
        else:
            print(f"  {cls}: forecasts {issued} misses {misses}; no matched forecasts")


def decompose_by_length(calls):
    """Descriptive: split the LAUNCH matched advantage by final forecast length,
    keeping the full (launch) peer pool. Final length is unknown at forecast
    time, so this split uses the outcome. No new decision gate; the frozen
    gates apply only to the restricted primary set.
    """
    by_day = defaultdict(list)
    for day, gaps, pace in calls:
        by_day[day].append((gaps, pace))
    classes = {"trivial_le11": [0, 0.0, 0], "long_ge12": [0, 0.0, 0]}  # O, E, n
    for day, group in sorted(by_day.items()):
        for g, pace in group:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            elapsed = sum(g[:k])
            peers = []
            for h, other_pace in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if not peers:
                continue
            near = sorted(peers, key=lambda x: x[0])[:3]
            obs = (len(g) - k) <= 2
            ref = mean(left <= 2 for _, left in near)
            cls = "trivial_le11" if len(g) + 1 <= 11 else "long_ge12"
            classes[cls][0] += obs
            classes[cls][1] += ref
            classes[cls][2] += 1
    return classes


def report(name, res, show_dates=True):
    n, O, E = res["matched"], res["successes"], res["expected"]
    print(f"\n== {name} ==")
    print(f"  {res['eligible']} eligible, {res['no_forecast']} no forecast, "
          f"{res['hits']}/{res['issued']} within two on {res['dates_issued']} date(s)")
    print(f"  clicks remaining [0,1,2,3+]: {res['remaining']}")
    if n:
        ds = res["date_scores"]
        real, base = zip(*[(r[2], r[3]) for r in ds])
        print(f"  matched {O}/{n} vs {E:.4f} expected; O-E={O-E:+.4f}; "
              f"advantage={O/n - E/n:+.4f}")
        print(f"  equal weight per date ({len(ds)} dates): "
              f"{mean(real):.1%} vs {mean(base):.1%}")
        nt = res["nontrivial"]
        print(f"  descriptive non-trivial (len-k>=3): {nt[0]}/{nt[1]} within two")
        if show_dates:
            for day, m, of, ef, dO, dE in ds:
                print(f"    {day}: {dO:.0f}/{m} vs {dE:.4f}  (O-E={dO-dE:+.4f})")
    else:
        print("  no within-date matches")
    v, extra = verdict(res)
    print(f"  frozen verdict: {v}")
    if extra:
        D, a, D_wo, up, down = extra
        print(f"    D={D:+.4f} advantage={a:+.4f} D_without_largest_date={D_wo:+.4f} "
              f"dates up/down={up}/{down}")
    return v


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--dominica", type=Path)
    ap.add_argument("--birth", type=Path)
    ap.add_argument("--csv", type=Path)
    args = ap.parse_args()

    pac = list(closing.calls("pacific", args.pacific))
    full = score_group(pac)
    # Guard: reproduce the launch full Pacific row before any restriction.
    assert full["eligible"] == 354 and full["issued"] == 285 and full["hits"] == 268, \
        f"launch guard failed: {full['eligible']}/{full['issued']}/{full['hits']}"
    assert full["matched"] == 129 and full["successes"] == 123, "launch matched guard failed"
    print(f"launch full Pacific guard PASS: {full['eligible']} eligible, "
          f"{full['hits']}/{full['issued']}, matched {full['successes']}/{full['matched']} "
          f"vs {full['expected']:.2f}")

    long = [c for c in pac if len(c[1]) + 1 >= 12]
    trivial = [c for c in pac if len(c[1]) + 1 <= 11]
    report("Pacific FULL (launch reference)", full, show_dates=False)
    v_long = report("Pacific LONG >=12 clicks (PRIMARY)", score_group(long))
    report("Pacific TRIVIAL <=11 clicks (ceiling reference)", score_group(trivial),
           show_dates=False)

    print("\n== Pacific launch advantage decomposed by forecast length (full peer pool) ==")
    print("  this split uses the final annotated length, unknown at forecast time")
    dec = decompose_by_length(pac)
    for cls, (O, E, n) in dec.items():
        if n:
            print(f"  {cls}: matched {O}/{n} vs {E:.4f} expected; O-E={O-E:+.4f}")
        else:
            print(f"  {cls}: no matched forecasts")
    print_trigger_split("Pacific", pac)

    if args.dominica:
        dom = list(closing.calls("dominica", args.dominica))
        dlong = [c for c in dom if len(c[1]) + 1 >= 12]
        report("Dominica dev FULL (reference)", score_group(dom), show_dates=False)
        report("Dominica dev LONG >=12 clicks", score_group(dlong))
        print("\n== Dominica launch advantage decomposed by forecast length (full peer pool) ==")
        print("  this split uses the final annotated length, unknown at forecast time")
        for cls, (O, E, n) in decompose_by_length(dom).items():
            if n:
                print(f"  {cls}: matched {O}/{n} vs {E:.4f} expected; O-E={O-E:+.4f}")
        print_trigger_split("Dominica", dom)

    if args.birth:
        bir = list(closing.calls("birth", args.birth))
        bfull = score_group(bir)
        assert bfull["eligible"] == 96 and bfull["issued"] == 84 and bfull["hits"] == 79, \
            "birth launch guard failed"
        assert bfull["matched"] == 76 and bfull["successes"] == 72, "birth matched guard failed"
        print(f"\nbirth full guard PASS: {bfull['eligible']} eligible, "
              f"{bfull['hits']}/{bfull['issued']}, matched {bfull['successes']}/{bfull['matched']} "
              f"vs {bfull['expected']:.2f}")
        blong = [c for c in bir if len(c[1]) + 1 >= 12]
        report("Birth FULL (launch reference)", bfull, show_dates=False)
        report("Birth LONG >=12 clicks", score_group(blong), show_dates=False)
        print("\n== Birth launch advantage decomposed by forecast length (full peer pool) ==")
        print("  this split uses the final annotated length, unknown at forecast time")
        for cls, (O, E, n) in decompose_by_length(bir).items():
            if n:
                print(f"  {cls}: matched {O}/{n} vs {E:.4f} expected; O-E={O-E:+.4f}")
            else:
                print(f"  {cls}: no matched forecasts")
        print_trigger_split("Birth", bir)

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["sample", "date", "matched", "observed", "expected", "O_minus_E"])
            for day, m, of, ef, dO, dE in score_group(long)["date_scores"]:
                w.writerow(["pacific_long", day, m, f"{dO:.0f}", f"{dE:.6f}",
                            f"{dO-dE:.6f}"])
        print(f"\nwrote {args.csv}")
    print(f"\nPRIMARY verdict: {v_long}")


if __name__ == "__main__":
    main()
