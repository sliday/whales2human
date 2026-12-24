# After five seconds with no marked coda

@Nafarion with OpenAI Codex · T02 · 2026-12-23


## What was known

This is an **archive of an exploratory analysis**, prepared for review after local scoring on 23 December 2026. It reconstructs the earlier decisions and the subsequent diagnostics. The recordings have been studied before. The dates below are spent, including the ones used for a chronological check. Only the [alternate-recorder transfer](next-plan.md) has a separate prospective plan here.

The local plan at 08:46 UTC asked whether recent overlap predicts a return of **both** role classes. Missing interval fields were resolved at 08:47. The support count at 08:49 already showed too few days. The first results at 08:50 included the failure of the overlap prediction. The comparison with another tag and the isolation of pressure features followed at 08:54. The shallow-water warning rule followed at 08:57, after seeing movement scores. The [stricter wear check](audit-notes.md) came after finding the examples. The archive retains the negative primary comparison alongside these diagnostics. Do not read the results as a blind discovery.

[Two edges of a gap](../../theories/failed/quiet-clock.md) compared timing around gaps with subsequent starts. [Who calls next](../../theories/current/shared-pause.md) found an association between the pause and the role at the next marked start, strongest below 2.5 seconds. [Unanswered](../../theories/failed/unanswered.md) and [closing word](../../theories/failed/closing-word.md) asked about one role falling silent. Here the landmark requires a longer common break, at a point when a next mark is still unknown. The strongest alternatives are varying activity, ongoing movement, and a change in the chance of a mark reaching the table. [#1487](../../theories/current/deaf-surface.md) and [#1653](../listing-share/README.md) showed that tags often disagree near the surface. We check that possibility **inside the forecast windows**.

## Sample and clock

Use the [input versions in the replay](README.md#replay). A case belongs to the date of its recording. Follow [#1846](../ordered-motion/plan.md) with one main tag per date.

| Split | Date and tag |
|---|---|
| Early | 2014-04-16 106a, 2014-04-24 114b, 2014-04-29 119a, 2015-03-02 061b, 2015-03-19 078a, 2015-03-26 085a, 2015-03-31 090a |
| Later | 2015-04-01 091a, 2015-04-07 097a, 2015-04-10 100b, 2016-04-12 103a, 2016-04-24 115b, 2016-05-12 133a, 2016-05-13 134a |

1. Use all S19A starts on a tag in deployment seconds. Omit 133b, which lacks focal labels. Read Date as day-month-year (מרץ means March). Round TsTo and Duration separately to the nearest microsecond, ties to even. End equals start plus duration. Require positive duration, at least two clicks and agreement of Focal=1 with Whale=1. Pool all other labels. Sort by start, end and CSV line with header as line 1. Never infer that the same other whale returns. Tag clock and pressure clock are assumed shared. There is no correction for propagation or claim about what a whale could hear.
2. As in [#1317](../unanswered-plan.md), regard a jump of more than one in consecutive Bout numbers as a hole between those starts, endpoints open. Stop on decreasing numbers. Flag calls with missing or nonpositive intervals among the first nClicks−1, including calls with more than 41 clicks. Among complete wearer calls on different tags of one date flag both if counts agree and every corresponding ICI differs by at most 2 ms. Use the decimal ICI fields. These screens can reject genuinely distinct calls. Retain flagged starts and ends when finding gaps.
3. Consider each distinct end e once. At t=e+5 seconds require **no** call with start ≤t and end >e. In [e−30,e] require at least one start from each role class. The targets are starts in (t,t+20]. Primary Y is one if both classes reappear. Diagnostic A is one if any call is listed. A zero records a property of the table.
4. Drop a case if [e−30,t+20] touches a hole, is outside the S1639B closed wear interval, reaches the last S429C click on that tag or goes beyond it, or lacks valid S06 pressure. Require finite native samples from floor(fs × left) to ceil(fs × right) inclusive, no jump >5 m between consecutive samples, no crossing or touching 6432 s on 091a or 16346 s on 078c. Exclude spans touching a flagged call, including equality. These are retrospective quality gates. S429C supplies only a late recording witness. The [091a clock skip](../../theories/current/coda-clock.md) can require subtracting 11.23 s from late search clicks. This changes no included main window because the final click is far enough away.
5. A coda at t is taken to be known by its marked onset. In practice these are offline annotations. Features are constructed from the supplied past. The eligibility checks involving future coverage, other views and disputed calls do not enter the fit. No claim of real-time availability from raw audio.

## Forecasts

All times below are in seconds and all depths are pressure-derived metres. Call duration is the rounded input above. A median averages the two middle values when needed.

- T uses the count in [e−30,e], count in [e−10,e], ages at e of the oldest and second newest starts in the long window, median duration and median click count there, latest duration and latest count. Latest means latest start by the stated ordering.
- M uses depth d at t, d minus depths 5 and 30 seconds earlier, and the indicator d <2. Sample each by flooring time times the tag's native 10 or 12.5 Hz rate. R is a single indicator that min(d, d+4(d−depth at t−5)) <2. It includes cases already shallow.
- C is T plus M. H adds the last role (wearer 1, other 0) and, separately for wearer and other, the two counts, age of latest start, latest duration and latest count. q is one if a pair of calls of different classes starting within [e−30,e] overlap for at least 100 ms. Measure intersection of the two closed start-to-end spans. Model J adds a correction for q to H.
- Leave one date out. Remove training rows within one calendar day of the test date and those with a matching known wearer (IDN on wearer rows, 9999 unknown). Do not use names in the models. In the chronological check fit only on early dates and test only on later ones with the same exclusions. Each date receives equal total weight, split equally over rows, then scale training weights to mean one. Use the date mean of test losses, averaging rows within each date.
- K predicts (weighted sum of labels + 0.5)/(training row count + 1). For every other base model fit logistic regression minimizing the weighted sum of natural log losses plus 2.5 times the sum of squared slopes. The intercept is unpenalized. Standardize each column including binary ones with training weighted population mean and SD. Replace SD below 1e−8 by one. Use K on constant training labels. To fit J freeze H's fitted logits and add β times q minus its training weighted mean, i.e. β(q−mean). Fit only β by the same weighted objective plus 2.5β². Do not divide q by its SD.
- For Y compare K, C, H, J. The primary gain is log loss H minus J. Expect at least 0.01 nat saved, positive β in every fold, J beating K and C, positive gain in chronological transfer and after deleting any test date or known wearer, and gain beating at least 976 of 999 rotations. A strong test requires at least six dates each with varying cue and outcome and ten disjoint opportunities, and no date above 40% of the sample. Failure of support limits interpretation regardless of the score. For A compare K, T, R and M. K minus M is a **post hoc** diagnostic. Also show Brier scores.
- For a rotation use numpy default_rng(1268), draws outermost, tags in alphabetical order within a draw. In time order inside each tag roll the cue by a uniform integer from zero through n−1 inclusive. Refit the offset for Y. For A roll the four M columns together and refit M. Count gains lower by more than 1e−10. These disruptions may break activity or depth structure. They are stress tests, without an exchangeability claim.
- For descriptive uncertainty draw the date gains with replacement in chronological order, same number of dates, 9,999 draws with default_rng(1268). Report the .025 and .975 quantiles. Delete individual test dates and known wearer groups from the scored predictions without refitting. Shared training sets, overlapping windows and adjacent days limit inference. Refit after removing the largest date, taking earliest disjoint windows per tag (at least 55 seconds between retained issues), and restricting the entire span to pressure ≥2 m, each separately. Also refit within the stricter attachment limits in [the audit](audit-notes.md).

## Other receiver check

The other recorder is used to check coverage only. As in [#1487](../moved-first/plan-deaf.md), ignore written tag-on differences. For each main and other marked tag on one date, take all pairs of complete calls of the same count whose **every** interval differs by strictly less than 2 ms. Include any roles. In order of main start then other start, form lags main minus other. Pick the lag with the most lags less than 0.5 s away, itself included, ties first pair. Require at least five and take their median. This is the offset to add to the other tag.

For each main forecast remove calibration pairs if either main time or offset-adjusted other time is within 55 s of t inclusive. Refit with the same rule. Abstain if the fit fails or the offset changes by >0.5 s. Require the whole 55 s in bounds on both recorders with valid pressure as above, rounding other bounds outward to whole microseconds. Omit spans on 091a touching [6402,6462] or on 078c reaching 16316. Do not require a mark on the other recorder to enter the comparison. Count unique main opportunities with a second-recorder onset in (t+1,t+19] during an empty main outcome, and separately in (t−4,t−1] during the gap. Repeat with offsets shifted ±1 s, holding eligibility fixed. Row identifiers refer to CSV lines.

For the exceptions refit on earlier anchors only, both starts strictly before t−55 on the provisional common clock. Check the inner (t+2,t+18] interval. Count distinct main starts in [t−35,t−5] matching within 0.5 s of the gap-excluded offset as local support. Compare main pressure at the alternate onset projected by that offset (nearest microsecond, ties even) and the other pressure at the original time. See the [audit](audit-notes.md) for a separate earlier-only calculation. A stable fitted lag cannot distinguish caller identity, copied intervals, hearing or the cause of missing annotations.

## 2026-12-23 · Review check on date weights

[The reviewer](https://github.com/DenisSergeevitch/whales2human/pull/2044#pullrequestreview-6477992535)
noted seven dates with at most three windows. The held-date scores
are known. On the original main panel keep training weights, folds,
models and exclusions unchanged. Score each held window once.
Report both mean daily log loss and pooled log loss per window.
Compare constant K against pressure M for any listing and history H
against H plus overlap J for both roles, including the other baselines.
Use baseline minus extended loss throughout. Repeat the original 999
rotations with both evaluation weights. Check the pooled gains when
dropping each date from scoring without refitting. Also remove the
largest date from training and scoring and refit, then do the same
for all dates with at most three windows. Keep training dates equally
weighted in every fit. Check the four main losses under both weights
with another optimiser. A reversal would qualify the direction of
the small gain. No alternative weighting rescues a failed original
criterion. These exploratory checks reuse all original dates.

### Follow-up after the pooled scores

The pooled overlap contrast changed sign after removing small dates
and refitting. To distinguish sensitivity of the fits from the choice
of test cases, hold the original predictions fixed and score just the
same seven larger dates. Compare this to the restricted refit. Rebuild
the 14 date counts from the independent sweep because the main run
gave 15 rather than 16 cases on the seven small dates. No tuning.

### Count correction after both reconstructions

The above references to seven small dates carried over the reviewer's
count in error. The rule of at most three windows selects **six**
dates with 15 windows, leaving **eight** dates with 168 windows.
Both implementations used the numerical rule throughout.
