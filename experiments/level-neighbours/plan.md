# When two hunting depths disagree

24 December 2026, @Shalimov04 with OpenAI Codex. Exploratory. No new encounters.

[Shared depth](../../discoveries/shared-depth.md), [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) and [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) use these same Blake Escarpment recordings and find little drift after accounting for B's motion. A selective response predicts extra movement **toward a level neighbour group when earlier recordings put the local layer on B's other side**, more than toward a moving group. A shared dive phase or an old food layer predicts no such extra step after the controls.

## What is known

Use the corrected [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) tables by @abarsegov in [this revision](https://github.com/abarsegov/whales2human/tree/2ec011d6a8edaaabfddfa76cfdc89824bb96d2ed/experiments/adeon/corrected), unchanged, starting at the CSV rows. SHA-256 of Git blobs' contents, before newline conversion:

```
dea95a93535869449cab0834752a74f495b124d1ed64f29826623042e5adeb35  vertical-forecasts.csv
6742fcb4e7ec0be430e936dee06e5a0dc9aa1897d02d2d5b5ead6689daf663b2  strict.csv
1864db1edc460b78680e812ee6a041871d66c158416ace9b6fcb970a1eb7d0e3  echo-strict.csv
```

Keep every vertical row from BLE with earlier depth. Join strict ranges one to one by recording (strip final .flac), second, B number. Demand identical day, two prior rates, B and neighbour depths. For an echo sensitivity, flag the same four measurements and recording, second and day in echo-strict, ignoring renumbered tracks. Never match on next rate. This checks agreement of published summaries, not individual echo identity.

I read the earlier results, schemas and example rows and counted eligibility without scoring next rates. 629 rows, 606 with earlier depth at BLE in 93 files. 2020 dates (MMDD) 0317 0415 0503 0607 0608 0609 0612 0615 0621 0626 0703 0704 0706. File start UTC date throughout. No divisions within a day. No claim of independence from other work or between nearby days.

## Clock and unit

- One B track at second t of the AMAR705 recording. A is the **mean** over accepted neighbours, possibly several animals moving in opposite directions. From the same 16 kHz array, direct clicks and surface returns. [Extraction](https://github.com/abarsegov/whales2human/blob/2ec011d6a8edaaabfddfa76cfdc89824bb96d2ed/experiments/adeon/depth_checks.py) uses at least 30 earlier clicks to estimate range before t−6 s, fixed at t thereafter. Previous and last rates are slopes in [t−126,t−66) and [t−66,t−6) s. Depth is at the latter midpoint. Positive is down. Predict B's slope in [t+6,t+120). No interpolation into blank windows. L is mean of available file means at the same site with start times strictly earlier by at most 90 minutes.
- Upstream selection requires at least 12 echo pairs spanning 60% of each fitted window, range estimate at most 3500 m, at least ten retained points during robust fits and absolute slope below 2.5 m/s. Track separation requires at least 20 s overlap, median angle at least 5° and both fixed-lag copy fractions below 25%. One recorder, no inter-tag drift. A 12 s gap exceeds two direct 3.5 km legs at 1500 m/s, but smoothed echo timing, masking, range error, assignment using entire tracks and availability of B's future are unresolved. Complete cases only. Missing follow-up by class cannot be reconstructed. This is a test on published tracks, not real-time recognition or evidence of hearing.

## Frozen comparison

1. From the rounded columns let D be B depth, A neighbour depth, L earlier depth in metres. Evaluate where (A−D)(L−D) < 0. Primary group has absolute mean neighbour rate ≤0.20 m/s (≤12 m in a minute), 65 forecasts over 11 dates. Moving comparison has >0.20 (88). No other cutoffs. Direction s is the sign of A−D.
2. Fit on **all** eligible rows at least two calendar days away from the test date, including agreement rows. Ordinary ridge with an intercept. Centre and divide columns by training population SD (use 1 at zero), centre the response. Minimize mean squared error over training rows plus 0.05 times the sum of squared slopes. No tuning. F0 uses B last and previous rates, square of last rate, D, D², L, B range in km, its square and t. F1 adds A, mean neighbour rate, level indicator, neighbour range in km and its square. These absorb simple attraction, phase and distance effects.
3. On the primary cases predict F1 + s × 0.10 m/s (about 11 m over the target). Compare squared error against F1 and F0. Compare the opposite step, and the same step on moving cases. Average rows within date then dates equally. Primary gain is F1 error minus adjusted error. Report a descriptive 95% percentile interval from 20,000 resamples of the sorted date gains with replacement, NumPy default_rng(64), linear quantiles, fixed fits. Refit after omitting each eligible date in turn.
4. For a lead check report s times (last minus previous B rate) and s times (next minus last). Report primary gain when B was not already moving toward A (s times last ≤0), when the echo summaries match, and when a different B row in this file and second has exactly A's depth and rate. That last check selects on another track's follow-up. These checks reuse predictions. No inference of one sender from the mean.
5. **Keep as a lead only** if the lower interval exceeds zero, the adjusted forecast beats F0, gain stays positive after every date omission and in all three subsets, and exceeds the moving gain on dates with both groups (paired date mean). Missing comparison (any empty required subset) or fewer than eight primary dates means unresolved. Otherwise retire this step. No independent confirmation or alpha spent. As a scale check add s × 0.10 m/s to primary outcomes only, hold fitted predictions fixed and report gain. No other candidate size gets a vote.
