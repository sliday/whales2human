"""Usage: python3 -I experiments/gulf_codas_closing.py [CALLS.csv]

The frozen W01 rule (closing.py) on the Gulf calls: after click nine of a rapid run, does the first gap of 100 ms or more leave at
most two clicks? Compared with peers of the same date at the same click, pace and elapsed time. The program of question 3 in
gulf-codas-plan.md. Needs numpy.
"""

import sys
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gulf_codas as G

W01 = run_path(str(HERE / "closing.py"))
SLOW = 0.1 - 1e-10  # s


def cross(g):
    return next((i + 1 for i in range(7, len(g)) if g[i] >= SLOW), None)


def forecasts(runs):
    """For one date's (gaps, pace): hit, share of its peers that also ended (or nan), and the slow gap over the one before it."""
    out = []
    for i, (g, pace) in enumerate(runs):
        k = cross(g)
        if k is None:
            continue
        peers = []
        for j, (h, other) in enumerate(runs):
            if j != i and len(h) >= k and (cross(h) or 99) > k:
                late, off = abs(sum(h[:k]) - sum(g[:k])), abs(other - pace)
                if late <= 0.1 and off <= 0.01:
                    peers.append((late + 4 * off, j, len(h) - k <= 2))
        ended = [p[2] for p in sorted(peers)[:3]]
        out.append((len(g) - k <= 2, np.mean(ended) if ended else np.nan, g[k - 1] / g[k - 2]))
    return out


def main(path):
    runs, dates = {}, {}
    for hour, calls in G.load(path, lead=-99).items():
        for call in calls:
            g = [round(x, 7) for x in np.diff(call[3])]
            pace = W01["opening"](g)
            if pace is not None:
                runs.setdefault(hour[:10], []).append((g, pace))
    some = {d: forecasts(v) for d, v in runs.items()}
    some = {d: v for d, v in some.items() if v}
    all_ = [f for v in some.values() for f in v]
    print(f"{sum(map(len, runs.values()))} runs qualify on {len(runs)} dates, {len(all_)} forecasts on {len(some)}, right {sum(f[0] for f in all_)}")
    for name, use in (("QUESTION 3", lambda f: True), ("  without gaps 1.8 to 2.2 times the one before", lambda f: not 1.8 <= f[2] <= 2.2)):
        gain = {d: [f[0] - f[1] for f in v if use(f) and f[1] == f[1]] for d, v in some.items()}
        gain = {d: v for d, v in gain.items() if v}
        n = sum(map(len, gain.values()))
        if len(gain) < 3:
            print(f"{name}: {n} matched forecasts on {len(gain)} dates, UNDETERMINED")
            continue
        mean = lambda left: np.mean([x for d, v in gain.items() if d != left for x in v])
        a, left = mean(None), [mean(d) for d in gain]
        se = G.spread(left)
        word = "HOLDS" if a - 1.96 * se > 0 and min(left) > 0 else "FAILS" if a <= 0 else "UNDETERMINED"
        hits = sum(f[0] for v in some.values() for f in v if use(f) and f[1] == f[1])
        print(f"{name}: {n} matched on {len(gain)} dates, right {hits}, peers {hits - a * n:.2f}, gain {a:.3f} ({a - 1.96 * se:.3f} to {a + 1.96 * se:.3f}), without one date {min(left):.3f} to {max(left):.3f} -> {word}")
    print("The same through closing.py:")
    W01["score_calls"]("gulf", [(d, g, p) for d, v in runs.items() for g, p in v])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else G.CALLS)
