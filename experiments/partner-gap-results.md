# Does moving halfway toward the caller improve a partner-gap forecast?

**Repeating B's previous first gap beat the fixed adjustment toward A on every scored date.** Correcting a look into future clicks increased the number of measured returns from 138 to 144. Every added return favored B's own history. The [failed prediction](../theories/failed/partner-gap.md) concerns one formula on previously examined annotations.

## What was knowable at click two?

Use Sharma et al.'s [S01 dialogue annotations](../SOURCES.md#s01-dominica-dialogues), one fixed tag per development date. Within an exact REC label take three consecutive, untied starts A, B, A with distinct positive local roles and at most 16 seconds from first to third start. The deadline t is the second click of the latest A at the recorder. Reject any other start after the cue onset through t, including equality.

The [original plan](partner-gap-plan.md) required each earlier call to have ended before the next start. The [original code](https://github.com/Doma-Sapiens/whales2human/blob/898fcc06e0a82da78e2371f5ecb525ec2c0f4846/experiments/partner_gap.py#L62-L63) used the final durations of both the earlier A and B. A later continuation could therefore cancel an earlier forecast. The original figures below describe a retrospective selection.

**Exploratory correction after seeing the results.** The [revised rule](partner-gap-correction.md) reconstructs click arrivals by adding the annotated intervals to each start in decimal seconds. For each prior call, require a second click visible by t and no visible click at or after its immediate successor starts. This allows a continuation strictly after t. It preserves the check for observed overlap without assuming that an apparent pause marks an ending. The replay takes the supplied call segmentation, starts and roles as given. It does not establish that those labels were detectable online.

For all issued cases freeze three predictions. Repeat B's last first gap, take its geometric mean with current A, or take its geometric mean with the previous A. Use the **very next** start strictly after t, at most five seconds later, only if uniquely assigned to B with a measurable first interval. A continuation of a previous call is not a new start. Later marks determine whether the forecast can be scored and the measured value. They cannot change the decision to issue or the predictions.

## Review case

[Denis's example](https://github.com/DenisSergeevitch/whales2human/pull/24#pullrequestreview-6430916781) is S01 REC `sw061b001_3872`, data rows 108-111 (first row after header = 1). B's last visible click was at 3933.7364494 s, A started at 3933.7924 s and t was 3934.1975581 s. B continued at 3934.2007432 s, **3.1851 ms after t**. Removing just that continuation and the rest of the same call switched the old decision from excluded to scored. Both versions of the history now give identical predictions and a score. The next annotated B started 4.0527419 s after t. Repeating B predicted 331.45 ms and the midpoint predicted 366.46 ms. The observed gap was 336.32 ms. Times reflect the table's precision, with no claim about physical propagation paths.

## Selection and exclusions

The seven tags contain 2,442 starts in 98 REC labels. A further 1,398 rows were outside the tag list. The six later dates were excluded. Each row enters one category below. Subtotals are in bold.

| Stage or first exclusion | Original | Corrected |
| --- | ---: | ---: |
| Less than two prior starts | 189 | 189 |
| Wrong role order | 1,389 | 1,389 |
| Tied starts or missing first interval | 8 | 19 |
| Incomplete or overlapping history under the respective rule | 623 | 600 |
| History too old | 5 | 5 |
| Another start through t | 22 | 22 |
| **Selected for prediction** | **206** | **218** |
| End of REC | 7 | 7 |
| Next start after five seconds | 16 | 20 |
| Next role differs from B | 45 | 47 |
| Ambiguous or unmeasurable return | 0 | 0 |
| **Scored** | **138** | **144** |

Of the original 623 overlap or incomplete cases, 600 still have visible overlap, 11 lack a visible second click and 12 now qualify. Truncating B alone recovered all 12. Earlier A had the same code defect but changed no decision here. The six added scored cue rows are 110, 797, 1249, 1642, 1679 and 1715. Four more starts exceeded five seconds (120, 1440, 3214, 3450) and two had another role (122, 639). All 138 original cue-target pairs and losses were retained. The 74 unscored forecasts cannot establish silence.

## Paired errors by date

Mean absolute difference of natural logarithms, lower is better. Each triplet is **repeat B / midpoint with current A / midpoint with previous A**. Counts list the original then the correction. The last row averages within each date before weighting the six scored dates equally.

| Date | Scored REC | Selected | Scored | Original errors | Corrected errors |
| --- | ---: | ---: | ---: | --- | --- |
| 2014-04-16 | 3 / 3 | 13 / 14 | 10 / 10 | 0.13139 / 0.37046 / 0.38020 | 0.13139 / 0.37046 / 0.38020 |
| 2014-04-24 | 0 / 0 | 0 / 0 | 0 / 0 | NA | NA |
| 2014-04-29 | 2 / 2 | 3 / 4 | 2 / 2 | 0.05227 / 0.16141 / 0.19797 | 0.05227 / 0.16141 / 0.19797 |
| 2015-03-02 | 10 / 10 | 126 / 132 | 83 / 86 | 0.16850 / 0.25887 / 0.26200 | 0.16717 / 0.25679 / 0.26182 |
| 2015-03-19 | 3 / 3 | 18 / 19 | 15 / 15 | 0.11544 / 0.13745 / 0.14467 | 0.11544 / 0.13745 / 0.14467 |
| 2015-03-26 | 8 / 9 | 31 / 34 | 19 / 22 | 0.03839 / 0.34441 / 0.34399 | 0.03423 / 0.36389 / 0.38947 |
| 2015-03-31 | 5 / 5 | 15 / 15 | 9 / 9 | 0.03132 / 0.12113 / 0.19523 | 0.03132 / 0.12113 / 0.19523 |
| **Total / equal-date mean** | **31 / 32** | **206 / 218** | **138 / 144** | **0.08955 / 0.23229 / 0.25401** | **0.08864 / 0.23519 / 0.26156** |

Gain is the comparator's error minus the current midpoint's error. Positive favors the proposed midpoint. The [plan](partner-gap-plan.md) required positive gains against both comparators overall and after deleting each scored date, with at least three scored dates. The midpoint lost to repeating B throughout.

| Comparator | Original gain | Original delete-one-date range | Corrected gain | Corrected delete-one-date range |
| --- | ---: | ---: | ---: | ---: |
| Repeat B | -0.14274 | -0.16688 to -0.11008 | -0.14655 | -0.17146 to -0.10993 |
| Previous A midpoint | +0.02172 | +0.01124 to +0.02615 | +0.02637 | +0.01683 to +0.03064 |

Current A beat previous A on five dates originally and six after correction. Only March 26 changed direction. Both adjustments still lost to B on each date. B won 104 of 144 individual comparisons and 23 of 32 within-REC averages. March 2 supplied 86 returns, including 42 in one REC. April 29 had only two. Windows share calls and REC labels need not represent independent encounters. Date deletion measures sensitivity, without providing a confidence interval.

**Largest miss.** Rows 1711-1714 opened at 46.25, 441.77, 44.72 and 440.30 ms respectively. The current midpoint predicted about 140.55 ms instead of B's 441.77 ms persistence prediction. Pooling two roles with different paces can be costly.

## Scope and related submissions

The [T02 question](../theories/current/shared-rhythm.md) concerns joint changes before the second caller enters. Here the outcome is an interval conditional on observing the next annotated return. Neither return probability nor biological influence was tested. A shared activity state, missed marks, echoes and incorrect assignments remain plausible. No movement or independent acoustic identification was available to this comparison. The fixed halfway adjustment failed. Other weights and predictors need a separate plan and new encounters.

[PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5) also uses click two and five seconds but forecasts the wearer using two past wearer gaps and a nonfocal cue. [PR #8](https://github.com/DenisSergeevitch/whales2human/pull/8) uses a quarter-step with a scene baseline. Here we keep the earlier and current A in the same local role, require consecutive starts and allow either role to be B. No role is treated as a verified tag wearer.

**Attribution check after scoring.** Following the [cross-tag check in #5](https://github.com/vezmenov/whales2human/blob/142e9504e314b97dee75618a9470461dde877ae1/experiments/next_gap.py#L46-L73), flag role 1 pairs on different tags on the same development date, with equal nonzero interval counts and every corresponding interval within 2 ms. Two rows (2260 and 2262) touch one scored window, cue 2261. Dropping that window gives 143 returns and errors 0.08648 / 0.23282 / 0.26121. This retrospective check uses whole calls only to assess sensitivity to uncertain attribution. It never gates issuance or establishes identity.

[PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6) and [PR #9](https://github.com/DenisSergeevitch/whales2human/pull/9) consider five-click spans. [PR #12](https://github.com/DenisSergeevitch/whales2human/pull/12) uses full durations and a time mirror. In @kotlyarovsa's [S24M manifest at b61832e1](../SOURCES.md#s24m-heard-coda-manifest), the same 21 of 131 development cue-return pairs appear in both selections here. The ledger gives the conversion from header-inclusive row numbers. This is a check on shared recordings only and supplies no independent replication.

## Replay

Python 3.11+ standard library, checked on 3.12.16. Use the [pinned CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) outside the checkout. The script verifies the [S01 checksum](../SOURCES.md#s01-dominica-dialogues).

```sh
CSV="$HOME/whales2human-inputs/S01/sperm-whale-dialogues.csv"
python3 -I experiments/partner_gap.py "$CSV"
S01_CSV="$CSV" python3 -B -m unittest discover -s experiments -p 'test_partner_gap.py'
```

The ten tests include the review case and a comparison with a physically truncated REC at each of 2,437 second clicks. Five single-click rows have no deadline. A separate calculation using log ratios confirmed the scores on the same data. To reproduce the retrospective column with the original PR commit available locally, run the reviewed version below. The [initial results](https://github.com/Doma-Sapiens/whales2human/blob/898fcc06e0a82da78e2371f5ecb525ec2c0f4846/experiments/partner-gap-results.md) remain in the branch history.

```sh
git show 898fcc06e0a82da78e2371f5ecb525ec2c0f4846:experiments/partner_gap.py | python3 -I - "$CSV"
```
