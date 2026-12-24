"""Do peaks that do not belong to the whale come more often right after a shot? python3 after_shot.py TABLES [other], 1 GB, a minute. Decides nothing.

TABLES are the lines of the scan with their peaks. Asked for by @siriusfreak before the verdict. Recordings with shots and a whale, one group in which the
shots are not heard in the click band and one in which they are. For each tenth of a second up to 1.5 s after a shot: peaks outside the whale's chain
for every second listened, over the same from 3 to 6 s after a shot. The error comes from leaving out each calendar week. A tenth that is off by more
than 5% is named. With `other` every recording gets the shots of another day, which cannot have made its peaks.
"""

import collections
import sys

import numpy as np

import air_gun_pause as g

EDGES = np.r_[np.arange(16) / 10, 3.0, 6.0]  # s after a shot. The bin from 1.5 to 3 s is not used
FLAG = 0.05


def count(r, shots):
    """Peaks outside the chain and seconds listened, in each bin after a shot. Only in pieces that have a whale, because only their peaks are kept."""
    n, heard = np.zeros(len(EDGES) - 1), np.zeros(len(EDGES) - 1)
    for i, (p, k) in enumerate(zip(r["pieces"], r["peaks"])):
        if not p:
            continue
        a, b = 1.0 + g.PIECE * i, 1.0 + g.PIECE * (i + 1)
        rest = np.array(k[0])[~np.isin(k[0], p["tc"])]
        for s, after in zip(shots, np.r_[shots[1:], np.inf]):
            low, high = np.clip(s + EDGES[:-1], a, min(b, after)), np.clip(s + EDGES[1:], a, min(b, after))
            heard += np.maximum(high - low, 0)
            n += np.searchsorted(rest, high) - np.searchsorted(rest, low)
    return n, heard


def ratio(n, heard):
    return n[:15] / heard[:15] / (n[16] / heard[16])


def tell(name, rows):
    weeks = collections.defaultdict(lambda: np.zeros((2, len(EDGES) - 1)))
    for week, got in rows:
        weeks[week] += got
    all_ = sum(weeks.values())
    without = np.array([ratio(*(all_ - v)) for v in weeks.values()])
    value, error = ratio(*all_), np.sqrt((len(weeks) - 1) * np.mean((without - without.mean(axis=0)) ** 2, axis=0))
    print(f"{name}: {len(rows)} recordings, {len(weeks)} weeks, {all_[0][:15].sum():.0f} peaks up to 1.5 s after a shot")
    print("  " + "  ".join(f"{v:.3f} ± {e:.3f}" for v, e in zip(value, error)))
    off = [f"{EDGES[i]:.1f} to {EDGES[i + 1]:.1f} s" for i in np.flatnonzero(np.abs(value - 1) > FLAG)]
    print("  off by more than 5%: " + (", ".join(off) or "none"))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    rows, rng = [r for r in g.lines(sys.argv[1]) if g.takes_part(r)], np.random.default_rng(g.a.SEED)
    out = {True: [], False: []}
    for r in rows:
        shots = np.array(r["shots"])
        while len(sys.argv) == 3:
            s = rows[rng.integers(len(rows))]
            if s["day"] != r["day"]:
                shots = np.array(s["shots"])
                break
        out[r["leak"] <= g.LEAK].append((g.week(r), count(r, shots)))
    tell("shots not heard in the click band", out[True])
    tell("shots heard in the click band", out[False])
