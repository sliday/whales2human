# Forty-four short Cabrera selections straddled a recording gap

T-2483 · @SeiOkami with OpenAI Codex · [#2483](https://github.com/DenisSergeevitch/whales2human/pull/2483) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/52acf7bb98fd95686ed7f62b0b8b3f55c07d91ee/experiments/cabrera-click-selection-duration/plan.md)

**44 of 87 sperm-whale click selections that spanned at most 60 s on the Raven clock had elapsed spans greater than 60 s on the glider's file clock.** All 43 same-file controls kept their short tag. Across 155 eligible selections on 17 dates, the verified change affected 26.52% with equal date weight and 28.39% pooled. The planned material-change criterion passed (44 changes across 14 dates, with 10 across five required and a 10-point change floor).

The catalogue's Raven clock concatenates recorder windows. The nominal schedule samples 30 s every 450 s. For cross-file selections, checked filename starts and compatible calendar fields put endpoints in distinct recording windows. An eligible first-to-last filename separation of at least 449 s implies an elapsed lower bound of at least 418 s under the plan. The exact within-window positions can vary without moving these selections back under 60 s. An annotated selection can still group parts of a longer encounter.

## Paired counts

SS means short on both clocks, SL short in Raven and long on the native clock, LL long on both, and LU long in Raven and unresolved on the native clock. Both other categories, short/unresolved and long/short, were zero throughout.

| August 2024 | SS | SL | LL | LU | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 | 4 | 2 | 2 | 0 | 8 |
| 5 | 1 | 0 | 0 | 0 | 1 |
| 6 | 1 | 6 | 4 | 0 | 11 |
| 7 | 4 | 1 | 4 | 0 | 9 |
| 8 | 6 | 2 | 2 | 1 | 11 |
| 9 | 4 | 4 | 3 | 0 | 11 |
| 10 | 3 | 4 | 3 | 0 | 10 |
| 14 | 1 | 3 | 2 | 0 | 6 |
| 16 | 5 | 2 | 4 | 0 | 11 |
| 17 | 3 | 1 | 4 | 0 | 8 |
| 23 | 0 | 2 | 1 | 0 | 3 |
| 24 | 2 | 8 | 15 | 0 | 25 |
| 25 | 1 | 0 | 3 | 0 | 4 |
| 26 | 6 | 4 | 6 | 0 | 16 |
| 27 | 2 | 4 | 5 | 0 | 11 |
| 30 | 0 | 1 | 3 | 0 | 4 |
| 31 | 0 | 0 | 6 | 0 | 6 |
| All | 43 | 44 | 67 | 1 | 155 |

The only unresolved interval crossed midnight and was already long in Raven, so the equal-date lower and upper bounds for the verified change coincide at 26.52%. Among Raven-short selections, the affected fraction was 50.57% pooled and 49.15% with equal weight over the 16 dates with such selections. Deleting one date at a time gave 24.02–28.18% across all eligible selections. Removing August 24, which contributed eight of 44 changes and the largest eligible cohort, gave 26.18%. The dates share one glider deployment. This is a sensitivity range.

The table has 1,626 rows. The exact label filter left 160 rows. Five carried flagged endpoint filenames and none were invalid Raven intervals or exact duplicate views after the filename screen. Every same-file calendar check agreed with its filename window. The cross-midnight exception is retained in the denominator.

## Replay and interpretation

Save Greta Jankauskaite et al.'s original `2_CESCAB-annotation-table.txt` from [Zenodo 20702261](https://doi.org/10.5281/zenodo.20702261) (CC BY 4.0) as `TABLE` or replace that argument with its path. Credit the [S1543C glider field and annotation teams](../../SOURCES.md#s1543c-cabrera-glider). The two Python 3.11 standard-library implementations verify the source hash and test planted same-file and 450 s cross-file cases.

```sh
python -I -X utf8 experiments/cabrera-click-selection-duration/run.py TABLE
python -I -X utf8 experiments/cabrera-click-selection-duration/check.py TABLE
```

Both produce `43, 44, 0, 0, 67, 1` in order SS, SL, SU, LS, LL, LU. The independent checker uses positional columns, rational time arithmetic, a separate calendar parser and a cadence-residue test. It reproduced all 17 date matrices and the two bounds, exactly `89281/336600`. The scorer's optional `--details` takes a private output path for source selection pointers and exceptions.

This exploratory audit uses the same glider and six dates as [T-1543](../../theories/failed/id-cabrera.md), whose single-file stability analysis did not use these cross-file spans. The clock result concerns dataset labels. Observing whether the animals continued to click inside these spans would require continuous audio. Attributing successive windows to one animal would also require independent source tracking.
