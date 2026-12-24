# Acoustic surprise and the next recorded start · exploratory plan

@danissimov, 2026-12-21. Prior knowledge: T-189 (identity label and return),
T02/failed latest gap, T-156, T-39 and other published results. Saw
CSV formats, tag/date, role/ID and recording counts and one example row
per file. No scores for this test. All dates public and previously used.

## Primary prediction

At A's third marked click, a less expected second gap given the first
predicts a shorter wait for B's next marked start. A is a local non-focal
role, B the wearer. This is a timing forecast conditional on a recorded
return in (0.10, 5] s, never a response probability or proof of hearing.
Shared tempo and annotation density could explain both. No motion here.

S19A retagged data, one tag/date. Development 106a 114b 119a 061b 078a
085a 090a. Hold out each whole date and any other dates with the same
wearer. Evaluate once more using development fits only on 091a 097a
100b 103a 115b 133a 134a (also omit same wearer from training). Includes
the six spent dates, no model selection on them. Use S01 as a separate
recount on overlapping recordings, never extra observations.

Within REC only. Two opening gaps each 15–600 ms. Exclude another
row's click within 2 ms of A's first three visible by click three,
and earlier near-copies of both gaps within 2 ms starting within 1 s.
Require at least one earlier clean triple for this role completed before
A starts. Require B's preceding start within 10 s of A onset, no B mark
during A's opening. Take first eligible forecast per prior B start,
never replace after checking outcome. Exclude ties, no marked start in
window, too early a return or disputed B (either history used or target:
equal length and all intervals within 2 ms on another wearer tag same
date, >=2 clicks, retrospective QC). Report source row misses, exclusions
and sensitivity at >300 ms and with S01 role concordance.

Bins separated at 50, 80, 110, 150, 200, 270, 370 ms. For earlier
same-role openings in this REC, estimate marginal second-bin probability
with 1/2 pseudocount per bin. Given current first bin, add four draws
from this marginal to past counts matching the first bin. Surprise is
negative log2 probability of observed second bin. Compare acoustic log
loss to marginal. This is a local annotation model, not an individual
whale's lifetime expectation.

## Validation

Ridge on ln seconds, training-only population z-scores, unpenalized
intercept, sum of squared residuals + 10 times squared slopes.
Clip forecasts to the scoring interval. Compare B pace (last onset,
last interval and missing flag, recent activity), then add A timing
(raw log gaps, log ratio magnitude, duration, recent counts and history
depth), then marginal surprise and first-bin support, then conditional
surprise alone. Primary gain = date-mean squared log error of marginal
model minus full. Also show absolute errors in seconds. Challenge by
rotating conditional scores within REC and role over every nonzero
shift with fitted model fixed. Compare only movable rows. Refit without
largest development date. Report date-deletion ranges, no iid call tests.

Seek >=2% MSE reduction vs marginal in BOTH panels, lower than pace
and raw, negative full-training slope, positive on a majority of dates,
better than rotations, and positive after largest-date removal. Require
lower acoustic log loss than marginal. Fewer than 30 scored or fewer
than 3 dates per panel or <10 movable rows makes that panel inconclusive.
A nonpositive gain or wrong slope on adequate support fails the proposed
rule. Otherwise mixed checks are inconclusive. Keep initial numbers.
Tests will include frozen-prefix leakage, sham and planted effects.
Commands: python3 -I experiments/test_surprise.py and
python3 -I experiments/surprise.py INPUT_DIR --cases OUT.csv
