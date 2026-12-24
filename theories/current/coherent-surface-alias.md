# Can another click's surface return fit a potential prey track?

T-2349 · [#2349](https://github.com/DenisSergeevitch/whales2human/pull/2349)
· @SeiOkami with OpenAI Codex · 2026-12-23 · exploratory

In four dives of one tagged sperm whale, **280/1,736 potential prey
tracks** allowed a different click to explain each marked point
separately as a surface echo. **29/1,736 tracks** still fit when one
sequence of alternative clicks had to account for the entire track.
The reduction was **14.77 percentage points** with equal weight per
dive (12.80 to 16.28 when omitting one dive). The model recovered
470/494 credited surface tracks on the same four dives.

[Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/01eb0b66aaae98b6c2b7c90a437a8a323c3dabb8/experiments/coherent-surface-alias/plan.md)
· [Replay](#coverage-and-replay)
· [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)

## Comparison

A click's surface reflection can arrive after another click. Adding
a mark's delay to its credited emission gives the recorded arrival.
Holding those arrivals fixed, we use tag depth at each emission and
arrival to estimate the surface path. The permissive comparison lets
each point select any other cleaned click in its preceding three
seconds. The coherent comparison uses the same offset in cleaned-click
index for every point and limits change in the pressure-model error
along the track. An intermediate comparison lets offsets vary while
preserving emission order and direction. All three use original marks.

The residual level and spread bounds come from surface tracks in
the other three dives. The omitted dive's surface marks test whether
those thresholds recover the original credit for an entire track.
[T-503](../failed/echo-clock.md) used a single mark on already
surface-labelled tracks to assess the pressure clock and recover
the annotated emission. Here the rival uses an alternative click
sequence to explain all marks of a potential prey track.

## Primary results

| Dive | Credited surface fit | Prey, independent | Prey, ordered | Prey, coherent | Bottom, independent | Bottom, coherent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 153/162 | 69/643 | 3/643 | 3/643 | 22/308 | 1/308 |
| 2 | 83/86 | 111/469 | 14/469 | 14/469 | 16/142 | 1/142 |
| 19 | 144/149 | 41/283 | 3/283 | 2/283 | 3/119 | 0/119 |
| 20 | 90/97 | 59/341 | 10/341 | 10/341 | 10/111 | 0/111 |
| Total | 470/494 | 280/1,736 | 30/1,736 | 29/1,736 | 51/680 | 2/680 |
| Equal dives | 95.10% | 16.55% | 1.86% | 1.77% | 7.49% | 0.26% |

All four dives pass the 90% surface control floor. Two surface
tracks in dive 1 failed the cleaned-click match or index order
screen before scoring. The 24 eligible surface misses remain in
the control denominator. Dive 1 surface cell 1 exceeded the
residual level bound (36.76 m versus 36.35 m). Dive 2 surface
cell 18 exceeded the spread bound (3.19 m versus 2.88 m). Two
surface controls fit independent alternatives and zero fit an
ordered or coherent alternative. The credited emissions of zero
prey tracks and zero bottom tracks fit the surface model.
Two bottom tracks fit a coherent alternative. The four fitted
residual centers ranged from 43.18 to 49.89 m, level bounds from
36.35 to 43.46 m and spread bounds from 2.66 to 2.92 m.

The 251 tracks removed by the coherent comparison met the
planned equal-dive and deletion thresholds. The reduction
measures pruning under the nested compatibility rules. The 29
coherent tracks each had one qualifying offset of one to three
clicks earlier. For example, prey cell 62 of dive 2 fits by
moving both emissions two clicks earlier. Cell 203 in dive 19
fits only with varying offsets. Of the 1,736 eligible prey tracks,
1,708 have two marks (276 independent and 29 coherent fits) and
28 have three or more (four independent and zero coherent fits).
Zero prey tracks had every mark within 1 ms of a different-emission
mark in the same archived surface cell.

## Sensitivity

Each fit recalibrates on the other dives. All settings recover at
least 90% of credited surface controls in each evaluated dive.

| Sound speed (m/s) | Pressure offset (s) | Credited surface fit | Prey independent / coherent | Bottom independent / coherent | Equal-dive prey reduction |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1,450 | 0 | 470/494 | 142 / 15 | 28 / 1 | 7.34 points |
| 1,500 | 0 | 470/494 | 280 / 29 | 51 / 2 | 14.77 points |
| 1,550 | 0 | 468/494 | 442 / 53 | 93 / 5 | 23.13 points |
| 1,500 | −0.040 | 470/494 | 280 / 30 | 51 / 2 | 14.72 points |
| 1,500 | +0.040 | 469/494 | 280 / 29 | 51 / 2 | 14.77 points |

Denominators remain 1,736 potential prey tracks and 680 bottom
tracks. At 1,450 m/s the reduction falls below the planned 10-point
benchmark. Across speeds the coherent prey count ranges from 15 to
53. Click coverage, surface geometry and the historical labelling
procedure can affect these compatibility counts. The four dives
belong to one previously studied encounter. Timing leaves prey
identity and the physical origin of each echo unresolved.
Independently timed arrivals from raw audio and pressure on new
tags would let a reviewer check the alternative assignments.

## Coverage and replay

Use the three native MAT files and SHA-256 digests listed in
the [plan](../../experiments/coherent-surface-alias/plan.md).
The [Dryad v1 release](https://doi.org/10.5061/dryad.tqjq2bvwg) is
CC0 1.0, deposited by Pernille Tønnesen. Credit Pernille Tønnesen,
Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen for
[the study](https://doi.org/10.1098/rsbl.2020.0134).
Replays use Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2.
Both scripts set the thread limits before loading the libraries.

    python -I -X utf8 experiments/coherent-surface-alias/run.py <input-dir>
    python -I -X utf8 experiments/coherent-surface-alias/check.py <input-dir>

The scorer reports eligibility, thresholds, sensitivity counts,
rates and deletion values. Pass --details and a path outside the
checkout to save cell-level flags, misses and compatible offsets.
The checker independently reads the MAT cells, computes pressure
by scalar interpolation and enumerates alternative paths without
importing the scorer. It reproduced the [primary counts](../../experiments/coherent-surface-alias/primary.json)
for 2,910 tracks in four dives, the equal-dive reduction and every
deletion.
