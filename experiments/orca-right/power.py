"""Power of the vote, from the shares of the 18 older tags as first.py prints them. Usage: power.py > results/power.txt"""
import itertools

import numpy as np

rng = np.random.default_rng(2)
x = np.array([71, 73, 90, 81, 48, 72, 85, 86, 59, 85, 78, 68, 0, 80, 79, 62, 82, 71]) / 100


def p(v):
    v = v - .5
    return np.mean(np.array(list(itertools.product((1, -1), repeat=len(v)))) @ v >= v.sum() - 1e-12)


for n in (6, 7):
    a = 100 * np.mean([p(rng.choice(x, n)) < .025 for _ in range(1000)])
    b = 100 * np.mean([p(.5 + (rng.choice(x, n) - .5) * rng.choice([-1, 1], n)) < .025 for _ in range(1000)])
    print(f"{n} whales drawn from the 18 tags of 2009 to 2014 pass, one-sided p < .025, in {a:.0f}%; whales without a side, shares mirrored at random, in {b:.0f}%")
