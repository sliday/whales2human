# Does a previous dive's buzz fraction forecast early buzzing on the next dive?

23 December 2026 · @SeiOkami with OpenAI Codex · exploratory on reused records

## Question and rival

On the first completed minute whose mean depth reaches 100 m after a
shallower interval, forecast the number of minutes with a marked buzz
in the next ten. Does the fraction of marked minutes in the previous
complete deep excursion lower error when added to recent depth, effort
and buzzes and the geometry and effort of the previous excursion?
The expected direction is a larger marked fraction followed by more
marked minutes. The rival is persistence of the animal's movement,
effort, time between dives and recent hunting activity. Local prey,
habitat and individual differences may remain. The sound annotations
refer to the wearer and the target is that same wearer's activity.
There is no cue assigned to a second animal. The archive marks buzzes,
which index attempts, and supplies no catch outcome.

[#1917](https://github.com/DenisSergeevitch/whales2human/pull/1917) is the
closest previous-dive memory question. Its target is the twenty-minute
stay measure. The distinguishing observation here is whether marks in a
previous dive predict **new marked minutes in the first ten bins after a
pressure-defined entry**, after fitting the measured effort and geometry
of both dives available at that boundary. This test makes no requirement
that the current excursion lasts twenty minutes.
[#1492](https://github.com/DenisSergeevitch/whales2human/pull/1492) uses
marks in the first twenty minutes of the current hunt to predict time
remaining in that hunt.
[#1643](https://github.com/DenisSergeevitch/whales2human/pull/1643) predicts
the interval to descend again and discussed the wearer's own previous
feeding; [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)
asks if a hunting neighbour improves movement forecasts. The S23 comparisons
[#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945),
[#2056](https://github.com/DenisSergeevitch/whales2human/pull/2056),
[#2058](https://github.com/DenisSergeevitch/whales2human/pull/2058) and
[#2063](https://github.com/DenisSergeevitch/whales2human/pull/2063) examine
active-sound bout termination, onset transition, inferred-state reconstruction,
and onset phase selection, respectively.

## Source and minute clock

Use the [S23 Norway sonar states](../SOURCES.md#s23-norway-sonar-states)
release of Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller
(2016), [article](https://doi.org/10.1890/15-0040),
[Dryad](https://doi.org/10.5061/dryad.241m4),
[Zenodo copy](https://zenodo.org/records/5014421), CC0. The filename is
`spermwhale_sonar_state_series.csv`. Verify SHA-256
`a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`
before parsing. Use `tagid`, `sfromtot`, `experiment`, `depth`, `ODBA`
and binary `buzz`. Treat the study's inferred state and its confidence as
unavailable. Baseline is the archive's literal `Baseline` label.

Sort within tag by elapsed seconds since attachment. Abort on a missing
or nonfinite elapsed clock, duplicate timestamp within tag or unknown tag.
An adjacent step within 0.05 s inclusive of 60 s is contiguous. No joins to
other sources or interpolation across gaps. Define decision time by the
boundary between minute bins i and i+1, after bin i has completed. The
elapsed field orders these bins and checks coverage. At that boundary a
per-bin depth, ODBA or buzz annotation for bin i is already complete.
The archive cannot locate the decision within a minute or provide
online buzz annotations. The earliest target bin is i+1.

## Eligibility and coverage

1. A deep row has finite `depth` ≥100 m and a shallow row has finite
   `depth` <100 m. A deep excursion is a maximal contiguous run of
   deep rows, regardless of experiment label; gaps and invalid depth
   break runs. Enumerate a candidate at each Baseline deep bin i preceded
   by a contiguous shallow bin i−1, with one candidate per entry.
2. Let p through q be the closest earlier deep run in that tag. Require
   at least ten bins p…q, an observed shallow predecessor p−1, and
   2–89 shallow rows between q and i (equivalently 3 ≤ i−q ≤ 90).
   p−1 through i must have finite pressure-depth, have adjacent clock
   steps as above, and carry the Baseline label. Require at least five
   completed rows ending at i and require i−4 ≥ p−1. Otherwise abstain.
3. For the shared feature set require finite ODBA in p…q and i−4…i and
   valid 0/1 buzz flags in p…q and i−4…i. If any input is missing,
   exclude this forecast from both models. The target is the sum of the
   0/1 flags in i+1…i+10. Require all ten rows present at adjacent
   minute steps from i, all marked Baseline, and all ten flags valid.
   With absent follow-up, record censoring and do not score either
   model. Future depth and movement play no role in selection or scoring.
   Follow-up can include ascent or shallow minutes. Following the
   Baseline mask over the full horizon conditions the scored sample on
   continued verified observation and the study schedule.
4. Report counts per tag and group for the candidate entries, failures
   of prior geometry or history coverage, failed covariate checks,
   failed outcome coverage and retained forecasts, assigning the
   first applicable exclusion in that order. A failed data validation
   must be identified separately from an empirical failure. Retain
   a private replay table with candidate tag, sorted zero-based row,
   exclusion or outcome, predictions, and both errors. Publish only
   permitted aggregate results and original analysis code.

The pre-plan pressure and clock inventory expected 65 opportunities
before covariate validation, across eight tags. It used no buzz values or
new outcome scores. The inventory groups each tag by year and ordinal
deployment day encoded in the archive ID. Treat neighbouring sw10_149a
and sw10_150a as one group to guard a common trip across the calendar
boundary. Assess grouping for possible shared whales or trip histories
by a stricter leave-one-year-out analysis. The primary split is fixed:

| Group | Tags | Pressure and clock inventory |
| --- | --- | ---: |
| 2005-196 | sw05_196a | 14 |
| 2005-199 | sw05_199a/b/c | 0 |
| 2008-152 | sw08_152a | 1 |
| 2009-141 | sw09_141a | 0 |
| 2009-142 | sw09_142a | 1 |
| 2009-153 | sw09_153a | 7 |
| 2009-160 | sw09_160a | 2 |
| 2010-147 | sw10_147a | 14 |
| 2010-149/150 | sw10_149a, sw10_150a | 26 |

sw05_199a/b/c are same-encounter views also used by S95T, S148M and
S101B and have no Baseline bins in S23. All S23 tags are treated as spent
for inference, including #89, #95, #106, #181, #199, #372, #449, #1417
and the S23 comparisons above. The split separates model fitting from
scoring within this archive. No group is reserved as fresh evidence.

## Fit, comparison and decision

Use the following rival inputs, in order:

- latest depth at i and signed depth difference depth(i) − depth(i−2);
- arithmetic mean ODBA and sum of marked flags over i−4…i;
- number of bins, maximum depth and arithmetic mean ODBA over p…q;
- number of shallow rows between q and i.

The augmented model appends the mean of binary `buzz` over p…q.
Within each fold fit both models on all other nonempty groups. Weight
each group equally in training by giving each of its events weight
1 divided by that group's number of events, so weight sums to the
number of training groups. Standardize each input using the weighted
training mean and population standard deviation. Map a zero-variance
training column to zero for both train and test. Minimize the weighted
sum of squared errors plus 1 times the sum of squared standardized
slopes. The intercept is free. Predictor selection, lambda and
weights are fixed, with no tuning. Clip the predicted count to
[0, 10]. Use unrounded predictions for scores.

Take the mean absolute error (MAE, in minutes with a mark) within
group, then average groups equally. Report each model's MAE, their
paired difference (rival minus augmented), the relative difference
as 100 times the paired difference divided by the rival MAE, each
group's contribution and the added slope in each fold. If the rival
MAE is zero, no positive gain is possible and the relative figure is
undefined. List how many absolute errors increase, decrease or tie
under augmentation, treating paired absolute errors differing by at
most 1e−9 as tied. Also report mean absolute error from the weighted
training-target mean on the same folds, as a descriptive check.

Use a paired bootstrap of the nonempty primary groups, resampling
the existing group error differences with replacement, with a sample
size equal to the number of groups. Use 10,000 draws from Python
`random.Random(20261223)`, selecting indices with `randrange` in sorted
group order, and the mean difference per draw. Use the sorted draws
at zero-based indices 249 and 9749 for the nominal 95% interval.
The bootstrap treats the fitted fold predictions as fixed and is a
descriptive uncertainty check over this small archive. For influence
remove each primary group in turn and recompute every remaining
fold, including the fits, transformations and equal group weights.
Repeat the full split with deployment year as the group, reporting
that equal-year gain separately.

The support floor is 50 scored entries across five primary groups
and at least two distinct observed targets. A positive exploratory
candidate requires a relative MAE saving of at least 5%, a bootstrap
lower limit above zero, positive gain in every group-deletion
refit and in the leave-year-out check, and positive added slopes
on a strict majority of primary folds. If support is short, call the
comparison inconclusive. At adequate support a nonpositive primary
gain fails this fixed forecast. A positive gain that misses any other
gate does not support promotion and leaves a smaller benefit unresolved.
No result from this archive alone establishes an effect of buzzing on
future activity.

## Reproduction and independent check

Run from the repository root with CPython 3.11 using the standard library
only, one thread. Verify the source hash in both programs.

```sh
python -I -X utf8 experiments/prior-dive-buzz/score.py /path/to/spermwhale_sonar_state_series.csv
python -I -X utf8 experiments/prior-dive-buzz/check.py /path/to/spermwhale_sonar_state_series.csv
```

Independently reconstruct forecast eligibility from the input minutes,
then check predictions with a distinct ridge calculation. Require exact
scored-row, group and target agreement and agreement within 1e−9 for
predictions and paired scores. Review the two known tag-clock gaps,
a manually traced eligible forecast and a censored forecast if present.
Keep the original plan as the first commit and record any implementation
deviations with their effects.
