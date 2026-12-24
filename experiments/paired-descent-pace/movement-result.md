# The beat and movement forecasts failed

23 December 2026, revised 24 December · @Waland2 with OpenAI Codex · [T-2126](../../theories/failed/paired-descent-pace.md) · [#2126](https://github.com/DenisSergeevitch/whales2human/pull/2126) · [Replay](../README.md#paired-descent-pace)

**Adding A's click spacing raised error from 69.65 to 70.51 m on the original dives. Adding A's change in descent raised it from 72.68 to 76.11 m on the extra dives.** We retired both rules. The apparent gain from A's hunting depth is [not separated from the usual local depth](#could-the-usual-local-depth-do-as-well). On the original Dominica dives, a regional average did slightly better. Both animals could also follow a changing food layer.

## What was known at the decision

The [original forecast](plan.md) predicted B's depth at search clicks 10–20 minutes into a dive, using information through minute three. B was already descending. The apparent 7.7% improvement from adding A (75.50 to 69.65 m) bundled two terms. The [follow-up plan](https://github.com/Waland2/whales2human/blob/53ada5732e0a68a19d5bfe9b8c3ae4d8a6b13166/experiments/paired-descent-pace/movement-plan.md) separated them before testing six more dates. [Code before the score](https://github.com/Waland2/whales2human/commit/7564f96e67cd7b77fb45a1a9daf7449fc832b23d).

- **O** uses B's previous hunting depth and changes in its own early descent and click spacing.
- **H** shifts O by one quarter of the gap from B's previous hunting depth to A's most recently available hunting depth. That depth can come from A's current hunt if A started far enough ahead.
- **F** adds one eighth of A's change in projected depth at the end of minute three, the movement under test. **Beat** adds 5 m to F per 100 ms increase in A's search interval since its preceding opening.

| Prediction | Original, 61 dives on 8 dates | Extra, 33 dives on 5 dates |
| --- | ---: | ---: |
| Repeat B's last depth | 80.72 | 79.70 |
| O, B's own forecast | 75.50 | 82.48 |
| O adjusted toward B's own recent mean | 77.50 | 79.70 |
| O plus A's movement alone | 74.11 | 85.99 |
| H, add A's hunting depth to O | 71.65 | **72.68** |
| F, add A's movement to H | **69.65** | 76.11 |
| F plus beat | 70.51 | 74.10 |

Mean absolute errors in metres, each date weighted equally. All are fixed rules. We had seen the original results. The extra dates were outside T-2126, with other project uses including [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003). These are exploratory checks. No new recordings.

**Decision.** The planned movement test had enough targets and dates. It lost 3.43 m on the extra dates. Retire it. The failed beat adjustment did recover 2.01 m there (17 better, 16 worse). It still left 1.42 m more error than H. Its original loss did not repeat.

The two extra-set entries of 79.70 m coincide only after rounding. Repeating B gave 79.704487 m and adjusting O toward B's recent mean gave 79.700255 m.

## Could the usual local depth do as well?

**24 December 2026 · post hoc.** Following [review](https://github.com/DenisSergeevitch/whales2human/pull/2126#pullrequestreview-6488432421), replace A's depth with L, the mean on **other dates in the same region**. Use R = O + (L − B's preceding depth)/4. B's activity, selection of dives and equal weight per test date stay fixed. No part of the target date contributes to L. Other dates can come later, so this comparison uses hindsight. A still affects eligibility.

The version matching the maintainer's numbers pools all qualifying openings with a usable minute 10–20 depth on the named tags in both sets. Count each once, including dives with no forecast or a copy veto. There are 116 such depths on nine Dominica dates and 66 on three Azores dates **before** withholding each test date. These counts describe recordings, not independent animals.

| Region and set | Dives / test dates | B alone (O) | Regional mean (R) | Regional median | A's depth (H) | R − H after deleting one date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica, original | 20 / 5 | 80.76 | 76.15 | 80.48 | 76.79 | −2.30 to +1.55 |
| Dominica, extra | 13 / 3 | 92.13 | 83.08 | 81.49 | 81.57 | −0.88 to +3.30 |
| Azores, original | 41 / 3 | 66.74 | 65.32 | 65.37 | 63.08 | −3.89 to +22.40 |
| US Atlantic, extra | 3 / 1 | 79.35 | 101.48 | 98.25 | 68.41 | No second comparison |
| Mediterranean, extra | 17 / 1 | 56.68 | — | — | 50.29 | No other date |

Errors in metres, lower is better. Positive R − H favors the companion. Delete each regional date from both reference and test pools, then rebuild L for every remaining test date. **In each multi-date group, leaving out a single date can reverse the ranking.** In the Azores, dropping 2021 leaves R at 52.13 m and H at 56.02 m. For 25 July 2003 the only reference is three usable depths on 16 July, a disputed-clock pair with zero scored forecasts. That is a weak regional proxy. Neither 2003 region has a second **scored** date. No estimate from elsewhere fills these gaps.

**The choice of reference matters.** The [first calculation](region-plan.md) used only other scored dives within each set. The [expanded pool](region-plan.md#reconciling-the-reference-pool) above followed the mismatch with review. The first definition gave R = 71.06, 90.22 and 65.33 m in the first three rows. The corresponding R − H deletion ranges were −14.58 to −0.26, +4.36 to +11.36 and −3.13 to +22.01 m. With all qualifying openings but keeping the two sets separate, R was 79.48, 87.88 and 65.32 m. The broader mean recovers about 86% of the extra Dominica improvement, the first definition only 18%. Neither fraction measures a biological effect.

Using **only earlier dates** in the broader pool leaves R vs H at 69.38 vs 76.79 m (20 original Dominica dives), 55.95 vs 56.40 m (10 extra) and 81.46 vs 76.86 m (32 Azores). For scored dives within set those comparisons are 72.67 vs 82.26 (15), 64.65 vs 56.40 (10) and 80.16 vs 76.86 (32). [The regional comparison](region.py) also prints all date scores, the medians, both pools and the alternative quarter-step from O itself. A separate [source reconstruction](check_movement.py) agrees on the two main definitions.

## How many different observations?

- The [S19A](../../SOURCES.md#s19a-retagged-deployment) Name and Unit fields link 061b with 106a/b through unit A, across sets. Unit J appears on both 114 and 100, with SOPH on 114a and 100b. TBB links 119 and 091, FORK links 078 and 090. These dates cannot establish transfer to new families. Excluding those linked dates as well as the target date gives broader Dominica means of 75.98 and 82.46 m error. Unrecorded links remain possible.
- Of 61 original and 49 extra contributions of A's depth to scored predictions, 48 and 39 reuse a tag and opening that also supplies B's previous depth elsewhere. On 10 April 2015 the two forecasts exchange the same earlier depths. One saves 8.85 m and the other loses exactly as much. Only four extra dates contribute a nonzero depth gain.
- Three dives on 16 April 2014 supply 18.50 of the 49.01 m sum of extra date gains. Two on 2 March 2015 supply 15.94 of 30.82 m originally. The Mediterranean contributes 17/33 extra dives but only one fifth of the weight. A date is the unit of averaging. Even dates can be related.

## What happened when the clues disagreed?

On 16 April 2014, A's depth suggested moving B's forecast 28.06 m shallower. Its movement suggested adding 21.31 m back. The simpler prediction was already 724.92 m, against a recorded 415.98 m. Moving deeper made that miss worse. This was the fifth opening on 106a and the third on 106b. On 25 July 2003 the third opening on 206a went the other way. The depth adjustment said shallower, but the deeper movement correction from 206c's second opening saved 3.25 m.

| Opposing signs | Dives | Dates | Target on movement side of H | Movement helped | H → F error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 25 | 8 | 16 | 14 | 74.19 → 72.46 |
| Extra | 18 | 4 | 7 | 5 | 82.95 → 88.92 |

A move can overshoot. On the extra dates it increased error on **each of the four dates with conflicts**. Selecting disagreements gives away the side of the move to anyone who knows the other cue ([T-1692](../../theories/failed/depth-disagreement.md)). Across all dives, always going against the depth adjustment by the same magnitude gave 72.79 and 76.46 m. The real movement did better than this control but lost to omitting movement on the extra dates.

## Every deployment date

The first nine dates in the [original plan](plan.md#recording-audit-before-the-score) are followed by the [six extra dates](movement-plan.md#fixed-data-and-clocks). All depths and movements come from Marques and the tag teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). No mixture of train and test views of one date. Each row counts B once per opening.

| Date | Scored | O | H | F | Movement helped |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2010-08-10 | 9 | 37.41 | 35.52 | 32.15 | 5 |
| 2010-08-16 | 21 | 79.90 | 76.52 | 73.74 | 14 |
| 2014-04-29 | 5 | 58.20 | 54.91 | 58.30 | 2 |
| 2015-03-02 | 2 | 125.65 | 109.71 | 110.52 | 1 |
| 2015-03-19 | 4 | 34.20 | 32.22 | 33.78 | 1 |
| 2015-03-31 | 0 | — | — | — | — |
| 2015-04-01 | 3 | 142.62 | 138.59 | 126.77 | 3 |
| 2018-05-20 | 6 | 43.12 | 48.51 | 47.67 | 4 |
| 2021-08-03 | 11 | 82.90 | 77.20 | 74.26 | 7 |
| 2003-07-16 | 0 | — | — | — | — |
| 2003-07-25 | 3 | 79.35 | 68.41 | 67.17 | 2 |
| 2003-09-10 | 17 | 56.68 | 50.29 | 54.08 | 7 |
| 2014-04-16 | 3 | 150.41 | 131.91 | 143.10 | 0 |
| 2014-04-24 | 8 | 78.03 | 64.85 | 63.77 | 5 |
| 2015-04-10 | 2 | 47.95 | 47.95 | 52.44 | 1 |

The [original exclusions](../../theories/failed/paired-descent-pace.md#where-the-rule-failed) stand. On the extra 13 tags there were 301,814 distinct marks, 78 episodes and 72 qualifying openings. Counting both possible companions on the Mediterranean trio gave 100 directed opportunities. Exclude 16 first B openings, 25 without A in time and seven first A openings. No copy veto here. The 52 remaining directions yielded 35 predictions, 17 with two contributors. Average their adjustments before scoring. Both seventh openings on 253c and 114b lacked follow-up. Of 33 scored, 16 used two contributors. Even the most favorable assignment to both missing outcomes leaves a 3.05 m movement loss. The full range of losses is 3.05–3.78 m, and depth alone would still save 8.88–9.99 m against O.

## How fragile is each comparison?

Positive values below mean lower error. Sign flips compare whole dates with their signs reversed in every combination. They are descriptive symmetry checks on a few clusters. Grouping likely repeat wearers links the [dates in the plan](movement-plan.md#fixed-data-and-clocks).

| Check | Original depth, O → H | Extra depth, O → H | Original movement, H → F | Extra movement, H → F |
| --- | ---: | ---: | ---: | ---: |
| Gain in metres | +3.85 | +9.80 | +2.00 | −3.43 |
| Wins / losses | 33 / 28 | 23 / 10 | 37 / 24 | 15 / 18 |
| Gain without any one date | +2.13 to +5.17 | +7.63 to +12.25 | +0.60 to +2.77 | −4.60 to −1.49 |
| Equal weight per dive | +3.06 | +9.16 | +2.24 | −2.87 |
| One-sided sign fraction | 12/256 | 2/32 | 35/256 | 29/32 |
| Grouping linked dates | 9/128 | 1/16 | 3/64 | 15/16 |
| Earlier clocks | +4.39 | +10.32 | +3.26 | −0.42 |
| Later clocks | +4.76 | +12.46 | +2.26 | −5.30 |
| Admit possible copies | +4.36 | +9.80 | +2.58 | −3.43 |

**The clock tests change the sample.** Add −60 s to the second tag's stated offset on the 2010 dates and −15 s on the other original dates, then rebuild both directions. Reverse those signs for later clocks. Copy exclusions fall from 28 to five and one respectively. Earlier clocks lose two forecasts and add 25 (84 total). Later clocks lose two and add 29 (88). On the extra dates the stresses leave 30 and 31 scored targets. The +499 s alternative on 197 supplied none. Restricting to identical B openings and identical A tags, openings and history indices at all three settings gives O → H → F of 75.19 → 71.29 → 69.54 m on 56 original dives over eight dates and 68.27 → 59.91 → 60.65 m on 19 extra dives over only two dates.

**Why 84 or 87?** Both readers find two earlier-clock vetoes on 228 and three on 061. On 061 a five-mark match between the sixth openings has one gap difference of **exactly 2,000 µs**. The planned inclusive threshold excludes 061b openings 6 and 7 and 061c opening 6. Changing only ≤2 ms to <2 ms reproduces the review's 87 targets and gains of 4.35 and 2.66 m. The [independent reader](check_movement.py) prints both versions. This explains the numerical discrepancy without assuming how the other program handled the boundary. The table retains the planned 84.

When all A depths came from the current hunt, movement saved 3.35 m on 42 original dives and lost 3.68 m on 21 extra dives. When still waiting for at least one A depth it lost 1.09 m on 19 and 1.60 m on 12 respectively.

**Move the cue to the wrong hunt.** On 54 original dives, actual movement beat the preceding change, 74.22 vs 77.81 m. On 23 extra dives it lost, 102.63 vs 91.49 m. Replacing it by a future change on separate comparable subsets gave 57.47 actual vs 62.24 future on 54 original dives and 72.33 vs 69.66 on 26 extra dives. Future information never enters a scored forecast at decision time.

## Can a slowly moving layer do as well?

The [depth audit](https://github.com/Waland2/whales2human/blob/97ccd3999c40662238c9d676e2f121b788770840/experiments/paired-descent-pace/depth-audit.md) followed those scores. Hold B's forecast fixed. Replace A's latest usable depth by the one before, by the first usable hunt starting after B's target window, or by a straight line through those other two depths at B's target time. The last two comparisons use hindsight. An advantage for them weakens the argument that the latest sound was special. It cannot prove how prey moved.

| Substitute for A's latest depth | Original dives / dates | H vs substitute | Extra dives / dates | H vs substitute |
| --- | ---: | ---: | ---: | ---: |
| Earlier | 61 / 8 | 71.65 vs 75.40 | 29 / 5 | 64.95 vs 67.03 |
| Future | 54 / 8 | 60.36 vs 52.22 | 23 / 5 | 70.63 vs 59.32 |
| Smooth path | 54 / 8 | 60.36 vs 55.19 | 19 / 3 | 57.84 vs 56.15 |
| Smooth path points the other way | 16 / 7 | 40.19 vs 26.54 | 4 / 2 | 108.76 vs 90.64 |

**Which earlier hunt?** The code used the last available finite depth strictly before the hunt **supplying H**. If “earlier” means before A's selected **cue** opening instead, H's own depth can reappear. That reading gives H vs substitute of 71.65 vs 73.93 m on all 61 original dives and 72.68 vs 76.75 m on all 33 extra dives. The table keeps the first reading.

An earlier hunt lost to the latest one. But the advantage of a **future** hunt echoes [T-1369](../../theories/failed/companion-depth.md). The subsets matter. With no future comparison, H still beat O, 88.86 vs 90.87 m on seven original dives and 90.98 vs 110.22 m on ten extra dives. Only four extra dives had a smooth path pointing the other way. B and A can both respond to local conditions, and B's activity could even help predict the future A hunt.

**Pressure instead of depth at clicks.** With Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) sampled throughout each minute, O → H → F gave 90.06 → 83.75 → 82.20 m on 14 original dives across four dates and 85.20 → 73.46 → 77.13 m on nine extra dives across three dates. Mean absolute target discrepancies were 0.59 and 1.32 m. Of 35 extra predictions, 25 lacked a B file here and one lacked the release margin. No new outcomes. Only three of 52 extra directed assignments had release estimates at both ends, 11 at one end, 38 at neither. One flagged assignment was already missing its outcome. This checks sampling of the same instruments. Attachment throughout remains uncertain.

## Can the two tags establish which whale clicked?

**No.** With the copy veto relaxed, five of 89 original directed predictions had six matching marks from A's current opening. B's first mark came later in two cases and earlier in two. Both orders occurred in one. All five were excluded as planned. None of 52 extra directions qualified. Shifting the search 60 s either way gave zero. No absence of sound follows from an empty search.

In the actual depths supplying H, **one** of 52 extra directions had a candidate match, zero of 61 original and zero at either shifted time. Removing that target left a 9.67 m gain for depth alone. Three overlapping starts covered eight marks from 253b's second hunt on 10 September 2003, before 253c's second opening. The [clock audit](depth-audit.md#is-the-one-possible-shared-train-independent-of-the-clock) found that all five b/c matches used in [T-1284](../../theories/failed/sonar-on.md#the-new-clock-for-10-september-2003) touch those same marks. They provide no independent check of this train.

The forecast clock came from the other two matches, a/b and a/c. Their difference gives 1781.36 s between b and c. On this convention the eight marks on c lag b by 378–379 ms. Under the pair's own offset of 1780.98 s, even a direct path at 1,600 m/s would fall short of the vertical distance on at least one mark by 191 ms going b to c and 185 ms in reverse across the ten b/c anchor marks. Treating shared sounds as simultaneous can remove the travel time we need.

**Try both orders.** Use every corresponding pair of marks in the three anchor stretches (13, nine and ten). Allow travel from the depth-only minimum up to one second, a stress assumption. With tag a fixed and constant corrections to b and c, [two sets of clock adjustments](depth-audit.md#could-the-tags-have-been-in-the-opposite-order) satisfy every timing inequality.

| Possible order | Sources for a/b, a/c, b/c | Adjust b, ms | Adjust c, ms | Minimum required maximum adjustment, ms |
| --- | --- | ---: | ---: | ---: |
| b before c | a, a, b | +84.926 | +99.983 | 99.966 |
| c before b | a, c, c | +282.801 | −282.801 | 282.602 |

A separate linear program agrees with the interval check to the 1 ms grid. The lags also fit using unrounded source times. These are timing examples. We have no horizontal ranges, direct-path validation, clock error bounds, raw waveform checks or independent attribution. Neither solution verifies a source. Both keep every forecast assignment and the same error on 17 Mediterranean targets.

**What could be done in real time?** The end of a/b came after the candidate decision. Five of 18 Mediterranean predictions preceded the end of at least one required reference. The calculations assume a retrospective clock. Keeping only dates with printed or logged starts independent of shared sounds gave O → H → F of 58.65 → 56.02 → 52.94 m on 30 original dives and 88.94 → 78.28 → 81.62 m on 16 extra dives. Only 25 and three respectively kept the same contributing openings and depth histories under both clock stresses. The nominal clocks are uncertain too.

## Can this detect a small effect?

[@sergey-nechaev's independent review](https://github.com/DenisSergeevitch/whales2human/pull/2126#issuecomment-7994347557) reproduced the 61 original cases and found only 23% sensitivity to the proposed beat effect with three of the planned checks. We repeated the idea with [two ways to move residuals](movement-plan.md#decision-and-challenges), 10,000 draws each. The entries below are percentages clearing all three checks, a gain of 1 m, a one-sided sign fraction ≤.05 and positive gain after deleting any date.

| Cases and adjustment | Residuals within date | No link | Proposed size | Twice that size |
| --- | --- | ---: | ---: | ---: |
| Original beat | Rotate | 0.49 | 18.77 | 69.82 |
| Original beat | Shuffle | 0.19 | 21.33 | 67.70 |
| Original movement | Rotate | 0.53 | 1.84 | 29.71 |
| Original movement | Shuffle | 0.68 | 3.46 | 30.22 |
| Extra movement | Either | 0 | 0 | 0 |

These are conditional simulations. Shuffling assumes exchangeable errors and rotations retain only part of the order. Small dates offer few distinct rearrangements. With five dates the sign check requires a positive gain on every date. These simulations had no vote on retirement. A forecast can fail even with a weak real association.

**Exact simulation draws, clarified after review.** In NumPy 2.5.5 reset `default_rng(2126)` per set, correction and method. Loop through dates in order, sorting each by B tag and opening. With n dives and residuals Y minus unadjusted prediction, rotate by indexing with `(arange(n) + rng.integers(n, size=(10000, 1))) % n` or shuffle with `rng.permuted(tile(arange(n), (10000, 1)), axis=1)`. Reuse that matrix for all sizes. Add zero, one or two times the original correction to the rearranged residuals and score applying the single fixed correction. Count flipped means within 10⁻⁹ m as reaching the observed mean. The deletion check requires the sum of date gains to exceed the largest gain.

**Recount.** A second implementation read the source again. Its initial use of floating point before rounding half-microsecond ties changed a Mediterranean prediction by about 0.000000015 m. Counts and displayed errors agreed. [Exact rational rounding](https://github.com/Waland2/whales2human/commit/864cbc812) restored agreement within 1e−8 m on all predictions and substitutes. Removing all later marks preserved all 148 original and 100 extra directed decisions given the fixed clocks. Both implementations here were written by the same agent. [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2126#pullrequestreview-6482209118) and [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2126#pullrequestreview-6488432421) separately reproduced both retirements on the same recordings.
