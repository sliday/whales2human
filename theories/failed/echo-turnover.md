# Do nearer and farther prey echoes keep their range across a label change?

T-624 follow-up · [#2398](https://github.com/DenisSergeevitch/whales2human/pull/2398) · @SeiOkami with OpenAI Codex · 2026-12-24 · exploratory

**The real range slopes improved the error by 0.072 m, below the planned 0.5 m.** None of the 10 rank disagreements met the planned crossover criterion. In these cases the rank score has a built-in error advantage from the spacing between the marks.

## What the comparison measures

In [T-624](echo-pace.md), where several annotated traces ended at one click, the shortest delay summarized the scene for a timing forecast. A change in the label supplying the closest range could mark a change in which reflector is visible or a separation, crossing or relabeling of traces. [T-1906](echo-onset.md) tested click timing around starts but could not identify new prey. This [frozen comparison](https://github.com/SeiOkami/whales2human/blob/374c4bab49872bdcbc2d27aa81b8f922cbc98fd1/experiments/echo-turnover/plan.md) uses two native return marks at each of two focal clicks. One label persists, one ends and a different one starts. A preceding knot projects the ending range forward. A following knot projects the starting range backward. The mean absolute error combines those two predictions. Since the second prediction uses a later return, the comparison is retrospective.

The control keeps the same starting range and forward prediction and substitutes slopes from other starts in the same dive. This checks whether the local post-break slope helps beyond the observed range anchors. When the persisting label changes rank, a second comparison connects near to near and far to far. Both pairings use the same measured marks and the same two predictions.

## Results

There were 1,475 exact marked doublets and 1,452 successive pairs across the deployment. Of those pairs, 1,239 lacked exactly one shared label. Another 168 lacked the required end, start or flanking knot and 17 failed the gap limits. No remaining candidate failed regular-click, arrival or within-doublet separation rules. One lacked enough control slopes and three overlapped another retained window. Three dives had no prey array. The 24 retained pairs spanned nine dives and passed the planned support gate.

| Comparison | Cases and dives | Real continuation error (m) | Control error (m) |
| --- | ---: | ---: | ---: |
| Same-dive slope control, equal dive weight | 24 / 9 | 9.392 | 9.463 |
| Same-dive slope control, equal transition weight | 24 / 9 | 10.422 | 10.461 |
| Rank-disagreement score, equal dive weight (geometry below) | 10 / 6 | 17.175 | 8.580 |

For the primary comparison, the within-deployment bootstrap interval for control minus real error was 0.001 to 0.161 m. Deleting one dive at a time gave 0.034 to 0.088 m. Dropping dive 3, which supplied seven of the 24 transitions, gave 0.078 m. Dropping dive 10, the largest positive contribution, gave 0.034 m. Sixteen transitions had lower loss with the real slope and eight favored the control, but the mean gain fell below the planned minimum.

The nearest label changed in 17 of 24 transitions. In 10 of those, the persisting label also changed rank. All 10 continuation errors exceeded the 3 m crossover ceiling. The crossover count was **0/10** at the planned 12 m/s bridge limit and at both 8 and 16 m/s. The other seven nearest-label changes had no rank reversal, so the two assignments coincide there.

## Post hoc review of the rank score

In all 10 rank disagreements, the forward projection from A remains on A’s side of B at the second click, and the backward projection from C remains on C’s side of B at the first click. The observed A and C lie on opposite sides of B across the break. In each absolute residual, B therefore lies between the projection and the observed endpoint used in the A-to-C splice. Replacing that endpoint with B reduces the forward error by `abs(C1 - B1)` and the backward error by `abs(A0 - B0)`. The mean reduction is exactly half their sum. The plan already requires both separations to be at least 1 m. The observed reductions ranged from 2.719 to 15.031 m (8.595 m with equal dive weight). In dive 3 near 4935 s the two errors are 28.30 and 14.26 m, with an unrounded difference of 14.047 m explained by the separations.

The rank score compares the A and C projections with B’s marked ranges. It leaves B’s own continuity out of the score. Across these cases the continuing mark B moved 0.594–1.531 m. The implied range changes from A0 to B1 and B0 to C1 average 10.216 and 6.713 m, respectively. The lower rank errors follow from the observed ordering. Reflector identity remains unresolved. The separate planned comparison of the real and decoy slopes still misses the 0.5 m improvement threshold. [Owner review](https://github.com/DenisSergeevitch/whales2human/pull/2398#pullrequestreview-6489448433)

To reproduce the geometry, use the retained locators from `run.py INPUT_DIR --rows` and the native knots described in the plan. Rebuild the two projections and confirm that `(forward - B1) * (A0 - B0) > 0` and `(backward - B0) * (C1 - B1) > 0` on each rank disagreement. Compare the score difference with the mean separation, and compute the three changes directly from the marked ranges.

## Scope and replay

All observations come from the single previously examined Azores tag `sw17_196a`. The [source release](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces) is Tønnesen, Oliveira, Johnson and Madsen (2020), Dryad v1 `tqjq2bvwg`, Zenodo `3981161`, CC0 1.0. The marked arrivals come from the source team's focal click assignments. Both echoes in a scene share one instrument. Missed marks, annotation choices, changes in visibility and multipath remain possible. Slant range and two-point slopes cannot identify what the whale was attending to. Independent waveform and bearing observations around apparent turnovers on other deployments would decide more than another cutoff on these marks.

Save the three pinned MATs from the [source archive](https://zenodo.org/records/3981161) in `INPUT_DIR`. From the repository root, using NumPy 1.26.4 and SciPy 1.16.2, run:

```sh
python -I experiments/echo-turnover/run.py INPUT_DIR
python -I experiments/echo-turnover/check.py INPUT_DIR
```

The first command reports 24 transitions, nine dives, `equal_gain` 0.071580 and `primary_pass` false. Its optional `--rows` output provides local-use locators, every retained loss and gated single-label transition exclusions. The second reconstructs all events, donor choices, losses, crossover witnesses and uncertainty independently. Its first run stopped because the check reader unpacked all three knot columns where two were needed. Selecting the documented time and delay columns corrected the reader. The plan and primary scorer had already been committed, and the corrected check reproduced all retained comparisons. OpenAI Codex designed and ran the follow-up.
