# T-428 · Do other whales' codas at the surface predict how deep the listener dives next?

Owner @Takexito · [#428](https://github.com/DenisSergeevitch/whales2human/pull/428) · Parent [T01 dive intentions](dive-intention.md) · [Frozen plan](../../experiments/dive-depth-plan.md) · [Scorer](../../experiments/dive_depth.py) · [Independent check](../../experiments/dive_depth_check.py)

**Status: inconclusive. Fully exploratory:** the feasibility listing showed every dive's depth beside its coda counts before the plan was frozen, so no recording here is an unseen test. Seven development dives came after annotated codas from other whales, and they went 47.7 m deeper on average than the listener's own history predicted. Adding the cue still made the held-out forecast worse (MSE +74 m²; earlier version, before 114a was pinned: 43.9 m and +103 m²). Only 4 of the 7 dives were deeper than forecast, and 5 of the 7 came from one whale on one date. **The sign of the effect is not identified.** The two development dives removed by the target-window duplicate block are one synchronized paired dive (090a and 090b, 2015-03-31). Re-admitting that one event turns the cue-dive residual to **−20.79 m** on 9 cue dives, with the cue coefficient positive in 1 of 7 folds. Under the plan's own rule that reading is **refuted** ([post hoc check](#post-hoc-the-paired-target-blocked-dive)). The question remains open. These recordings are too thin to answer it.

**Note of 24 December 2026 by @sergey-nechaev, [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032).** The depth records of S06 hold sensor faults. With [the faults mended](../../experiments/fault-audit/README.md#the-verdict-that-changes), one more dive of 114a is scored, without a cue. G1 then reads +44.24 m² instead of −74.22, and the program prints "supported". One dive decides this, so the status above stays. Both scores also count 8 dives that ended because the tag came off, 15 to 41 minutes after the whale went down. The frozen rule leaves out a dive that the record does not finish. Without them the cue coefficient is positive in 1 of 7 folds, not 7, and the program prints "refuted", with the faults mended or not ([#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403)). *Added in [#2556](https://github.com/DenisSergeevitch/whales2human/pull/2556):* one of the 8 decides that as well, the last dive of 061b, which the tag left after 18 minutes at 433 m. With only this one kept, the program prints "inconclusive", or "supported" with the faults mended ([#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417)). These records settle the sign neither way.

## The question

A tagged sperm whale is at the surface between foraging dives. Other whales' codas are annotated on its tag. When it next descends past 100 m, does the number of those codas predict that this dive will go **deeper** than its own previous dive, its surface time, its descent speed and its own calling predict? A dive is a large, slow, easily measured decision. If surface codas coordinate a group's foraging departure, the depth a listener commits to could be where that shows.

- **Cue:** `log(1 + n)`, where n counts the non-wearer (`Focal` = 0) codas whose end lies in the current surface interval, at or before the 100 m crossing t0. Codas still running at t0 do not count.
- **Recipient and outcome:** the tag wearer and the maximum depth of the dive it is starting ([S06](../../SOURCES.md#s06-depth-and-posture) pressure).
- **Baseline:** previous dive maximum and duration, surface minutes, descent speed over the 30 s before t0 (floor indexes, samples at or before t0 only), and the wearer's own coda count in the same interval.
- **Score:** a ridge linear regression (λ = 1, standardized on the training folds), scored by leaving one of the seven development dates out. The gain is the drop in held-out MSE when the cue is added. The direction is fixed in advance: deeper.

The plan was committed before the scorer existed. It is **exploratory**. All recordings have been analysed before, and a feasibility listing (described in the plan) showed every dive's maximum depth beside its surface coda counts before the plan was frozen.

**Note of 24 December 2026, [#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417), by @Danikanik.** Eight of the 67 development dives, none after a coda, are cut short: the tag came off the whale during them ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). Without them the frozen rule reads "refuted" (gain −338 m², cue coefficient above zero in 1 of 7 folds). **One dive decides this.** The last dive of 061b was recorded only down to 480 m when its tag came off after 18 minutes, so its depth here is a lower limit. Taking out that dive alone gives "refuted", keeping only it "inconclusive" (recount by @siriusfreak and [ours](../../experiments/floating-audit/one-dive.txt)). So the direction in the status line rested on one unfinished dive, and the cue is not identified, as this page says. The paired dive of 090b, put back in the check above, is unfinished too. The status is left to the owner.

## Who qualified

All 23 tags had an S06 sensor file, giving 165 candidate descents past 100 m. Two files were added to the pinned set after review. Both additions are post hoc, and both apply the frozen rules unchanged.

- **114a** (2014-04-24, a development date), `sw14_114aprh10.mat`, SHA-256 `f01720a1…6d51`. An earlier version of this page said "Tag 114a has no sensor file." That was wrong. The file is part of S06 v2, and sw114a has wearer (`Focal` = 1) rows on 2014-04-24. It was left out only because the file was never pinned. It adds 6 candidates: 4 retained development dives (none with a cue), 1 sensor glitch and 1 with no previous dive.
- **103a** (2016-04-12, a spent later date). It adds 7 candidates and 5 retained dives on a later date. It does not enter the development cohort.

Earlier versions: with 103a but without 114a, 22 tags, 159 candidates, 10 sensor glitches, 14 with no previous dive and 100 retained. Without either file, 21 tags, 152 candidates, 5 at record start, 9 sensor glitches and 95 retained.

| Reason | Dives |
| --- | ---: |
| tag without wearer label (133b) | 10 |
| starts at record start | 6 |
| sensor glitch (non-finite, a jump of more than 10 m per sample, or deeper than 2,000 m) | 11 |
| dive incomplete | 1 |
| no previous dive | 15 |
| coda end unknown (a row in the interval with more than 40 clicks or a zero stored gap) | 4 |
| duplicate in history | 10 |
| duplicate in target | 4 |
| **retained** | **104** |
| total | 165 |

**Cross-view duplicates.** 457 S19A rows are flagged: a wearer coda with the same click count and every gap within 2 ms on another tag of the same date, flagged on both tags. The flags removed **14 dives**: 10 whose surface interval contained a flagged row and 4 with a flagged row during the dive. The second check looks past t0. The maintainer's duplicate rule requires it, and a sensitivity run without it is reported below.

Most coda-rich surface intervals were lost for structural reasons. `--details` lists all 28 excluded dives whose interval holds annotated non-wearer codas. Eleven are the first interval after tagging, which has no previous dive (for example 078a with 112 codas, 085a with 126, 119a with 36). Four contain a row whose end the frozen rule cannot compute (061b with 149 and 21, 085a with 57, 106b with 33). One row has 54 clicks (S19A line 396). The others have a zero among their first n − 1 stored gaps (lines 110, 465, 555, 1802 and 3368). A post hoc check of these ends is [below](#post-hoc-recovered-coda-ends). Ten are on the 2015-03-31 and 2015-04-01 paired tags and are blocked as duplicates. Three have sensor glitches. The checks for sensor glitches and incomplete dives also read samples after t0. They decide whether the outcome can be measured, not which dives get a cue.

| Development date | Retained dives | After ≥ 1 annotated non-wearer coda | Median depth, cue dives | Median depth, others | Tags |
| --- | ---: | ---: | ---: | ---: | --- |
| 2014-04-16 | 11 | 0 | – | 597 m | 106a, 106b |
| 2014-04-24 | 10 | 1 | 873 m | 675 m | 114a, 114b |
| 2014-04-29 | 15 | 0 | – | 861 m | 119a, 119b |
| 2015-03-02 | 6 | 5 | 776 m | 480 m | 061b |
| 2015-03-19 | 16 | 0 | – | 780 m | 078a, 078b, 078c |
| 2015-03-26 | 5 | 1 | 816 m | 804 m | 085a |
| 2015-03-31 | 4 | 0 | – | 911 m | 090a, 090b |

The later, spent dates add 37 dives (2015-04-01, 2015-04-07, 2015-04-10, 2016-04-12, 2016-05-12 and 2016-05-13), and 4 of them are cue dives. Earlier version, without 103a: 32 dives on five dates, 2 cue dives. "Others" means **no annotated non-wearer coda**, not silence. The annotation may not cover those intervals.

## Result

| Gate (predicted direction: deeper) | Observed | Pass |
| --- | --- | :---: |
| G1 pooled held-out MSE gain > 0 | −74.22 m² (baseline 24,485.85, with cue 24,560.07; MAE 115.50 vs 116.11 m) | no |
| G2 cue coefficient > 0 in ≥ 5/7 folds and cue-dive residual > 0 | 7/7 folds; mean baseline residual +47.68 m on 7 cue dives (−9.01 m on 60 others) | yes |
| G3 drop 2015-03-02 from training and test, refit | +1,428.08 m² (2 cue dives left) | yes |
| G4 gain > 0 on ≥ half the test dates with cue dives | 2 of 3 | yes |

Earlier version, before 114a was pinned (63 development dives): G1 −103.20 m² (25,809.44 vs 25,912.64; MAE 117.95 vs 118.51 m), G2 7/7 folds and +43.93 m on 7 cue dives (−10.44 m on 56 others), G3 +1,438.03 m², G4 2 of 3. Every gate has the same pass or fail as before.

**What carries G3 (post hoc, after @siriusfreak's recount).** G3 passes through a *shallower* adjustment, not a deeper one. With 2015-03-02 (sw061b) dropped, the training dates hold almost no wearer codas, so 085a's 41 own codas sit 40.6 training SDs above the mean and the baseline extrapolates its dive to 1,208.1 m. The dive reached 815.5 m. Adding the cue splits that weight between the own-coda and cue terms (+5.7 each instead of +11.3 for own codas alone) and pulls the forecast to 1,069.4 m, although the cue coefficient is positive. That date's gain of +17,936.79 m² (share +1,470.23 of the pooled +1,428.08) is what makes G3 positive. The other five dates sum to −42.15 m². The mean cue-dive residual in G3 is **−156.73 m** (114b +79.2 m, 085a −392.6 m). G3 passing is therefore not evidence for a deeper dive.

**Verdict: inconclusive.** G1 failed, but the residual and coefficients point the predicted way, so the refutation rule does not apply. The date-cluster bootstrap 95% interval for the cue-minus-other residual is −1.57 to +185.58 m (earlier version −2.88 to +203.07 m). Fifty of 2,000 draws had no cue dive and were skipped.

The seven cue dives, with depth in m and the baseline forecast in brackets:

| Date | Tag | Non-wearer / own codas | Previous max | Dive max (forecast) |
| --- | --- | ---: | ---: | ---: |
| 2014-04-24 | 114b | 5 / 1 | 862 | 873 (759) |
| 2015-03-02 | 061b | 8 / 1 | 1,024 | 902 (916) |
| 2015-03-02 | 061b | 14 / 13 | 902 | 723 (909) |
| 2015-03-02 | 061b | 173 / 77 | 174 | **137** (511) |
| 2015-03-02 | 061b | 31 / 9 | 137 | 776 (427) |
| 2015-03-02 | 061b | 1 / 4 | 776 | 1,049 (781) |
| 2015-03-26 | 085a | 40 / 41 | 830 | 815 (638) |

The cue dives are the same seven as before 114a was pinned. Only the forecasts moved (earlier: 759, 915, 912, 528, 444, 785, 625).

The largest counterexample is the dive after the richest bout, 173 non-wearer codas on 061b, which reached only 137 m. The largest positive residual (+350 m; earlier version +333 m) is the next dive, which followed that 137 m dive. A return to the whale's usual foraging depth, which a baseline built on the last dive cannot anticipate, explains it as well as a response to the 31 codas does.

## Challenges (reported, not gates)

Values are with 114a pinned. The earlier version, before 114a, is in brackets.

| Check | Gain (m²) | Cue-dive residual | Reading |
| --- | ---: | ---: | --- |
| Binary cue (n ≥ 1) | −1,251.37 (−1,424.17) | +47.68 m (7) (+43.93) | worse than the count |
| Only intervals with at least one annotated coda of any role | +27,381.00 (unchanged) | +14.87 m (7) (unchanged) | only 8 development dives on 3 dates. Dropping 2015-03-02 leaves one dive per date, and that refit is degenerate (gain 0) |
| Without the target-window duplicate block | −2,112.81 (−1,996.05) | **−20.79 m (9)** (−24.91) | the two re-admitted cue dives (2015-03-31, 090a and 090b, late in their records) were shallow. They are two views of one paired dive ([below](#post-hoc-the-paired-target-blocked-dive)). The sign reverses (frozen rule: refuted) |
| Placebo: non-wearer codas after the dive | −2,169.78 (−2,340.09) | +23.33 m (10) (+17.73) | coefficients positive in 6/7 folds, as for the real cue. This is consistent with a behavioural-state explanation. It does not identify one |
| Later dates, train on all development dates (spent) | +339.84 (+356.22) | +48.75 m (4) (+51.82) | MSE 7,593.98 → 7,254.13 m² (earlier 7,633.30 → 7,277.08). Adding 103a after review is post hoc. Its two cue dives (10 other / 7 own codas, 893.97 m; 17 / 6, 814.93 m) were deeper than forecast. These are four dives on three dates, all of them spent. Without 103a: +197.48 m² on 32 dives (earlier version, before 114a: +226.22 m², −15.91 m on 2 cue dives, opposite sign) |

## Post hoc: the paired target-blocked dive

Added after [@siriusfreak](https://github.com/siriusfreak)'s independent recount on [#428](https://github.com/DenisSergeevitch/whales2human/pull/428). This is **post hoc**, not a verdict gate, and the frozen primary above is unchanged. Both programs print it.

Of the 4 dives removed by `duplicate in target`, two are on development dates, 090a (t0 = 33,660.9 s, 526.35 m) and 090b (t0 = 32,208.1 s, 409.97 m), both on 2015-03-31. They are **one synchronized paired dive**, not two events:

- The 88 duplicate pairs between the two tags give a clock offset of 1,449.71 s (median; IQR 1,449.67 to 1,449.76). After that offset the two t0 values are 3.1 s apart.
- All 5 cue codas on 090a have a counterpart on 090b that starts within 1 s after the offset (rows 2259–2263 and 2546, 2555–2558). Three of them also have the same click count and every gap within 2 ms. The other two differ by one click (2260/2555) or by more than 2 ms in a gap (2259/2546). These are the same Whale 2 codas heard on both tags.
- The flagged rows inside the dive (2266–2278 on 090a, 2561–2573 on 090b) are credited to the wearer on 090a and to a non-wearer on 090b. No row is credited to the wearer on both tags, so they are not *disputed credits* in the sense of the [experiments README](../../experiments/README.md#which-recordings-count). They enter neither the features nor the outcome. The frozen plan's step 9 blocked them anyway, and that stays primary.

| Variant (development dates) | Dives | Cue dives | G1 gain (m²) | Cue-dive residual | Cue coefficient > 0 | Plan's rule |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen primary | 67 | 7 | −74.22 | +47.68 m | 7/7 | inconclusive |
| Re-admit the paired dive, both views | 69 | 9 | −2,112.81 | **−20.79 m** | 1/7 | **refuted** |
| Re-admit the 090a view only | 68 | 8 | −846.93 | +19.58 m | 2/7 | refuted |
| Re-admit the 090b view only | 68 | 8 | −2,071.53 | −1.11 m | 1/7 | refuted |

Earlier version of the "both views" row, before 114a was pinned: −1,996.05 m² and −24.91 m. Every way of re-admitting the one event fails G1 and has the coefficient negative in most folds, so the plan's refutation rule would return **refuted**. The primary stays inconclusive because the plan froze the block. The direction of the effect therefore depends on a single paired dive that the plan excluded for a reason that does not apply to it.

## Exploratory: more codas, shallower dives?

Added after [@siriusfreak](https://github.com/siriusfreak)'s recount. **Exploratory and post hoc**, chosen after the outcome was known, and not a verdict gate. The scorer prints it.

If hearing codas pushed the listener deeper, more codas should go with deeper dives among the 7 cue dives. They do not.

- Non-wearer count against the primary baseline residual: Spearman ρ = **−0.32** (1: +268.0 m, 5: +114.1, 8: −14.4, 14: −186.4, 31: +349.6, 40: +177.1, 173: −374.2). The 173-coda bout was followed by a 137 m dive.
- The raw count `n_other` in place of `log(1 + n)` has a positive coefficient in **0 of 7** folds. Its pooled gain is +2,265.69 m², because it pulls the 173-coda dive shallower. That is the opposite of the predicted direction. G3 is −1,776.09 m².
- Counting only codas that ended in the last 1, 5 or 10 min before t0 keeps the same 5 cue dives (114b and four on 061b). Their residual is **−22.28 m**, and the gain is −2,595.41, −2,577.72 or −2,621.90 m². Every window returns `refuted` under the plan's rule. The two cue dives that drop out (085a, +177.1 m, and 061b's 1-coda dive, +268.0 m) had all their codas more than 10 min before t0.

Seven dives cannot show a dose-response in either direction. These checks do show that the positive mean residual does not come from the dives with the most codas or the latest codas.

## Exploratory: afternoon versus evening diving

Added after [@siriusfreak](https://github.com/siriusfreak)'s recount. **Exploratory and post hoc**, not a verdict gate. The baseline in the frozen plan has no time of day. The scorer takes local time as S19A `TagOnTime` + t0.

- All 7 cue dives start between **13.57 and 17.50 h**. Non-cue dives in that window lie **+49.27 m** above the baseline (n = 29), about the same as the cue dives (+47.68 m). Non-cue dives from 18 to 6 h lie **−165.82 m** below it (n = 15).
- Adding a night indicator to the baseline is not robust. Depending on where night starts (17.5, 18, 18.5, 19 or 20 h), the cue-dive residual is +3.29, −4.88, −12.20, +26.26 or +39.14 m. The three earliest cutoffs give `refuted` under the plan's rule, and the two later ones give `inconclusive`.
- The reviewer reported that the 18:00 cutoff hinged on sw061b's only non-cue dive (18.48 h). I could not reproduce that. Coding that dive as day at the 18:00 cutoff moves the residual from −4.88 to −0.66 m, not back above zero. The residual turns positive only when night starts at 19 h or later.
- The clock is uncertain. `TagOnTime` puts 090a 2,150 s after 090b, but the duplicate codas give 1,449.71 s ([above](#post-hoc-the-paired-target-blocked-dive)), a difference of about 700 s. Hours here may be off by minutes.

So the result **cannot be separated from afternoon versus evening diving**. This does not show that time of day explains it.

## Post hoc: recovered coda ends

This check was added after [@vezmenov](https://github.com/vezmenov)'s review on [#428](https://github.com/DenisSergeevitch/whales2human/pull/428). It is **post hoc**, not in the frozen plan, and not a verdict gate. The frozen rule above stays primary. Of the 14 S19A rows with an unknown end, 11 can be recovered. For those rows, the first n − 1 strictly positive values of `ICI1`–`ICI40` sum to the row's `Duration` within 1e−12 s. Rows 396 (54 clicks), 1637 and 1802 (too few positive gaps) stay unknown. Some recovered gaps are only microseconds long. This checks endpoint arithmetic, not which clicks belong to the coda.

| Variant | Development dives | Cue dives | G1 gain (m²) | Cue-dive residual | G3 without 2015-03-02 (m²) | Verdict under the gates |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen rule (primary) | 67 | 7 | −74.22 | +47.68 m | +1,428.08 | inconclusive |
| Positive gaps where their sum equals `Duration` | 69 | 9 | **+200.13** | +64.58 m | **−168.80** | inconclusive (G3 fails) |
| `TsTo + Duration` for every unknown end | 71 | 11 | −58.26 | +45.54 m | −145.39 | inconclusive (G1, G3 fail) |

Earlier version, before 114a was pinned: 63 / 65 / 67 development dives; G1 −103.20 / +192.28 / −81.21 m²; cue-dive residual +43.93 / +62.85 / +43.89 m; G3 +1,438.03 / −186.13 / −163.36 m². Under recovery G4 is now 2 of 4 test dates (earlier 3 of 4). It still passes.

Recovery admits two dives, both after coda-rich intervals. On 2014-04-16, 106b's dive at t0 = 27,642.5 s followed 33 other / 30 own codas and reached 493.23 m. On 2015-03-02, 061b's dive at t0 = 4,324.6 s followed 21 other / 24 own codas and reached 1,023.71 m. The 061b dive at 15,605.6 s stays blocked by row 396, and 085a's dive at 10,504.8 s stays blocked by row 1802. Filling every end from `Duration` adds those two dives as well (148 / 86 codas, 173.73 m, and 57 / 53 codas, 608.95 m). Under recovery, G1 turns positive and G3 turns negative. Neither variant passes every gate, so **the verdict does not change**. The pooled gain still depends on the 2015-03-02 whale.

## Independent check

[dive_depth_check.py](../../experiments/dive_depth_check.py) was written from the plan without importing the scorer. It has its own CSV reader with `Decimal` coda ends, a vectorized dive search, its own duplicate rule and a plain-Python Gaussian elimination for the same ridge objective and standardization. It reproduces all 165 dispositions and all 108 retained or target-blocked cases (earlier versions: 159 and 104 before 114a, 152 and 99 before 103a) (tag, dive, date, counts, every feature, outcome and both predictions). The `--cases` tables of the two programs are identical apart from the scorer's extra `t0` column. Its pooled gain is −74.220200 m², the same as the scorer's, and its later-date gain is +339.840465 m² (earlier version −103.202292 and +356.223835). It also recomputes the post hoc recovered-end variants with its own `Decimal` arithmetic (G1 +200.127460 and G3 −168.797857 m² on 69 dives; G1 −58.256424 and G3 −145.388774 m² on 71; earlier version +192.276957 / −186.128261 on 65 and −81.207992 / −163.359022 on 67).

## What this cannot show

- Missing annotation. The cue counts annotated codas only, and "no annotated non-wearer coda" does not mean the listener heard nothing.
- The listener's hearing and intent. A coda recorded on the wearer's tag reached the tag. That does not show the wearer attended to it, and depth after a social bout does not show why the whale dived there.
- Independence. The 7 cue dives come from 3 whales on 3 dates. Five are from one whale (061b) on one date, and they are serially linked through the previous dive's depth. Their residuals are −14, −186, −374, +350 and +268 m, and the +350 m is a rebound after the 137 m dive. Every recording has been used in earlier analyses.
- Clocks. Coda times and depth samples are matched by tag-file seconds, as in earlier S06 studies. A few seconds of offset is irrelevant at the scale of a dive but cannot be ruled out.

## Prior work

The frozen plan lists the prior work checked before scoring. One related result was missed there and is added here after review. [T-358](../failed/clan-depth.md) ([#358](https://github.com/DenisSergeevitch/whales2human/pull/358), @Waland2) used S19A and S06 to test whether an EC1-like coda opening predicts less depth change in another whale over ten seconds. It failed. That is a coda-to-depth forecast on the same collection, with a seconds-scale horizon rather than the next whole dive.

## Next decisive test

Use complete-coverage acoustic annotation of tags with **several** coda-rich surface intervals that come after a measured dive, rather than the first interval after tagging. Freeze the model with **time of day added to the baseline**, and score about **100 cue dives from 10 or more whales**. Add the group's own dive timing (paired tags) to separate "heard codas" from "the group was socializing". Count a synchronized paired dive once.

Earlier version of this target: "at least 30 cue dives from at least five whales". That target is underpowered (post hoc check after [@siriusfreak](https://github.com/siriusfreak)'s recount, printed by the scorer). The non-cue residual SD is 143.93 m and the cue-dive SD is 257.42 m. Detecting a +47.68 m shift at 80% power with independent dives needs about 72 cue dives at the non-cue SD and 229 at the cue SD (84 and 269 for the earlier +43.93 m). With 30 cue dives, power is 0.44 at the non-cue SD and 0.17 at the cue SD. Treated as 5 whale means, it is 0.29 and 0.12, and that already assumes no between-whale variation. About 100 cue dives from 10 or more whales is the smallest target that is not clearly underpowered at the smaller SD.

## Credits

[S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag, Gero, Paradise and Diamant (2026). Coda times, wearer labels, duplicate rule and, post hoc, `TagOnTime`. [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al. (2024), `Date` column only. [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. (2024), depth. Field recordings by the Dominica Sperm Whale Project. Independent recount and the post hoc diagnostics suggested by [@siriusfreak](https://github.com/siriusfreak) on [#428](https://github.com/DenisSergeevitch/whales2human/pull/428); earlier post hoc check suggested by [@vezmenov](https://github.com/vezmenov).
