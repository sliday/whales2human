"""Two uses of listing.py on the dives of T-1442. Reads depth only, no coda table. Checks the files against inputs.sha256.

example.py S06     whole dives below 200 m, ten minutes or more under 5 m, windows 150 to 30 s before and 30 to 150 s after leaving
"""
import re
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import brentq
from scipy.stats import binom

from listing import expected, share, verified, worn

TAGS = "106a 106b 114a 114b 085a 100a 100b 103a".split()
before, after, day = [], [], []
for f in verified(sys.argv[1]):
    tag = re.match(r"sw\d\d_(\d+[a-z])prh", f.name)[1]
    if tag not in TAGS:
        continue
    m = loadmat(f, variable_names=["p", "fs"])
    fs = float(m["fs"].squeeze())
    p = np.nan_to_num(m["p"].ravel().astype(float))
    first, last = map(int, worn(p, fs))
    p = p[(np.arange(int(len(p) / fs)) * fs).astype(int)]
    day.append(p[first:last])
    under = np.r_[False, p >= 5, False].astype(int)
    dives = [(i, j) for i, j in zip(np.flatnonzero(np.diff(under) == 1), np.flatnonzero(np.diff(under) == -1))
             if j - i >= 600 and p[i:j].max() >= 200 and i - 150 >= first and j < len(p)]
    before += [p[i - 150:i - 30] for i, _ in dives]
    after += [p[i + 30:i + 150] for i, _ in dives]

b, a, d = (np.concatenate(x) for x in (before, after, day))
print(f"{len(before)} dives on {len(day)} tags. Expected share listed, middle (low to high):")
for name, z in (("150 to 30 s before leaving", b), ("30 to 150 s after leaving", a), ("whole day on the whale", d)):
    print("  {:27} {:.2f} ({:.2f} to {:.2f})".format(name, *expected(z)))

DIVES, AFTER, RANDOM = 22, 7, 1.8  # T-1442: dives, dives with a coda only after leaving (1 only before), dives expected at random times


def holds(rate, s):
    """Chance that a window lists something: exchanges arrive at random, `rate` per window, each listed whole or not at all."""
    return 1 - np.exp(-rate * s)


def compare(rate, s_before, s_after):
    """Share of 'only after' among dives with something listed in one window only."""
    x, y = holds(rate, s_before), holds(rate, s_after)
    only, other = (y * (1 - x)).sum(), (x * (1 - y)).sum()
    return only / (only + other)


print(f"If whales call equally often everywhere, the table alone gives, against T-1442 ({AFTER} only after, 1 only before; {RANDOM} of {DIVES} at random times):")
# the contrast is widest with a low share above 2 m and a high one below, and narrowest the other way round
wins = [z[:len(z) // 120 * 120].reshape(-1, 120) for z in day]
for name, top, below in (("middle rates", 0, 0), ("widest contrast", 1, 2), ("narrowest contrast", 2, 1)):
    rates = lambda z: np.where(z < 2, share(z, column=top), share(z, column=below)).mean(1)
    s_before, s_after, s_day = rates(np.array(before)), rates(np.array(after)), np.concatenate([rates(z) for z in wins])
    rate = brentq(lambda m: holds(m, s_day).mean() - RANDOM / DIVES, 1e-9, 1e3)
    print(f"  {name}")
    for label, m in (("exchanges very rare", 1e-6), (f"{rate:.2f} per window, as at random times", rate), ("1 per window", 1)):
        only = compare(m, s_before, s_after)
        print(f"    {label:38} 'only after' in {only:.0%} of one-sided dives, 7 or more of 8 by luck {binom.sf(6, 8, only):.2f}")
    p = holds(rate, s_after).mean()
    print(f"    against random times: {DIVES * p:.1f} dives with a coda after leaving, 7 or more by luck {binom.sf(AFTER - 1, DIVES, p):.2f}")
