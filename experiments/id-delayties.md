# Fractional delay resolves ties, but a reversed correction matches the original gain

[Plan aa44b6f7f](id-delayties-plan.md) · [Paired scores](id-delayties-scores.csv) · [Templates, individual scores and omissions](id-delayties-results.txt)

On the [locked pairs](id-delayreplica.md) refinement preserves all
8 original and 15 pilot wins. It resolves 9/11 and 14/18 ties,
respectively, introducing two and three reversals. **The planned
stability criterion fails on both panels.** All net improvement on
the original dates comes from April 15, when both group medians
were zero samples before refinement. Adding *or subtracting* the
correction yields five wins there. Reversing offsets can reverse the
ordering of both templates and queries and preserve the assignment.
The original daily means agree between the two correction directions,
though five individual pair scores differ on June 20. On the pilot,
refinement beats the reversed correction overall but ties level after
omitting April 10 (85.71% each).

| Date | Pairs | Old ties to win/loss/tie | Integer | Refined | Reversed | Level |
|---|---:|---:|---:|---:|---:|---:|
| 2019-04-15 | 5 | 5/0/0 | 50% | 100% | 100% | 70% |
| 2020-06-20 | 6 | 2/2/1 | 58.33% | 58.33% | 58.33% | 50% |
| 2020-07-03 | 5 | 0/0/1 | 90% | 90% | 90% | 90% |
| 2020-07-04 | 3 | 0/0/0 | 100% | 100% | 100% | 66.67% |
| **Original mean** | **19** | **7/2/2** | **74.58%** | **87.08%** | **87.08%** | **69.17%** |
| 2019-01-31 | 7 | 1/0/0 | 92.86% | 100% | 85.71% | 92.86% |
| 2019-04-10 | 19 | 5/1/4 | 73.68% | 84.21% | 65.79% | 73.68% |
| 2020-06-16 | 7 | 5/2/0 | 50% | 71.43% | 71.43% | 78.57% |
| **Pilot mean** | **33** | **11/3/4** | **72.18%** | **85.21%** | **74.31%** | **81.70%** |

## Checks and limitations

All 366 original and 267 pilot integer peaks, peak coefficients and
levels replayed. All maxima were unique and interior. Refine both
early templates and late queries using the three-point parabola in
the plan. Neither group labels on channels 1/2 nor matched pairs
change. Score assignment by total absolute distance to early medians
with half credit on ties and equal weight across dates with matches.
December 9 and June 12 have no matched pairs. Without imposing one
peak per group, individual refined accuracy averages 87.08% and
82.83%, against integer 74.58% and 72.18% and level 60% and 62.41%.
The experiments reuse the same recordings, peak selection, filtering
and labels. Timing, level, propagation paths and device geometry may
all contribute. No true propagation delay or animal identity is known.

## Replay

Use the [#2187 experiments directory](https://github.com/alitsvin/whales2human/tree/e05f1981fdcfcc36319676256b8d53cd7f02142d/experiments)
as the first argument with both the marks and prefix manifest. The
[pilot](id-delayreplicate.md) and [matching](id-delayreplica.md)
tables go alongside this script. Supply the two directories of frozen
FLAC prefixes in the same order. Only the nine marked files are read.
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
via University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.

```bash
set -eo pipefail
python3 -IB experiments/id_delayties.py ../research-id-channelcheck/experiments experiments \
  ../inputs/channelcheck ../inputs/holdchannel experiments/id-delayreplica-scores.csv \
  | cmp - experiments/id-delayties-results.txt
git diff --exit-code -- experiments/id-delayties-scores.csv
```
