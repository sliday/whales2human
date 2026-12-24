# Does the forecast work outside the windows where both tags keep clicking?

24 December 2026 · @karasunokami with OpenAI Codex · exploratory audit of earlier A → next B, original marks throughout.

Our closest result, [T-2458](https://github.com/DenisSergeevitch/whales2human/pull/2458), gained 0.497% predicting B's next click-gap spread from A's past on the same **eight dates below**. The test of [T-2458](https://github.com/DenisSergeevitch/whales2human/pull/2458) on those eight shared dates is whether **the same fits** still save error on omitted opportunities where B's next spread is measurable without requiring later clicks from A.

That number was a diagnostic in a [measurement study](https://github.com/Shalimov04/whales2human/blob/0fbd01bf1964f70814785c624b383fd6446a31ec/experiments/paired-deletions-plan.md). It did not claim prospective eligibility. We test the sample restriction, distinct from [T-2446](https://github.com/DenisSergeevitch/whales2human/pull/2446)'s screened target, simultaneous comparisons and work on how deletions change target values. The rival is that windows with enough later, well separated marks on both tags select unusually predictable bouts. Selection could also hide useful information. Different errors cannot identify why the samples differ.

## Reused views

Read LOG, SOURCES, open work including #2454, #2446 and #2458, and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) through comment 8024061371. Known results include #2458's 6,218 common histories and 5,000 forward rows, and the published scores. Before this plan I checked only the data file's digest. No new scores inspected or dates reserved.

[Marques et al., S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), original field and annotation teams including DSWP and 3S. Supplement f35af43, Related Files, clall.txt SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Local analysis only. Skip header. Whitespace fields 2–4 are elapsed seconds, tag (strip quotes) and depth (NA missing). First input row per tag and time wins. Sort by time. Double precision.

Use [T-429](next_click.py) clocks exactly as [T-2458](https://github.com/Shalimov04/whales2human/blob/0fbd01bf1964f70814785c624b383fd6446a31ec/experiments/paired_deletions.py). Add seconds to the right tag. Restrict 078c before alignment for its [clock jump](../theories/failed/next-click.md). Include only these ten pairs, both directions. For the replay hold out each deployment date in turn including midnight continuations, every view and all March 19 pairs together. No partial dates added. Other products such as S01/S06/S19A in Dominica, S04 in May and S160W in Norway cannot supply independent views here. Individuals may recur.

| Deployment | Left | Right | Add (s) | 078c elapsed seconds |
| --- | --- | --- | ---: | --- |
| 2014-04-29 | sw14_119a | sw14_119b | 1870.17 | |
| 2015-03-02 | sw15_061b | sw15_061c | 3833.84 | |
| 2015-03-19 | sw15_078a | sw15_078b | 1224.22 | |
| 2015-03-19 | sw15_078a | sw15_078c | 2466.84 | <16346.25 |
| 2015-03-19 | sw15_078c | sw15_078d | 586.55 | >16346.25 |
| 2015-03-31 | sw15_090a | sw15_090b | 1449.72 | |
| 2015-04-01 | sw15_091a | sw15_091b | 2011.47 | |
| 2018-05-20 | sw18_140a | sw18_140b | 2093.46 | |
| 2019-08-29 | sw19_241a | sw19_241b | 4230.11 | |
| 2021-08-03 | sw21_215a | sw21_215b | 13570.05 | |

## Who gets a forecast?

1. Reconstruct #2458. Flag each original mark within 0.15 s inclusive of any original mark on the opposite tag, symmetrically. The grid origin is the later of the two first unflagged times. On its grid the old analysis requires at least ten unflagged marks per tag overall, with floor((earlier last unflagged time − origin)/30) full bins and only consecutive pairs of full bins.
2. For our expanded grid retain this origin and take all nonnegative integers k. For t = origin + 30k + 30, use [t−30,t) for the histories, release at t+0.15 and evaluate B on [t+0.15,t+30). Use consecutive grid edges formed directly from the origin. Stop when no further two valid histories are possible. Include terminal opportunities even if A has no later mark. No marks after release decide historical features. Recheck the past flags on a prefix, excluding release itself, and test insertion exactly at release.
3. A window needs ≥8 marks and finite depth on all marks used. Compute successive gaps inside it. Require ≥6 gaps from 0.25 through 2.50 s inclusive. Use **original** marks and gaps for every predictor and target. For eligibility comparisons only, repeat with unflagged marks, once permitting gaps across flagged marks and once requiring original neighbours. “All three” means passing each of these tests. Use log seconds (natural), linearly interpolated quantiles at (n−1)p. Width is the 75th minus 25th percentile. B's next width is the outcome.
4. Keep opportunities where A and B both pass all three history tests. Missing original B outcome means no score. Split the rest into retained (old grid, both future windows pass all three), restored by relaxing future A alone (old grid, B passes all three but A fails), and remaining restored (B fails a screened test or outside the old grid). Pool both restored strata for the primary comparison. Give counts, missed forecasts and errors by date. There is no inference of silence or of coverage after the last mark.

## Score and attempt to break it

* First reproduce 5,000 retained rows and +0.497% within 0.001 percentage point (eight date folds). Resolve any discrepancy before interpreting. For **all further fits** combine 31 March and 1 April 2015 in training, scoring and omissions because they may be one encounter ([T-1804](social-brake-plan.md)). Seven groups. A and B denote tag series, never certified individuals.
* Fit on retained rows of the other groups. Baseline is B's past width, median log gap, median mark depth and (last depth − first depth)/(last time − first time). Add just A's past width. Standardize features with training mean and population SD (use 1 if ≤1e−12). Minimize summed squared errors plus summed squared slopes, free intercept. Score **unchanged fits** on retained, each restored stratum, pooled restored and all scorable common histories. Average squared errors within held group, then equally over groups present. Gain = 100 × (1 − augmented MSE/baseline MSE). Show both errors, counts, dates helped and largest win and loss with pair, direction and zero-based k. Delete each group and refit from scratch. Report the range, not a population interval.
* Primary prediction: on pooled restored opportunities gain ≥0.25% (roughly half the published diagnostic), positive on ≥5 of 7 groups and after every single omission. Require all seven represented with ≥10 restored rows per group, otherwise inconclusive. With support, retire that transport rule if any condition fails. A failure is not proof that selection caused the earlier score.
* Practical challenge: train and test on all pairs with just the two **original** past windows valid and B's original target measurable, including histories rejected by the screened tests. Use the same origin and expanded grid. Run the original comparison, then strengthen the baseline with B's mark count, number of qualifying gaps and seconds from last mark to t, and A's same three quantities, median log gap, median depth and vertical speed. Only A's width is withheld. As a timing control rotate A's width forward by floor(n/2) positions within each directed pair's k-ordered **original history** rows before excluding missing targets, wrapping around. Refit that control. It disrupts timing but can also change the link to A's other features. Require the richer gain to be positive and exceed the rotated gain to call it a useful candidate. No secondary score rescues the primary rule.
* Stress the primary comparison by adding −2 then +2 s to the right clock, rebuilding grids and memberships as in #2458. Report changed counts and gains, since these are not fixed cases. Also omit March 19 and Norway via the group deletions. No clock stress certifies direction. Inspect history-only computations independently and recount from original timestamps with a separate implementation.

[T-568](../theories/failed/search-jitter.md) used another ten-second measure. Here even original marks may include shared detections, echoes or other animals. No waveforms, direct paths, sampling or filter delays, independent attachment checks, drift bounds or reliable arrival times at B are supplied by this table. The 0.15 s delay protects computation, not sound propagation. We abstain from **all** identified-listener and causal claims. The activity could already be in progress. A decisive follow-up needs independent synchronized pairs, source labels, continuous motion, prey context and documented coverage, scoring without future A.

Run `python3 -I experiments/next_rhythm_selection.py PATH_TO_CLALL` with NumPy. Credit @lazarevtill for the original table and clocks, Shane Gero and DSWP, Azores and Norwegian 3S field teams. The two 241 series in the table are missing from the supplement's tag list. No separate data licence found. Publish only the method and derived summaries.

## 24 December 2026 · Timing check added after scoring

The restored gain was +0.821% on 1,136 rows. Both two-second clock stresses reversed it on **different** rows. On all 7,802 the simple comparison gave +0.060% and the richer one −0.015%. Changing several things at once leaves the timing question open.

Freeze the original seven-group fits trained on retained windows, including the learned scales. Within each of restored and all common histories, keep only test rows with original A width also measurable on **both** [t−32,t−2) and [t−60,t−30) using the same eight-mark, depth and gap rules above. Include earlier marks before the grid origin if available on the specified segment. Keep B's predictors, target, original membership and predictions from B alone fixed. Substitute each earlier A width for A's current width at prediction only. Compare the three gains on identical rows. An advantage specific to the latest 30 s should beat the nonoverlapping previous 30 s and survive a 2 s retreat in the sense of retaining a positive gain. The 2 s retreat shares 28 s of data with the original. Do not read it as independent. These substitutions test the fitted rule, not the best possible older forecast.

Also compare the simple and richer incremental gains on exactly the restored and all common rows using the same retained training sample for each model. Report omission ranges and counts. These are diagnostic contrasts after seeing the result. They cannot change the primary decision or the all-history challenge.
