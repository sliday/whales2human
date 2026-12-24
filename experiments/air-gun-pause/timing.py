"""How far off are the listed times of shots, and what does step 1 of check_yes.py take by chance? python3 timing.py TABLES, 1 GB, three minutes.

Recordings of stations 14 and 16. First 150 with shots that are heard in the click band, all without a whale: how many shots have a peak at the same
lag, by how far the lags may lie apart. Then 100 whales with the shots of other days, which made none of their clicks: what step 1 takes from them.
"""

import concurrent.futures
import sys

import numpy as np

import air_gun_pause as g
import check_yes
import rule

APART = (0.012, 0.020, 0.030, 0.045, 0.060)  # s


def shots_with_peak(shots, times, apart):
    """The largest share of shots that have a peak at one lag, above chance."""
    last = np.searchsorted(shots, times, "right") - 1
    k, x = np.r_[last, last - 1], np.tile(np.arange(len(times)), 2)
    k, x = k[k >= 0], x[k >= 0]
    best = 0
    for drift in np.arange(-25, 26) * 1e-4:
        even = times[x] - shots[k] - drift * (times[x] - 339)
        order = np.sort(even)
        n = np.searchsorted(order, order + apart) - np.arange(len(order))
        low = order[int(np.argmax(n))]
        best = max(best, len(set(k[(even >= low) & (even <= low + apart)])))
    chance = len(times) / 675 * apart * len(shots)
    return (best - chance) / (len(shots) - chance)


def pulses(r):
    peaks = check_yes.peaks_of(*g.levels(*g.read(r["file"]))[1])
    return [shots_with_peak(np.array(r["shots"]), np.concatenate([p[0] for p in peaks]), w) for w in APART]


def taken(r):
    """Clicks of the whale, those that step 1 takes, and those that it would take with the first limit alone."""
    peaks, tc, out = check_yes.peaks_of(*g.levels(*g.read(r["file"]))[1]), np.concatenate(g.trains(r)), []
    for sure in (5, 0):
        check_yes.SURE = sure
        out.append(np.isin(tc, check_yes.by_shots(r["shots"], peaks)).sum())
    return len(tc), *out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    rows, rng = rule.load(sys.argv[1], True), np.random.default_rng(4)
    alone = [r for r in rows if g.has_shots(r) and not any(r["pieces"]) and r["leak"] > g.LEAK]
    alone = [alone[k] for k in rng.choice(len(alone), 150, replace=False)]
    whales = [rule.with_shots_of(rule.WHALES[k], rng) for k in rng.choice(len(rule.WHALES), 100, replace=False)]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        share = np.array(list(pool.map(pulses, alone, chunksize=4)))
        clicks = np.array(list(pool.map(taken, whales, chunksize=4)))
    clear = share[share[:, -1] > 0.6]
    print(
        f"{len(clear)} of {len(share)} recordings without a whale have a peak at the same lag after most shots, if the lags may lie {APART[-1] * 1000:.0f} ms apart"
    )
    for w, v in zip(APART, np.median(clear, axis=0)):
        print(f"  lags up to {w * 1000:.0f} ms apart: {v:.0%} of the shots, middle recording")
    print(
        f"{len(clicks)} whales with the shots of other days: step 1 takes {clicks[:, 1].sum() / clicks[:, 0].sum():.2%} of their clicks, "
        f"in {np.mean(clicks[:, 1] > 0):.0%} of the recordings. With its first limit alone it would take {clicks[:, 2].sum() / clicks[:, 0].sum():.1%}"
    )
