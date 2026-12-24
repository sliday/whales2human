"""How often does the frozen test of silent-sleep.md pass by luck? Made-up dates, no recordings. Usage: python3 -I luck.py      (NumPy, SciPy)

A date is its shallow time, cut into steps of 5 s, with one block of rest. A talk is a row of calls 5 s apart, put anywhere (no link) or
anywhere outside the rest (a real quiet). As in score.py, all calls of a date are moved round together against the shallow time.
Settled rule: a date counts if moving round gives 10 calls or more in its rest; at least four such dates; on 80% of them, rounded up,
fewer calls in the rest than a tenth of that. Joint odds: the share of moves with as few calls in the rest as seen or fewer, one value
for each date that counts, by Fisher's method, .05 or less. HOLDS needs both.
"""
import numpy as np
from scipy.stats import chi2

rng, SETS, STEP = np.random.default_rng(1), 2000, 12  # steps in a minute


def dates(n, shallow, rest, talks, size, quiet):
    """For n dates: calls in the rest, calls by moving round, share of moves with as few or fewer."""
    m, r = shallow * STEP, rest * STEP
    at = np.arange(m)
    first = rng.integers(0, m - r + 1, n)
    calls = np.zeros((n, m))
    for _ in range(talks):
        if quiet:  # all calls before the rest or all after it
            before, after = np.maximum(first - size + 1, 0), np.maximum(m - first - r - size + 1, 0)
            k = (rng.random(n) * (before + after)).astype(int)
            start = np.where(k < before, k, k - before + first + r)
        else:
            start = rng.integers(0, m - size + 1, n)
        calls += (at >= start[:, None]) & (at < start[:, None] + size)
    sums = np.cumsum(np.concatenate([np.zeros((n, 1)), calls, calls[:, :r]], 1), 1)
    z = sums[:, r:r + m] - sums[:, :m]  # calls in a rest that begins at each step
    seen = z[np.arange(n), first]
    return seen, z.mean(1), (z <= seen[:, None]).mean(1)


def shares(days, *setting):
    seen, chance, odds = (v.reshape(SETS, days) for v in dates(SETS * days, *setting))
    counts = chance >= 10 - 1e-9
    n = counts.sum(1)
    settled = (n >= 4) & ((counts & (seen < chance / 10)).sum(1) >= np.ceil(.8 * n - 1e-9))
    joint = chi2.sf(-2 * np.where(counts, np.log(odds), 0).sum(1), 2 * np.maximum(n, 1)) <= .05
    return np.mean(n >= 4), settled.mean(), (settled & joint).mean()


if __name__ == "__main__":
    print("setting of the first check, 11 min of rest, 2 talks of 12 calls, 8 dates: sets with four dates that count, sets that pass")
    for shallow in (26, 27, 67, 117):
        a, b, _ = shares(8, shallow, 11, 2, 12, False)
        print(f"  {shallow} min of shallow time: {a:.1%}, {b:.1%}")
    print("30 min of rest a date. Passed by luck: settled rule, with joint odds. Real quiet: settled rule, with joint odds")
    worst = 0
    for days in (5, 8):
        for shallow in (67, 83, 117):
            for talks, size in ((1, 40), (2, 24), (4, 12), (6, 12), (10, 12)):
                _, a, b = shares(days, shallow, 30, talks, size, False)
                _, c, d = shares(days, shallow, 30, talks, size, True)
                worst = max(worst, b)
                print(f"  {days} dates, {shallow} min, talks {talks} of {size}: luck {a:.1%}, {b:.1%} | quiet {c:.1%}, {d:.1%}", flush=True)
    print(f"most sets passed by luck with joint odds in the 30 settings: {worst:.2%}")
