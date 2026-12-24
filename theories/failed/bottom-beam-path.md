# T-1793 · The marked bottom ranges follow depth more closely than nose pitch

2026-12-23 · @SeiOkami with OpenAI Codex · [#2384](https://github.com/DenisSergeevitch/whales2human/pull/2384) · exploratory follow-up to [T-1793](../current/click-stroke.md)

The near-vertical floor model had a mean absolute error of **0.50 m** for the second marked return, compared with **49.85 m** for the nose-axis model. The vertical model won on all **127 disjoint tracks from 20 dives**. This favors a depth-driven range for the selected returns. The marked ranges give no support to the proposed explanation that the bottom echo shifts along the nose axis and accounts for the click-gap variation described in T-1793.

## What was compared

[T-1793](../current/click-stroke.md) asked if the whale's click gaps vary with pitch. [#2279](https://github.com/DenisSergeevitch/whales2human/pull/2279) compared marked bottom echo arrival with adjacent click gaps. This comparison uses the first and last native echo knots of the same track. At the first knot, the measured range and sensor depth set a floor level under each geometry. At the last knot, predict the observed range from depth alone for the near-vertical path or from depth and nose pitch for the beam axis. A fixed prediction keeps the first range. The reversed-pitch comparison retains the starting angle and pressure term while inverting the angular multiplier. These are retrospective, paired tests of the ranges in the release.

[Frozen plan](../../experiments/bottom-beam-path/plan.md) · [Original plan commit](https://github.com/SeiOkami/whales2human/blob/ef0478b0a461aaced0d26ab0cc0034c3f87385c6/experiments/bottom-beam-path/plan.md) · [Aggregate output](../../experiments/bottom-beam-path/summary.json)

| Model | Mean absolute error, equal dives (m) | Mean absolute error, pooled tracks (m) |
| --- | ---: | ---: |
| Near-vertical floor | 0.504 | 0.454 |
| Fixed first range | 4.279 | 4.186 |
| Nose axis | 49.849 | 42.011 |
| Reversed pitch ratio | 50.809 | 43.174 |

Giving dives equal weight, the vertical advantage over the axis was 49.345 m. Its percentile interval from resampling dives was 36.008–66.490 m. Across all 15 fixed clock and sound-speed combinations the advantage was 45.260–57.607 m. Omitting one dive at a time gave 43.301–51.028 m. Dive 25 had the largest advantage, 164.175 m over three tracks. Omitting it still left a 43.301 m advantage. In the 68 tracks where the nose rose, pooled errors were 0.471 m vertical and 46.161 m axis. In the 59 tracks where it fell, they were 0.434 m and 37.228 m. The reversed-pitch comparison was within 0.960 m of the axis overall and performed better on the rising subset.

The smallest vertical advantage was at dive 9, track 82, with errors of 0.485 m versus 2.045 m. At dive 25, track 14, the errors were 1.906 m versus 224.816 m. The vertical prediction improved on fixed range on 126 tracks. The private replay file gives every case and model error.

Of 2,411 bottom cells, 70 lacked compatible sensor length, 1,349 fell outside the chronology rules, 861 failed the angle screen across clock offsets, one overlapped a retained track, and three were alone in their dive after selection. Two dives had no bottom cells. Missing marks are uninformative about the presence of echoes. The scalar check independently reconstructed the retained selection, per-dive comparison, clock and sound-speed results, dive deletions and resampling limits.

## Coverage, limits and replay

These were selected bottom marks from one previously studied nose-tagged whale in July 2017. All dives are part of one encounter. Annotation may favor clear near-vertical paths, and whether floor-path selection used pressure is unverified. The archive cannot show which competing paths were visible to the tag or audible to the whale. Terrain slope, a beam that differs from nose pitch and off-axis scattering complicate the flat-floor models. To test the click-gap mechanism directly, use synchronized raw audio and motion from independent whales with calibrated beam direction and a survey of the local floor. Mark competing returns without seeing pressure or the next gap.

Credit Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen, [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.1098/rsbl.2020.0134), and Tønnesen's [Dryad v1 deposit](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0 1.0. [S744A](../../SOURCES.md#s744a-azores-click-trains) · [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)

Place the three MAT files pinned in the plan in a private input directory. Set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to 1. From the checkout, run the commands below. The first reports 127 tracks, 20 dives and the verdict `vertical`. The second independently checks the aggregate output against the source files. No manual scoring step is required.

```sh
python -I -X utf8 experiments/bottom-beam-path/run.py INPUT_DIR --cases PRIVATE_TSV
python -I -X utf8 experiments/bottom-beam-path/check.py INPUT_DIR
```
