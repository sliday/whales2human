"""Design calculation for experiments/w02-steward/plan.md: resample whole public dates.

    python3 -I experiments/w02-steward/power_dates.py WORK_DIR

WORK_DIR is the self-test folder (it holds the converted dev/ and a1/ inputs). The runner
selects the trips on the 14 public dates (7 development, 7 later, one of them without a
trip). A new run is imitated by drawing k dates and keeping all their trips. It is scored
as the plan scores a holder run (amendment 2): the frozen verdict on all trips decides,
and the request is met when the trips with shared descents counted once reach 20 (k >= 3
always). Scenarios: development dates, later dates, all 14, and the same draws with the
fast labels permuted across the drawn trips (no effect). Spent data, design only.

Dates are drawn with replacement (a bootstrap): the public dates stand for the population
of new dates, and a holder's dates are new draws from it, not a subset of the public ones.
Drawing without replacement would, at k = 7, return the public development set itself every
time and show no spread at all. A date drawn twice counts as two dates, which matters only
for the 3-date floor, and every k here is at least 3.

Version 1 of this calculation (plan, amendment 1) scored only the trips kept by the old
guard G1 and left out the date without a trip; its table stays in the plan.
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w02_steward as R  # noqa: E402

SEED, REPS = 20261222, 20000
KS = (3, 4, 5, 6, 8, 10)


def by_date(folder):
    """Per date: (fast, away) of every trip, and the number of trips with shared descents counted once."""
    res = R.run(folder, allow_spent=True)
    out = {m["date"]: ([], 0) for m in res["meta"]}
    for e in res["events"]:
        out[e["date"]][0].append((e["fast"], e["away"]))
    for e in res["once"]:
        trips, n = out[e["date"]]
        out[e["date"]] = (trips, n + 1)
    return out


_cache = {}


def fisher(a, b, c, d):
    k = (a, b, c, d)
    if k not in _cache:
        _cache[k] = R.fisher_exact([[a, b], [c, d]], alternative="greater")[1]
    return _cache[k]


def verdict(trips, ndates):
    fn = sum(f for f, _ in trips)
    n = len(trips)
    sn = n - fn
    if n < 10 or fn < 3 or sn < 3 or ndates < 3:
        return "INSUFFICIENT"
    fa = sum(a for f, a in trips if f)
    sa = sum(a for f, a in trips if not f)
    ok = sum(f == a for f, a in trips)
    p = fisher(fa, fn - fa, sa, sn - sa)
    diff = fa / fn - sa / sn
    if diff >= 0.5 and ok >= 0.8 * n and p <= 0.05:
        return "HELD"
    if diff < 0.25 or p > 0.20:
        return "FAILED"
    return "WEAKENED"


def main():
    work = Path(sys.argv[1])
    dev, later = by_date(work / "dev"), by_date(work / "a1")
    scen = {"development dates": dev, "later dates": later, "all 14 dates": {**dev, **later}}
    rng = np.random.default_rng(SEED)
    for name, d in scen.items():
        keys = sorted(d)
        trips_all = [t for k in keys for t in d[k][0]]
        n, fast = len(trips_all), sum(f for f, _ in trips_all)
        away_f = sum(a for f, a in trips_all if f)
        away_s = sum(a for f, a in trips_all if not f)
        print(f"\n{name}: {len(keys)} dates, {n} trips ({sum(d[k][1] for k in keys)} with shared descents "
              f"counted once), fast {away_f}/{fast} away, slower {away_s}/{n - fast} away")
        print("  k dates | mean trips | mean once | P(request met) | held | weakened | failed | insufficient | "
              "held if request met | no effect: held / failed")
        for k in KS:
            tally, null = defaultdict(int), defaultdict(int)
            met = met_held = 0
            sizes, once = [], []
            for _ in range(REPS):
                pick = rng.integers(0, len(keys), k)
                trips = [t for i in pick for t in d[keys[i]][0]]
                n_once = sum(d[keys[i]][1] for i in pick)
                v = verdict(trips, k)
                tally[v] += 1
                sizes.append(len(trips))
                once.append(n_once)
                if n_once >= R.REQUEST_TRIPS:
                    met += 1
                    met_held += v == "HELD"
                f = rng.permutation([t[0] for t in trips])
                null[verdict(list(zip(f, [t[1] for t in trips])), k)] += 1
            print(f"  {k:7d} | {np.mean(sizes):10.1f} | {np.mean(once):9.1f} | {met / REPS:14.2f} | "
                  f"{tally['HELD'] / REPS:4.2f} | {tally['WEAKENED'] / REPS:8.2f} | {tally['FAILED'] / REPS:6.2f} | "
                  f"{tally['INSUFFICIENT'] / REPS:12.2f} | {(met_held / met if met else float('nan')):19.2f} | "
                  f"{null['HELD'] / REPS:.3f} / {null['FAILED'] / REPS:.2f}")


if __name__ == "__main__":
    main()
