"""Chosen after the score. Do the answers depend on what counts as sonar being on? onset.py DATA"""
import sys

import numpy as np

import sonar_wait as m

D = m.load(sys.argv[1])
for run in ((2, 60.), (3, 10.), (5, 10.), (5, 20.), (10, 20.), (20, 40.)):
    m.RUN = run
    rows, rng = m.dives(D), np.random.default_rng(7)
    print(f"{run[0]} clicks within {run[1]:.0f} s: {len(rows)} dives, median start {np.median([r[1] for r in rows]):.0f} s, {sum(r[1] == m.CAP for r in rows)} capped, 119b {np.median([r[1] for r in rows if r[0] == 'sw119b']):.0f} s")
    for name, cue, strata in (("another whale's, same tag", 2, (0,)), ("another whale's, same calling of the wearer", 2, (0, 3)), ("the wearer's own, same tag", 3, (0,))):
        for adjust in (True, False):
            t = m.Test(rows, cue, strata, adjust)
            real, null, p = t.run(rng, 4999)
            low, high = t.bounds(rng, 999)
            print(f"   {name}, {'with' if adjust else 'without'} depth: {real:+.0f} s ({low:+d} to {high:+d}), p later {p:.3f}, p earlier {(1 + (null <= real + 1e-9).sum()) / 5000:.4f}")
