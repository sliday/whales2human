# Two starts before the wearer joins

T02 · [#1824](https://github.com/DenisSergeevitch/whales2human/pull/1824) · @ormeilu with OpenAI Codex · 23 December 2026 · [Plan and additions](../../experiments/two-before/plan.md) · [Replay](../../experiments/README.md#two-starts-before-the-wearer-joins)

**The two starts cannot both be assigned to outside callers by this rule.** In the strongest example the second train fits the wearer's recent pulse spacing exactly as well as it fits its assigned role. A simple surface reflection can be excluded under explicit clock and depth budgets. The available stereo ends almost three hours too soon to identify the sources.

## The five marks available at entry

[#1807](https://github.com/ormeilu/whales2human/blob/06c13bb1d29aa323be26e3aa83a7b70fee3263da/theories/failed/recent-starts.md) found ten wearer starts after two other starts in the previous second. Only lines 1166 and 1167 before 1168 passed its whole-call screen against each other and the wearer. This checks that assignment. The parent's timing score stands.

Use the [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) line numbers including the header. B is the local wearer label. Freeze immediately before B's marked start at tag second 18056.3061. Allow 10 ms after each mark to measure its internal pulse spacing (IPI). Grouping clicks by annotated train already gives this test an advantage over live detection.

| Line | Mark leads before B, ms | Median IPI, ms | Nearest earlier role |
| --- | --- | ---: | --- |
| 1166 | 672.80, 367.66, 72.93 | 1.225 | 2 |
| 1167 | 449.70, 192.46 | 3.225 | 3 and B tie |

Use up to three prior row medians per role in the preceding minute, requiring three usable measurements per row before the first start. The median for role 2 (1157, 1160, 1163) was 1.850 ms. Role 3 (1154, 1162, 1165) and B (1159, 1161, 1164) both gave 3.1083333 ms. **No distance to those two references can break the tie.** The two values on 1167 straddle both, by −0.250 and +0.483 ms. Their average hides the disagreement. Retrospectively the three completed calls give 1.183, 3.400 and 3.050 ms. Those values were unavailable for the decision.

The original 0.10 ms separation test passes. Allow each median to shift one 120 kHz sample either way. The smallest difference must now exceed 14 samples. The printed decimals give **14.000004**. A [post-score check](../../experiments/two-before/plan.md#post-score-precision-check-23-december) rounding each IPI to its sample grid as suggested by [#748](../current/audio-ipi.md) gives **exactly 14**, which fails the strict test. The decimal surplus is 33 picoseconds. It cannot support a claim about precision. The unswapped role assignment already failed with either convention.

## All ten cases and a competing sound path

A and C are the two preceding rows. Test all cross-row combinations of their available marks. The last two columns count pairs incompatible with a direct arrival and its single surface return, assuming 0.1 s or 1 s pressure alignment uncertainty. A surviving possibility is not a detected echo.

| A, C → B | Marks | Obstacle to attribution | 0.1 s | 1 s |
| --- | --- | --- | ---: | ---: |
| 421, 422 → 423 | 2+2 | Nearly identical gap, A near B | 4/4 | 4/4 |
| 582, 583 → 584 | 3+1 | One C mark, both choose role 4 | 2/3 | 1/3 |
| 862, 863 → 864 | 2+1 | Both choose their labels, only one C mark | 2/2 | 2/2 |
| 955, 956 → 957 | 5+3 | Same onset, no prior role 4 | 14/15 | 12/15 |
| 962, 963 → 964 | 4+2 | C nearest B | 7/8 | 5/8 |
| 965, 966 → 967 | 5+1 | C nearest B | 4/5 | 4/5 |
| 991, 992 → 993 | 3+2 | Both choose role 2 on printed values | 4/6 | 4/6 |
| 1166, 1167 → 1168 | 3+2 | C tied with B | 6/6 | 6/6 |
| 1169, 1170 → 1171 | 1+1 | Both tied | 1/1 | 1/1 |
| 1173, 1174 → 1175 | 1+1 | C nearest B | 0/1 | 0/1 |

Three triples separated by spacing alone. Requiring two marks each, no conflict within 10 ms and no possible constant-delay copy left only 1166/1167. Among nine cases with both histories, one recovered both local labels versus zero with the labels swapped. None passed both checks. Changing the deadline by ±1 ms or waiting 50 ms preserved these results. Deleting future clicks and hiding current labels left all decisions unchanged. On the sample grid 992 ties roles 2 and 3. No new joint hit results.

**Surface test, added after the spacing result and before reading pressure.** In a constant-speed straight-path model with a flat stationary surface, the image of the receiver is twice its depth away. At the direct arrival, the extra path to that image is at most twice the depth by the triangle inequality. If the receiver moves away at up to 15 m/s and sound travels at least 1400 m/s, a return delayed by Δ seconds requires depth ≥1385Δ/2 metres. Allow ±5 ms per mark and 100 ppm clock error as in [#1352](arrival-time.md). Bound depth from a preceding [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) sample, adding 2 m and maximum travel since that sample. [Full assumptions](../../experiments/two-before/plan.md#follow-up-after-prefix-scores-before-reading-pressure-23-december).

The closest gap between 1166 and 1167 is 82.0428 ms. Even the shortest allowed delay requires **49.88 m**, against upper bounds **9.12 and 36.27 m**. All six combinations fail, including either train arriving first. Four of ten triples exclude every combination under both budgets. The budgets are assumptions. This argument concerns the marked clicks in different rows. It cannot rule out echoes *inside* the IPI measurements, missing direct peaks, bottom paths, or one split train.

## How informative are three clicks against two?

Split the first five marks of each earlier train in two. Of 795 outside rows, 529 have five usable measurements. **125/529** exceed the 0.10 ms pair threshold, **9/529** reach the observed 2 ms difference. Among wearer rows the counts are **1/366 and 0/366** (369 screened). Sample rounding preserves all four counts. These rows can themselves mix sources.

[Paradise et al. S07](../../SOURCES.md#s07-wham-clips) provides a physical check elsewhere on this tag. The [inferred map](../current/stereo-bands.md) gives 218 stereo crops and one contained copy. All 71 overlaps match within one frame. Their union spans 310.259 seconds in 148 pieces. The last edge at 7328.392 s misses even the earliest window by 7213.520 s and the 1168 window by 10726.914 s. Expanding each crop by 2 ms still covers zero of ten. No other clip is assumed aligned.

For every pair in the same recording section starting up to a second apart, compare the earlier row's first three marks with the later row's first two. Every pair mixes a wearer and another label. **Zero outside/outside pairs** can validate the intended application. Use the same split within each mapped row as a control. Compare median stereo delays at the strongest peak and at the first qualifying peak with an earlier-pulse veto. Require all five marks and >4 µs separation.

| Control | Eligible | Primary separated / measured | Early separated / measured | Both, same sign |
| --- | ---: | ---: | ---: | ---: |
| Two annotated rows | 60 | 35/42 | 24/28 | 24 |
| One row split | 218 | 2/124 | 1/118 | 1 |

Of 1,310 marks, 61 collided, 13 clipped, three were weak and five had low primary correlation. Of the 1,228 accepted, some could still be reflections. Across all marks the early picker moved 112 peaks by over 0.25 ms and 68 had competing earlier energy. Both suspect openings 43 and 141 from [#914](../current/stereo-caller-label.md) abstain. Only four mixed pairs have enough accepted later marks to check both tails. All four tails separate, three agree in sign with a measurable opening, one opening abstains. Tails never decide an entry.

Of 59 mixed pairs with usable IPIs, 27 exceed 0.10 ms. With both measurements, primary delay separates 17/19 above threshold and 17/22 below or equal. Of 158 measurable within-row IPI splits, 16 exceed threshold. None of the nine with primary delays separates. Line 178 has a **5.946 ms** split but just **2.08 µs** delay contrast. Conversely line 22 passes both delay checks. Its first four primary delays stay between +12.76 and +13.29 µs before one mark at −7.03 µs pulls the last two's average across the threshold. Neither a shared cone nor a different path identifies a whale.

**The fifth mark fits the neighboring train.** In a [post hoc check](../../experiments/two-before/plan.md#post-score-check-of-the-split-alarm-23-december) the same 22 ms of sound occurs in both crops, 28,609 frames apart. The fifth mark on 22 has the exact median primary delay of all five earlier marks on wearer row 23, versus a **19.92 µs** distance from the first four on its own row. With the early picker those distances are **0.26 vs 20.18 µs**. A misassigned mark could make a split look like two directions. A changing path or another whale on the same cone remains possible. The crops are copies of one observation. The first overlap check incorrectly assumed that 23 ended later. Comparing only the intersection fixed that error before measuring the distances.

## Limits and replay

One spent deployment, sw061b on 2 March 2015. All views including sw061c count together. Removing that date leaves zero cases. No uncertainty estimate across dates is possible. A role is local, the clock is the tag's, and the retrospective grouping may use acoustic information. Attachment, hearing, prior preparation to call and movement are unresolved. Gaps in annotations cannot establish silence. No inference about a collective response follows.

Shane Gero and the Dominica Sperm Whale Project collected these observations. Codex wrote the plan, scripts and report for @ormeilu. A [separate calculation](../../experiments/two-before/check.py) using rational clocks, duration-only joins and time-domain correlation recovered the tie, split counts, pressure margins and primary stereo counts on the same recordings. The checker initially stopped on the missing-value code `65535`. Applying the planned 0–20 ms exclusion fixed the reader. No score changed.

Next, test whether the fifth mark of 22 still tracks 23 in the low and high bands separately using the existing S07 crops and [frequency controls](../current/stereo-bands.md). A reversal would weaken the assignment. To decide 1166/1167 itself requires native stereo around tag second 18056 with prior wearer anchors and independent localization.
