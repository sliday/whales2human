"""T-184 robustness. Descriptive uncertainty and sensitivity for w01_long.py.

These are NOT new decision gates. The frozen primary gates live in
w01-long-plan.md and are unchanged. This script adds:
  1. Date-bootstrap 95% intervals (dates are the unit) for the Pacific long
     restricted O-E and for the launch-advantage decomposition.
  2. The full leave-one-date-out distribution for the Pacific long restricted set.
  3. Sensitivity of the decomposition to the matching tolerances (elapsed, pace,
     peer cap) -- a rival check that the ceiling dominance is not a matching artifact.
  4. Peer-composition diagnostic: for ceiling-trivial forecasts, how much peer
     weight comes from >=12-click codas. This is a sample composition count.
  5. Explicit ceiling-algebra assertions (every <=11-click forecast is a hit;
     every trigger fires at click >= 9).

Usage (inputs outside the checkout, stdlib only):
    python3 -I experiments/w01_long_robust.py --pacific "$D/S02/pacific_coda_data.csv" \
        [--dominica "$D/S01/sperm-whale-dialogues.csv"] [--boot 10000] [--seed 184]
"""
import argparse
import os
import random
import sys
from collections import defaultdict
from statistics import mean

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import closing  # published extraction + opening rule (unchanged)


def trigger(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)


def matched(group, dt_tol=.100, dp_tol=.010, cap=3):
    """Yield (forecast_nclicks, obs, ref, peer_long_weight) per matched forecast.

    peer_long_weight = sum of (1/len(near)) over near peers with >=12 clicks,
    i.e. the fraction of the expectation contributed by long peers.
    """
    for g, pace in group:
        k = trigger(g)
        if k is None:
            continue
        elapsed = sum(g[:k])
        peers = []
        for h, op in group:
            if len(h) < k or max(h[7:k]) >= .100:
                continue
            dt = abs(sum(h[:k]) - elapsed)
            dp = abs(op - pace)
            if dt <= dt_tol and dp <= dp_tol:
                peers.append((dt + 4 * dp, len(h) - k, len(h) + 1))
        if peers:
            near = sorted(peers, key=lambda x: x[0])[:cap]
            ref = mean(l <= 2 for _, l, _ in near)
            long_w = mean(nc >= 12 for _, _, nc in near)
            yield len(g) + 1, (len(g) - k) <= 2, ref, long_w


def per_date(calls, minlen=0, maxlen=10**9, **kw):
    by_day = defaultdict(list)
    for day, g, p in calls:
        if minlen <= len(g) + 1 <= maxlen:
            by_day[day].append((g, p))
    rows = []
    for day, group in sorted(by_day.items()):
        O = E = 0.0
        n = 0
        for flen, obs, ref, lw in matched(group, **kw):
            O += obs
            E += ref
            n += 1
        if n:
            rows.append((day, n, O, E))
    return rows


def decompose_per_date(calls, **kw):
    by_day = defaultdict(list)
    for day, g, p in calls:
        by_day[day].append((g, p))
    rows = []
    for day, group in sorted(by_day.items()):
        tO = tE = lO = lE = 0.0
        tn = ln = 0
        trivial_longw = []
        for flen, obs, ref, lw in matched(group, **kw):
            if flen <= 11:
                tO += obs; tE += ref; tn += 1
                trivial_longw.append(lw)
            else:
                lO += obs; lE += ref; ln += 1
        rows.append((day, tn, tO, tE, ln, lO, lE,
                     mean(trivial_longw) if trivial_longw else None))
    return rows


def boot_ci(rows, idxO, idxE, boot, seed):
    rng = random.Random(seed)
    m = len(rows)
    diffs = []
    for _ in range(boot):
        s = [rows[rng.randrange(m)] for _ in range(m)]
        O = sum(r[idxO] for r in s)
        E = sum(r[idxE] for r in s)
        diffs.append(O - E)
    diffs.sort()
    lo = diffs[int(.025 * boot)]
    hi = diffs[int(.975 * boot)]
    return lo, hi


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--dominica")
    ap.add_argument("--boot", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=184)
    args = ap.parse_args()
    from pathlib import Path
    pac = list(closing.calls("pacific", Path(args.pacific)))

    # 5. Ceiling algebra assertions.
    n_triv = n_triv_hit = 0
    min_trigger_click = 10**9
    for day, g, p in pac:
        k = trigger(g)
        if k is None:
            continue
        min_trigger_click = min(min_trigger_click, k + 1)
        if len(g) + 1 <= 11:
            n_triv += 1
            n_triv_hit += (len(g) - k) <= 2
    assert n_triv == n_triv_hit, "ceiling violated: a <=11-click forecast missed"
    assert min_trigger_click >= 9, "trigger fired before click nine"
    print(f"ceiling algebra: {n_triv_hit}/{n_triv} <=11-click forecasts are hits "
          f"(all guaranteed); earliest trigger click = {min_trigger_click}")

    # 2. Leave-one-date-out for Pacific long restricted.
    long_rows = per_date(pac, minlen=12)
    totO = sum(r[2] for r in long_rows)
    totE = sum(r[3] for r in long_rows)
    D = totO - totE
    lodo = []
    for i, r in enumerate(long_rows):
        d = D - (r[2] - r[3])
        lodo.append((r[0], d))
    print(f"\nPacific long restricted: matched O-E = {D:+.4f} "
          f"on {sum(r[1] for r in long_rows)} forecasts, {len(long_rows)} dates")
    print("  leave-one-date-out O-E:")
    for day, d in sorted(lodo, key=lambda x: x[1]):
        print(f"    drop {day}: {d:+.4f}")
    print(f"  LODO range [{min(d for _, d in lodo):+.4f}, {max(d for _, d in lodo):+.4f}]")

    # 1. Date bootstrap CIs.
    lo, hi = boot_ci(long_rows, 2, 3, args.boot, args.seed)
    print(f"  date-bootstrap {args.boot}x 95% CI for long O-E: [{lo:+.4f}, {hi:+.4f}]")

    dec = decompose_per_date(pac)
    # rows: (day, tn, tO, tE, ln, lO, lE, trivial_longw)
    tlo, thi = boot_ci(dec, 2, 3, args.boot, args.seed + 1)
    llo, lhi = boot_ci(dec, 5, 6, args.boot, args.seed + 2)
    tot_tO = sum(r[2] for r in dec); tot_tE = sum(r[3] for r in dec)
    tot_lO = sum(r[5] for r in dec); tot_lE = sum(r[6] for r in dec)
    share = (tot_tO - tot_tE) / ((tot_tO - tot_tE) + (tot_lO - tot_lE))
    print(f"\nDecomposition (full peer pool): trivial O-E={tot_tO-tot_tE:+.4f} "
          f"95% CI [{tlo:+.4f}, {thi:+.4f}]; long O-E={tot_lO-tot_lE:+.4f} "
          f"95% CI [{llo:+.4f}, {lhi:+.4f}]")
    print(f"  trivial share of launch advantage: {share:.1%}")

    # 4. Peer composition for trivial forecasts.
    allw = [r[7] for r in dec if r[7] is not None]
    # weight by trivial matched count per date
    wnum = sum(r[1] * r[7] for r in dec if r[7] is not None)
    wden = sum(r[1] for r in dec if r[7] is not None)
    print(f"  mean peer-weight from >=12-click codas for trivial forecasts: "
          f"{wnum/wden:.3f} (1.0 = all peers long)")

    # 3. Matching-tolerance sensitivity of the decomposition.
    print("\nMatching sensitivity (trivial O-E / long O-E / trivial share):")
    for dt in (.050, .100, .150, .200):
        for dp in (.005, .010, .020):
            for cap in (1, 3, 5):
                d = decompose_per_date(pac, dt_tol=dt, dp_tol=dp, cap=cap)
                tO = sum(r[2] for r in d); tE = sum(r[3] for r in d)
                lO = sum(r[5] for r in d); lE = sum(r[6] for r in d)
                tD, lD = tO - tE, lO - lE
                sh = tD / (tD + lD) if (tD + lD) else float("nan")
                print(f"  dt={dt*1000:.0f}ms dp={dp*1000:.0f}ms cap={cap}: "
                      f"trivial {tD:+.2f} / long {lD:+.2f} / share {sh:.0%}")

    if args.dominica:
        dom = list(closing.calls("dominica", Path(args.dominica)))
        dl = per_date(dom, minlen=12)
        dO = sum(r[2] for r in dl); dE = sum(r[3] for r in dl)
        dlo, dhi = boot_ci(dl, 2, 3, args.boot, args.seed + 3)
        print(f"\nDominica dev long restricted: O-E={dO-dE:+.4f} "
              f"95% CI [{dlo:+.4f}, {dhi:+.4f}] on {sum(r[1] for r in dl)} forecasts")


if __name__ == "__main__":
    main()
