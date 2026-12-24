# Does it matter *when* the other track clicks at that pace?

2026-12-24 · @karasunokami with OpenAI Codex · exploratory audit under
[T02](../../theories/current/shared-rhythm.md).

The closest result is [T-2560 C](https://github.com/DenisSergeevitch/whales2human/pull/2560)
on the **same** Gulf Canyon 2018 remaining files and Canyon and Slope
2019–20 deployments, where a cue specific to that moment should beat the same
neighbour values moved to other moments of the very same focal track,
whereas a pace shared throughout a hunt can predict well on either clock.

## What is already known

I saw the reported 527 moments on 149 tracks and 19 start dates, coefficient
+0.30 and 7.5% reduction in squared error, the checks including earlier
non-overlapping tracks, and the separate ten-minute result. I inspected
the code, input schemas, hashes and dates. No score on shifted clocks yet.
[The crowd analysis](https://github.com/DenisSergeevitch/whales2human/pull/2564)
uses these tracks too. [#1812](../../theories/failed/gulf-receiver.md)
covers the Canyon array on 9 July 2018 and S6 overlaps the season. Treat all
those views as used, including adjacent files, uncertain repeats, development
hours and any reannotation. No new encounter or reservation. The [request
register](https://github.com/DenisSergeevitch/whales2human/issues/1062)
through comment 8024061371 supplies no independent identity for these tracks.

## Dates in scope

All dates below are UTC days touched by the listed tracks with the
30-second edges included. Group before exclusions. The replay will
identify which groups actually have qualifying moments. Generate the
full per-file inventory locally with `--inventory`.

* canyon2019
  * 2019-09 days 18, 23, 29
  * 2019-10 days 12, 20
  * 2019-11 days 04, 07, 11, 17, 21, 24
  * 2019-12 days 04, 06, 08, 09, 13, 14, 15, 16, 20, 27, 30
  * 2020-01 days 11, 12, 13, 14, 15, 16, 17, 18, 19, 22, 24, 26, 28, 29, 31
* rest2018
  * 2018-05 days 23, 25, 26, 27, 28
  * 2018-06 days 10, 13, 14, 25, 26, 27, 28, 29, 30
  * 2018-07 days 01, 02, 03, 04, 05, 06, 07, 09, 10, 11, 12, 13, 15, 17, 25, 26, 27, 28, 29, 30, 31
  * 2018-08 days 02, 08, 12, 19, 23, 24
  * 2018-09 days 17, 18, 19, 20, 21, 22, 24, 25, 27, 30
  * 2018-10 days 12, 20
* slope2019
  * 2019-09 days 17, 18
  * 2019-11 days 07, 17, 18, 19, 20, 21
  * 2020-01 days 01, 02, 06, 10, 13, 15, 16, 25, 26
  * 2020-02 days 11

## Rebuild the published comparison

Use only the nine [tables](https://github.com/abarsegov/whales2human/tree/eb6b4831ed45f482086746ffdf2897fdafa0053a/experiments/gulf-pace)
at eb6b4831ed45f482086746ffdf2897fdafa0053a, hashes in inputs.sha256.
These are @abarsegov's derived observations of [S1812G](../../SOURCES.md#s1812g-gulf-receivers).
Start at the first data row. Copy the following rules from that revision's
tracks.py constants, pace.py Gulf and more.py SITES. No waveform processing.

* In rest2018, canyon2019 and slope2019 separately use whales (local row
  index from zero), minutes and pairs. Times in seconds UTC as printed,
  no offsets or drift adjustment. Keep minute rows with interval >0.2 s.
  Pace means natural log interval, larger is slower. Require ≥8 retained
  rows per track. Pair both ways if seconds ≥300, apart ≥0.04 in sine of
  elevation, repeats ≤0.20 and twin ≤0.25 or twin missing (NaN). These
  are whole-track separation and echo checks. Require same file.
* B is the focal track. From B.first + 240 through B.last − 900 inclusive
  every 120 s, take T as the decision time. All means use centers in
  half-open windows. Each centered minute uses [center−30, center+30)
  on a 30 s grid, so the last historical minute ends by T.
  Use B's mean over [T−240,T), its mean over all centers before T,
  and (T−B.first)/1800. A is the unweighted mean of companion tracks'
  own means in [T−240,T). Require ≥5 centers per history mean and ≥1
  qualifying companion. Target B's mean over [T+780,T+1020), ≥4 centers.
  Count missing targets separately. Insufficient coverage never means silence.
* Fit least squares with intercept on B's three predictors, then add A.
  Weight each moment by 1/(scored moments for B), so each B weighs one.
  For the historical replay only, subtract the deployment mean of eligible
  track medians (≥8 rows, including unpaired) from each log pace variable,
  divide by the population SD of those centered medians pooled over the
  three tables, and hold out each UTC date of B.first in turn. Report the
  pooled full-fit A slope too. Require reproduction of the counts and the
  two numbers above at printed precision or resolve discrepancies first.

## Test a timing requirement

Use exactly the same rows. For the main test use log seconds without site
centering or scaling, and leave out whole connected blocks. Join all UTC
dates touched by any track in the same deployment-file (including first−30
and last+30 seconds), joining transitively and keeping all arrays of each
date together. No hold-out data in the regression fit. This is still
conditional on retrospectively built tracks and eligibility. Track linking
uses pace, requires a long run and permits gaps up to six minutes. Neither
direct paths, hearing, stable identities, clock accuracy nor independent
physical movement are established. Missing direct peaks or a swap could
make a second series misleading.

Order each B's scored moments by time. Keep the trained regression, B,
targets and dates fixed. Average the augmented model's **loss** over all
cyclic offsets of A within B including zero. This equals averaging every
available A value at each moment. It keeps the distribution on that track,
not necessarily the companion roster. Spacing may be irregular. Later
values enter this diagnostic only. A single moment contributes unchanged.
Also report only tracks with ≥2 moments and all nonzero offsets there.
No exchangeability claim and no shuffle p-value.

For weighted squared error sums H (history), L (aligned), R (all offsets),
report total gain 100(H−L)/H, gain left 100(H−R)/H and alignment advantage
D = 100(R−L)/H, in points of baseline error. Give the decomposition on the
original folds as well. For any scored subset retain the trained coefficients
and reweight B uniformly within that subset. Use unregularized minimum-norm
fits. Define a reversal as a case in which one of the aligned and
offset-average losses beats history and the other loses. Rank by absolute
weighted difference between those losses, resolving ties by table name,
B index and time in ascending order. Audit by block, including wins, losses, and the
largest reversal by weighted loss, with table locators. Compare B's recent
mean alone as persistence.

**Prediction before scoring.** The right clock will save ≥3.75 points
(half the previously reported 7.5, a test of a large timing contribution,
not a threshold for biology). Below this the point prediction fails.
Resample held-out block loss totals with replacement, same number of blocks,
10,000 draws in one NumPy default_rng(2560).integers call in chronological
block order. Use linear 2.5 and 97.5 percentiles, conditional on the fits.
Refit the full leave-block-out procedure after dropping each block in turn.
Support a large contribution only if D and both lower bounds (percentile
and deletion minimum) reach 3.75, the aligned model beats history and
the past-only comparison below favours the current cue. Rule it out for
this diagnostic if both upper bounds fall below 3.75. Otherwise unresolved.
Require ≥10 scored blocks for an interval verdict. The intervals ignore
animal reuse across blocks and training variation.

**Try to break the interpretation.** Compare aligned and older A on the
same rows with exactly the same contributing roster. Require that at T−360
the B and A history conditions hold on the same grid (no follow-up condition
there) and the complete sets of contributing companions agree. Those
four-minute windows have no shared sound. Substitute only A from T−360 in
the same trained model. Score this subset with equal weight per represented
B, also show an unchanged roster subset of all shifts by rotating within
(B, exact companion set) groups of size ≥2. Keep original fitted models.
For an echo sensitivity rebuild the main analysis requiring a finite twin
≤0.18 instead of the original twin rule (as in T-2560's stricter check).
Test history invariance to hiding centers ≥T and inserting one at T with
track and pair membership fixed. Report the limits of this test.

Run `python3 -I experiments/gulf-clock/audit.py DATA` on the checked
tables. Emit group counts, missing follow-up, error comparisons, block
breakdown and locator-level misses with `--cases`. Rebuild the main statistic
independently. Seek new synchronized, independently identified tracks
before interpreting any timing advantage as a response.

## Additional falsifier · 2026-12-24, before scoring

GPT-6.3 Astra at maximum effort pointed out that a displaced predictor
can hurt simply through lost recency or a bad fit. To check for a peak
at the proposed time, use the six-minute earlier subset above and require
the identical nonempty A roster also at T+360, with the usual five-center
rule on [T+120,T+360). Keep B history at T. Fit **separate** history,
earlier, current and later models from scratch on just this common subset
with equal track weights and the main block splits. The later A is a
diagnostic, never an available forecast. Require current to beat all three
by weighted squared error, also after removing any one block and refitting,
before calling an advantage specific to this moment. Require ≥3 blocks for
this deletion check. Keep the primary verdict on D separate. In particular,
3.75 is half the old reported gain, not necessarily half the new gain.
