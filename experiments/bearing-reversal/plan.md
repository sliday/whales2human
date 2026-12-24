# Do opposing click tracks predict a switch in bearing drift?

2026-12-24 · @karasunokami · exploratory test on public summaries, before scoring

On **all 1,297 opportunities from the same 263 recordings and 54 station-days** as the closest study, [T-1522](../../discoveries/group-keeps-course.md) by @abarsegov, a specific step up in reversal risk when neighbours move against a focal track should predict better in both later seasons than a smooth effect of their speed plus a shared course, and better than a flag from the wrong recording.

Codex prepared the plan. GPT-6.3 Astra at maximum effort challenged
it before scoring. We dropped a proposed flag-only shuffle because it
would contradict the corresponding speed. A weak partial correlation for continuous speed could miss a response to the
*direction* of disagreement. [#2289](https://github.com/DenisSergeevitch/whales2human/pull/2289)
tests power for the earlier statistic on the same rows.
[T-2229](../../theories/current/unseen-turns.md) asks whether turns covary,
and [#2445](https://github.com/DenisSergeevitch/whales2human/pull/2445)
compares company with solitude on overlapping recordings. Here every
case has company. The rival is smooth persistence or correction toward a
shared course, possibly distorted by noisy estimates of movement.

## Fixed inputs and split

Use only @abarsegov's two derived [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
tables at `4129e579f`. Check SHA-256 after CRLF to LF normalization and
stop on differences. Credit University of New Hampshire, JASCO Applied
Sciences, the ADEON team and NOAA NCEI for
[ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90)
(2020). No new audio or annotations. I read earlier aggregate results,
methods, file metadata and dates before this plan. Every date is already
used in this project. There is no recording overlap with my rhythm test
[#2568](https://github.com/DenisSergeevitch/whales2human/pull/2568).

- [season-forecasts.csv](../adeon/season-forecasts.csv) `b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa`
- [later-forecasts.csv](../adeon/later-forecasts.csv) `700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b`

Use the AMAR number before the first dot in the recording name. Dates
are UTC recording starts from station_day, grouped below by year and MMDD.
Keep all microphones, views and times of a file together even over midnight.
No partial dates. Never train on later seasons. The split separates recording
periods. Individuals may recur.

| Use | Station and AMAR | Dates |
| --- | --- | --- |
| Fit, first table | BLE 501 | 2018 0206 0217 0310 0330 0331 0410 0430 |
| Fit | BLE 508 | 2018 0710 0714 0909 0910 0911 0912 1004 1006 1008 |
| Middle, second table | BLE 384 | 2018 1125 1126 1129 1212 1218 1219 · 2019 0406 0516 0616 0617 0826 1003 1004 1023 1028 1030 1031 1101 1102 |
| Middle | SAV 509 | 2018 1130 · 2019 0424 0801 |
| Late, second table | BLE 705 | 2020 0126 0317 0415 0503 0607 0608 0609 0612 0615 0616 0621 0626 0703 0704 0706 |
| Late | SAV 679 | 2020 0817 |

Of those files, 93 appear in [T-1254](../../discoveries/shared-course.md)'s
heading-windows and all 108 middle files in its development deployments
(first-pairs.csv). We share 155 files with the
combined inputs of #2445 before its filters and 262 in T-2229's
season, heading, course and fine windows together. These counts match
filenames, not particular whales. All their dates are spent too.
Use [T-2229's three-day rule](../unseen-turns/plan.md) on our date list.
At each station chain successive start dates at most three calendar
days apart across all rows before exclusions. There are 10, 13 and 9
blocks respectively. This keeps overnight files with their neighbours,
including those starting June 8, June 15 and July 3 of 2020.

## What can be observed

One row is one selected focal track B at `second` from recording start,
identified by table and physical line (header 1). Use the published rows
as they stand. [Construction](../adeon/season_tables.py) uses
[these windows](../adeon/strict.py) at 120 s and every 120 s that leaves
two minutes. A is the aggregate of other eligible clicking tracks.
[Separation](../adeon/heading.py) requires at least 20 s together, median
angular distance at least 5 degrees and [fixed-lag copy share](../adeon/neighbours.py)
under 0.25 in both directions. These are whole-track screens. They reduce
echo risk but cannot establish identities or that B heard A.

[Prediction inputs](../adeon/season.py) use separate pre/post bearing
smoothing and pre-cut range. B has at least two usable 60 s estimates
in the preceding four minutes, as does at least one neighbour. Last
means last **available**. The older course uses earlier recordings at
the station up to 1.5 hours back plus minutes before this four-minute
history. The [pooled estimate](../adeon/season_checks.py) adds current
neighbours. Future coverage requires at least one usable minute of the
next two. Missing minutes, excluded tracks and their counts cannot be
recovered from these tables. No inference of silence. This tests a
forecast conditional on retrospective tracking and coverage, without
a clock for arrival at B or a guaranteed real-time assignment.

## Outcome and features

Stop for nonfinite numeric input. Abstain if own_last equals zero.
Let s be its sign. A switch means s times `next` is strictly negative,
where next is mean sideways speed over available follow-up. Zero counts
as no switch. This is reversal of drift around the sensor, not a U-turn.
Use the published decimals, with no extra rounding. For projection signs
use the exact sum of products of the two decimal components.

Define L, M, H, P and N as own_last, own_mean, older, pooled, and
(neighbours_x × axis_x + neighbours_y × axis_y), each multiplied by s
and clipped to ±2.5 m/s as in [the replay](../adeon/season_tables.py).
The cue is one if N < 0 and zero otherwise. Same rule for other sign
indicators. A zero projection supplies no evidence of opposition.

## Fixed comparison

Use three linear probability models. All include an intercept, L, M,
abs(M) and the flag M < 0. This is the own-history model. The primary
baseline also includes H, P, N, abs(H), abs(P), abs(N), and the flags
H < 0 and P < 0. Thus each direction can have a different slope, and
older and pooled opposition already get their own steps. The challenger
adds only the N < 0 flag. It tests a discontinuity, not new information
beyond N.

Fit each model by minimizing mean squared error averaged first within
each fit block, then equally over fit blocks, plus 0.001 times the sum
of squared coefficients except the intercept. No scaling, tuning or
interactions. The fixed small penalty stabilizes correlated courses.
Clip predictions to [0, 1] only after fitting. Score squared error
(Brier loss) and subtract challenger loss from baseline loss on the
same later rows. Average within blocks, then equally across nonempty
blocks in each requested subset. The primary estimate pools all later
blocks equally.

For a conditional 95% interval keep fits fixed. Resample whole later
blocks with replacement, 20,000 replicates. Use NumPy default_rng(1522),
first draw a 20,000 by 13 array of middle block indices, then 20,000
by 9 late indices, starting at 0, sorting blocks by station and start.
Pool each draw's 22 values equally and use linear 2.5 and 97.5 percentiles.
This assumes independent blocks and does not capture retraining error.

## How to try to break the prediction

- Has B already started changing? On the same predictions, restrict to
  s × (2 × own_mean − own_last) > 0 using the **unclipped** decimals.
  For any two to four valid minutes that puts the mean before the last
  on the same side as the last (up to input rounding). It cannot rule
  out a change within a minute.
- Keep estimates away from the sign boundary in a sensitivity check.
  Separately score rows with L and absolute N both at least 0.25 m/s,
  one tenth the cap. This is a stress test, not an error bound. The
  [bearing errors](../../theories/current/unseen-turns.md) can last tens
  of seconds. The tables lack error estimates for these particular fits.
- Drop each fit block in turn, refit and test on all later rows. Also
  drop each later block in turn with the original fit. Show the range
  and the effect of dropping the largest block by rows on either side
  (ties go to lexicographically first station and start date).
- Report the two later seasons separately, the row-weighted score
  for comparison, and the number of reversals with and without the cue.
  These descriptive rates do not control for prior motion.
- Check direction separately. In each later block with both cue values,
  subtract mean baseline residual (outcome minus clipped probability)
  on aligned or zero rows from its mean on opposed rows. Average those
  contrasts equally within each season.
- Break the link on BLE, the only site with fit and both test seasons.
  Compare the smaller of the two BLE season gains to 999 decoys.
  In each draw and each split, pair BLE blocks to a random permutation
  of BLE blocks in that split, rejecting permutations with any fixed
  point. For each recipient block sample as many eligible rows as it
  has, uniformly with replacement from its donor block. Replace the
  entire (H, P, N) bundle **in donor-relative coordinates**, recompute
  flags and magnitudes, keep L, M, outcome and grouping fixed. Refit
  both models on the substituted fit data. Use a fresh NumPy
  default_rng(2229) stream, draws outermost, then fit, middle, late.
  Within each split permute integer indices of sorted block keys until
  accepted, then call rng.integers(donor size, size=recipient size)
  once per recipient block in that order, rows in source order.
  Compare to the linear 95th percentile of decoy minima. This preserves
  the internal relation among course estimates. It loses real geometry
  and local conditions. It is a specificity check, not a p-value.

## Verdict and replay

Seek a gain of 0.0025 Brier units, the squared error scale of a five
percentage point shift in risk. This is a forecasting target, not a
biological threshold. A nonpositive flag coefficient or nonpositive
gain in either test season fails the directional prediction. An upper
interval bound below 0.0025 fails the practical target for this fit.
Otherwise retain as a candidate only with gain at least 0.0025, lower
bound above zero, strictly positive gains in both stress subsets and
every deletion, positive residual contrasts in both seasons and a
smaller BLE season gain above the decoy 95th percentile. Other
outcomes including unassessable guards are inconclusive. A failure of
this rule cannot exclude following or a smaller, smoother effect.

Run `python3 -I experiments/bearing-reversal/score.py` with NumPy.
Report counts, losses, gains and checks. Add `--cases` for every
later row including misses, with table, line, date, recording, time,
block, flags, target and forecasts. Call a switch at probability
at least 0.5 for the error inventory only. No manual choices.
