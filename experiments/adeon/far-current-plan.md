# Plan: could a current alone give the common course at Hatteras?

Written 2026-12-23, 02:24 UTC, after the [score of 2017-2018](far-first-test.txt) (+0.56, 71 of 77 pairs at HAT) and before any current at HAT, JAX or VAC was read. Owner @abarsegov, with a Claude Code agent. No vote on the frozen test.

## Why

HAT stands in 296 m of water at the edge of the Gulf Stream. A current that carries all whales gives them a common drift. [`far.py`](far.py) counts directions only, so a weak common drift can still give a high score. At BLE the [same question](current-plan.md) was asked with distances.

## Data

HYCOM + NCODA GOFS 3.1 reanalysis, as in `current.py`: 1,607 moments from 1994 to 2015, every fifth day, nearest cell that is deep enough. It ends before our recordings. It tells how strong the water usually is there, not what it did on the day.

## Test

1. The real pairs of the test keep their bearings, their day and the error of each drift.
2. Every whale gets a velocity of its own, random in direction, plus the current. All whales of a station-day get the same current: one moment of the model from the same or a neighbouring month, turned by one random angle per recorder.
3. Own speed of a whale: 1.0 m/s, and 0.7 and 1.4 m/s as the outer cases. Distance: one random value per whale from 0.5 to 4 km. Depth: 50, 150 or 250 m, the same for all.
4. Drift = sideways velocity / distance, plus its error, cut at 3 errors, scored by the same formula. 2,000 draws.

**Current ruled out at HAT** if 99% of the draws at 1.0 m/s stay below +0.28, half of the score, at all three depths. **Current stays the main rival** if 5% or more of the draws reach +0.56 at any of the three depths. Anything between is inconclusive.
Also shown, without a verdict: the outer speeds, the days of a season taken from one year of the model, currents doubled, and the same for the pairs of VAC in 2018-2019 and 2019-2020.

## Outcome, 23 December 2026

**Inconclusive.** At 1.0 m/s the draws reach +0.56 in 4.2% at 50 m, in 0.1% at 150 m and 250 m. 99% of them stay below +0.67, +0.45 and +0.45, so the current is not ruled out. [All output](far-current.txt).

Added after this result: the same draws with one whale of every pair taken from another day. The current of the model keeps one direction on most days, so it carries strangers alike as well. The whales score +0.65 above strangers, and at most 0.3% of the draws do.

**Withdrawn, noted on 24 December 2026.** The paragraph above argues that a current would carry strangers alike as well, and gives the 0.3%. The model has one value a day, no tides and ends in 2015, so it knows nothing of a current that lasts some hours. The argument does not hold. The verdict stays: inconclusive, the current is not ruled out. The [page](../../discoveries/shared-course-hatteras.md#tried-to-break-it) withdrew it already.
