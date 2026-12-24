# Coda-adjacent jerk rarely met either sensor criterion

[T-286](../../theories/failed/sudden-move.md) · [#2396](https://github.com/DenisSergeevitch/whales2human/pull/2396) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/e65a99112265d81ec13a4635556582daf8d95786/experiments/coda-jerk-corroboration/plan.md) · @SeiOkami with OpenAI Codex · 2026-12-24

**Inconclusive.** Across 2,684 retained codas, one window met the brief acceleration-only criterion and 132 met the persistent magnetometer criterion. The equal-group contrast between the two classes was **+1.08 percentage points** (95% group bootstrap **−2.09 to +5.32**). The assay recovered **23/420** native one-sample acceleration injections and **114/420** native rotations, below the planned **80%** for each. The rarity of classified brief events therefore cannot establish their rarity in the animals.

## Natural windows

Each coda contributes its own earlier and in-call window. The comparison subtracts the non-wearer change from the wearer change within tag, then weights dates and encounter groups as in the [plan](plan.md). Both labels are observer assignments on the same recorder. These count columns cover all retained rows. The primary group analysis uses only groups and tags with both labels as specified in the plan.

| Marked source | Window | Opportunities | Below or at jerk threshold | Brief A-only | Persistent M-supported | Other high jerk |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Wearer | Earlier | 976 | 781 | 0 | 18 | 177 |
| Wearer | In-call | 976 | 530 | 0 | 32 | 414 |
| Non-wearer | Earlier | 1,708 | 1,378 | 1 | 27 | 302 |
| Non-wearer | In-call | 1,708 | 1,076 | 0 | 55 | 577 |

The brief-class interaction was **+0.016 points** and the persistent-class interaction **−1.062 points**. The resulting positive contrast came chiefly from the persistent component. The primary eight groups had the following counts and contrasts, with the nearest two pairs of March–April dates pooled as planned.

| Group | Wearer | Non-wearer | Brief minus persistent (points) |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 24 | 25 | 0.00 |
| 2014-04-24 | 20 | 22 | +14.09 |
| 2014-04-29 | 83 | 72 | +3.00 |
| 2015-03-02 | 361 | 759 | −0.36 |
| 2015-03-19 | 74 | 111 | −5.36 |
| 2015-03-26 | 188 | 210 | −1.18 |
| 2015-03-31 and 04-01 | 154 | 404 | +1.31 |
| 2015-04-07 and 04-10 | 71 | 100 | −2.87 |

Omitting one group gave **−0.78 to +2.00 points**, with a sign reversal after omitting 2014-04-24. Shifts of −0.2, −0.1, +0.1 and +0.2 s gave **+2.06, +1.88, +0.28 and −1.40 points**, respectively. The two 5 Hz grids gave **+0.10 and −0.64**. The earlier-window placebo was **+0.51**, versus **+1.08** for the native contrast on the common rows. Balancing pre-window depth, duration and jerk strata gave **+2.21**. Removing marked competing clicks or corrected tags left six groups each, with contrasts **−0.80** and **−1.34**, respectively.

Of the 3,933 S19A rows, 609 missed the click interval or duration screen, 349 missed the matching or role screen, 133 lacked an eligible tag, 65 failed buffered wear bounds, and 93 failed the depth screen. No remaining rows failed the finite-sensor screen. Annotated silence was never required in the primary test.

## Planted controls

Each grid was given the same 420 eligible background segments across 21 files, including three files without coda labels. A quiet native-grid parent is part of the background selection. Entries show correct classifications out of 420.

| Signal | 10 Hz | 5 Hz phase 0 | 5 Hz phase 1 |
| --- | ---: | ---: | ---: |
| Original background classified quiet | 420 | 417 | 418 |
| One-sample acceleration excursion classified brief | 23 | 27 | 0 |
| Two-sample acceleration excursion classified brief | 25 | 27 | 24 |
| Joint 20° rotation classified persistent | 114 | 114 | 112 |

At 10 Hz, 363 of 420 one-sample implants and 300 of 420 rotation implants were high jerk but unclassified. For the former, 27 were even labelled persistent, because the implantation adds to a changing real background. The fixed endpoint checks often abstained even when a known perturbation was present. A 10 Hz window without a classified event cannot clear a short excursion or turn.

S06 measures tag motion. A true translation or rotation parallel to the local magnetic field can evade magnetic corroboration. A changing mount and a turning whale can both rotate that tag. The reused S01 and S19A labels do not independently locate the emitter, and the S06 audio–sensor latency was not calibrated here. A next test needs higher-rate synchronized A/M and sound, an independent body or attachment reference, and labelled motion examples acquired without using the coda clock to select them.

## Post hoc audit of unclassified native rotations

After [review](https://github.com/DenisSergeevitch/whales2human/pull/2396#pullrequestreview-6489447560), the native-grid replay separated the 420 planted rotations into 114 persistent, six at or below the jerk threshold and 300 above threshold but unclassified. All 300 unclassified windows put the selected jerk peak at the implanted step. They failed the following persistent-class rules. Each rule was evaluated for every case, so counts overlap. “Either” counts each case only once for that rule.

| Rule that failed | First later endpoint | Second later endpoint | Either or joint |
| --- | ---: | ---: | ---: |
| Magnetic field direction at least 2° from the earlier mean | 0 | 0 | 0 |
| Acceleration norm within 3% of the earlier mean | 16 | 21 | 29 |
| Magnetic field norm within 1% of the earlier mean | 6 | 13 | 13 |
| Angle between acceleration and magnetic field within 2° of the earlier value | 31 | 41 | 49 |
| Later magnetic means within 1° of each other |  |  | 292 |
| All endpoint vector means nonzero |  |  | 0 |

There were 223 cases with one failed rule, 71 with two and six with three. A [follow-up review](https://github.com/DenisSergeevitch/whales2human/pull/2396#pullrequestreview-6490026057) asked whether the 1° disagreement preceded the implant. Using the same two endpoint windows around each selected step, exactly the same 292 cases exceeded 1° on the unmodified traces. In these cases both later windows lie wholly after the step. Applying one rigid rotation to every sample rotates the two window means together and preserves their angle. In the replay no window crossed the 1° boundary and the largest numerical change was below 2 × 10⁻¹⁴°.

The counts point to instability between the two later magnetic means under the recorded background. For a paired synthetic check, hold both channels at their earlier means from one second before the implant through the segment end, then apply the same lasting 20° rotation at the implant time. Keep the original jerk threshold. On this stationary background all 300 previously unclassified rotations pass the persistent rule, all 114 recoveries still pass, and the six below-threshold cases stay quiet. The stationary recovery follows largely from the construction. Each channel has identical later samples across both endpoints, so the 1° agreement holds automatically. The rigid rotation also preserves both channel norms and their mutual angle from the earlier means. The jerk threshold can still prevent recovery, and freezing the background can change jerk amplitude. This check identifies sensitivity of the planted audit to ongoing background motion and does not identify what moved on the whale or revise the original inconclusive result.

Run the post hoc diagnostic with the same pinned file layout described below. It rebuilds only the native planted panel, checks both implementations of the classifier, and prints counts by rule, later endpoint and number of failed rules. A separate recount using the original Rodrigues implants and vector operations reproduced every reported endpoint count. The [frozen plan](plan.md), scorer and checker remain as originally scored.

```sh
python -I -X utf8 experiments/coda-jerk-corroboration/rotation_failures.py --s06 "$D/S06" --extra "$D/S06-extra" --retag "$D/retag.csv" --dialogues "$D/sperm-whale-dialogues.csv"
```

## Replay

S06 v2 is by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen ([S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0). The [plan](plan.md#inputs-and-clock) links the wear estimates by @yesetsissenov ([S1821W](../../SOURCES.md#s1821w-wear-estimates)), DSWP annotations released by Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment), aab40e2) and by Sharma et al., with DSWP and Project CETI ([S01](../../SOURCES.md#s01-dominica-dialogues), 7228c8e). The GitHub release table terms are unclear. The linked S01 Zenodo copy is CC BY 4.0. Provide files from the original sources. No source rows, traces or wear estimates are redistributed here.

In an external data directory, put the 22 original S06 files for 106a/b, 114a/b, 119a/b, 061b, 078a/b/c, 085a, 090a/b, 091a/b, 097a, 100a/b, 103a, 115b, 133a, and 134a in `S06`, and 061a, 061c and 090c in `S06-extra`. Keep the original MAT names from the [manifest](../behaviour-labels/inputs.sha256). Keep both CSVs there as `retag.csv` and `sperm-whale-dialogues.csv`. Tested with Python 3, NumPy 1.26.4 and SciPy 1.16.2, with one computational thread. From the checkout, set `D` to this data directory and run the two commands.

```sh
python -I -X utf8 experiments/coda-jerk-corroboration/score.py --s06 "$D/S06" --extra "$D/S06-extra" --retag "$D/retag.csv" --dialogues "$D/sperm-whale-dialogues.csv"
python -I -X utf8 experiments/coda-jerk-corroboration/check.py --s06 "$D/S06" --extra "$D/S06-extra" --retag "$D/retag.csv" --dialogues "$D/sperm-whale-dialogues.csv"
```

Expect 25 verified sensor files, 2,684 codas, eight scored groups, native contrast 0.01078744 and an inconclusive verdict. The checker shares pinned input readers and reimplements window membership, jerk, vector angles, grouping and rotations. With the scorer’s optional private `--cases` file, it also checks all 2,684 native classifications row by row. All aggregate native and planted recovery counts agreed. The first attempt stopped before reporting results because the implantation sliced a local segment with a file index. The [correction](https://github.com/SeiOkami/whales2human/commit/d64dc495d11be6e34671c51f96e6ef54558ec3b5) fixed that coordinate error without changing the rules.
