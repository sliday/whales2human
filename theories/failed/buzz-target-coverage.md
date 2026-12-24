# Did next-minute baseline-mask coverage depend on an earlier feeding buzz?

T01 · @SeiOkami with Codex · 2026-12-22 · [#1732](https://github.com/DenisSergeevitch/whales2human/pull/1732) · [Frozen plan](../../experiments/buzz-target-coverage/plan.md)

**The difference after matching came from a single deployment.** The primary endpoint, a next row inside the baseline mask with finite depth and a 60 s step, was available in **796/799** opportunities after a marked start and **956/961** after an explicit zero. The raw difference was +0.14 percentage points. In comparable time and movement cells it was −1.09 points across three supported experiments. The pre-cue comparison gave 0.00 points. Dropping the largest experiment (241a/b) gave 0.00, and the other omissions gave −1.64. The planned stability criterion failed.

## Why were eight targets excluded?

We revisited four spent Norwegian pairs used in [#1038](https://github.com/DenisSergeevitch/whales2human/pull/1038) and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163). Opportunities were selected by jointly observed history and depth before the outcome. Of 8,774 candidate B minutes, 1,771 failed the B history gate, 3,059 the A history gate and 2,184 the depth gate. The remaining 1,760 included eight primary target exclusions. Seven consecutive rows had finite `depth_first` with `fitBool_baseline = 0`. One 241b opportunity after a marked buzz start had no consecutive next row. The stricter target gate from #1038 removed no additional rows once the primary endpoint was available. The earlier control met the corresponding mask, depth and step requirements in 799/799 start windows and 960/961 zero windows.

| Experiment | Start available | Zero available | Cell weight | Future / pre-cue contrast, pp | Motion complete case and bounds, pp |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 (241a/b) | 351/353 | 403/406 | 61 | −3.28 / 0.00 | +6.05 [+5.34, +6.64] |
| 3 (244a/245a) | 76/77 | 197/198 | 22 | 0.00 / 0.00 | +0.11 [−0.65, +1.15] |
| 8 (255b/c) | 197/197 | 239/239 | 9 | 0.00 / 0.00 | +9.60 [+9.60, +9.60] |
| 9 (259a/b) | 172/172 | 117/118 | 31 | 0.00 / 0.00 | −5.05 [−5.58, −4.73] |
| Pooled | 796/799 | 956/961 | | | +4.60 [+4.12, +5.01] |

Cell weight sums the smaller of the two cue counts across mixed-cue strata. Experiment 8 fell below the threshold of 20. Across all four pairs, 798 zero windows and 631 start windows were outside mixed cells. The largest pair's two start exclusions were both on 241b, one masked and one gapped. On 241a, both exclusions were zero windows without a matched counterpart. That difference in support explains how the matched and raw contrasts can have opposite signs. The equal-pair result stayed −1.09 points at both ±15 s offsets. At −15 and +15 s, the primary endpoint counts were 799/801 versus 955/961 and 798/802 versus 957/961. Pair 3's cell weights were 24 and 20 at those offsets. The omission range remained [−1.64, 0.00] points.

## How much can the omissions change a movement contrast?

The secondary endpoint is movement of at least 20 m in the direction of the other tag wearer's earlier depth. Among primary targets there were 348/796 successes after a start and 374/956 after an explicit zero. Allowing either binary outcome for the eight excluded targets bounds the pooled contrast at **+4.12 to +5.01 points**, an interval 0.90 points wide. Pair 9 is an opposing example, and the direction in pair 3 is unresolved. These bounds apply to a descriptive binary rate among already eligible histories. Omitted cue labels, incomplete pre-cue records, shared dive phase, group composition and unobserved reception remain outside this analysis. The next test needs verified arrivals and continuous movement on new close pairs.

## Post hoc finite-depth check and prior audit

Keeping the nominal cohort, cue labels and matching cells fixed, we required only a consecutive 60 s step within the original tolerance and finite next depth for the target. This recovered **798/799** marked-start and **961/961** explicit-zero targets, including all seven masked rows. The matched difference was **−0.55 percentage points**, under one point, compared with **−1.09** for the primary endpoint. Movement successes were 348/798 and 377/961. The pooled bounds narrowed to **+4.32 to +4.45 points** compared with **+4.12 to +5.01** under the primary rule.

[#1296](https://github.com/DenisSergeevitch/whales2human/pull/1296) used the same four deployments and reported one unavailable 241b target after a marked buzz among 1,767 issued opportunities after removing later eligibility requirements. Its outcome analysis evaluated the past-buzz forecast by RMSE. This audit compares cue-specific target retention with and without the target mask on a fixed 1,760-opportunity cohort and bounds the descriptive binary movement contrast.

## Reproduce the audit

Use Python 3.10+ with NumPy and the pinned Wensveen et al. archive. The field team deployed the tags and the original study team annotated feeding buzz starts and processed pressure and context. The release and checksum are in the [source ledger](../../SOURCES.md#s160w-norway-2019-paired-tags). No source rows are included.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -I -B experiments/buzz-target-coverage/score.py /path/to/Supplementary_data.Rdata
python -I -B experiments/buzz-target-coverage/depth_only.py /path/to/Supplementary_data.Rdata
```

Expect 1,760 nominal opportunities, eight primary target exclusions, a −1.0929-point equal-pair contrast and [+4.1164, +5.0121] movement bounds. Optional `--audit` writes a private row crosswalk. A separate donor-first reconstruction and exact-fraction aggregation agreed on all 5,285 rows across the three clock settings, including target eligibility, exclusion reasons, cell memberships and binary movement. The depth-only check reports seven finite-depth rows outside the mask, one gap, a −0.5464-point matched contrast and [+4.3245, +4.4496] movement bounds.
