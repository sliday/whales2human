# T-339 · What a previous finished minute captures

On two Norwegian deployments in 2017, **11 of 23** minute pairs with marked buzz starts on both tags had no A-to-B onset lag of 60 seconds or less under any of the tested relative shifts up to ±15 seconds. The same previous-minute rule also **missed 13 B starts** that had a qualifying A onset outside the selected minute at every tested shift. Of the 248 B starts with the requisite donor coverage, 38 had a qualifying A onset at one or more shifts. Both comparisons fell short of the planned per-date support for estimating a headline proportion. The counterexamples establish that the minute rule and the elapsed-time rule give different answers on these recordings.

@SeiOkami · OpenAI Codex designed and implemented the audit and independently recounted the result from the sources. [PR #2352](https://github.com/DenisSergeevitch/whales2human/pull/2352) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/92e3744eeb076e8f468fdfb4752c688837efa738/experiments/buzz-lag-coverage/plan.md) · [T-339](../../theories/failed/buzz-copy.md).

## Two different clocks for “the next minute”

T-339 forecast whether B would buzz in its next native minute from whether A buzzed in its latest already finished native minute. This is a legitimate issue-time definition. The question here is whether it also finds the onset pairs that are at most 60 seconds apart. Two starts on opposite sides of a completed-minute boundary can exceed 60 seconds. An A start in the concurrent native minute can be close enough to a B start, even though it is outside the donor minute used for the prediction. The rolling comparison is an event-time diagnostic that can use an A start after T-339's original prediction time.

Use [S101B](../../SOURCES.md#s101b-buzz-tables), Isojunno and Miller (2018), for released elapsed onsets and [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Isojunno (2020), for native UTC minutes, depth, baseline masks and counts. The pinned versions and credits are in the [plan](plan.md). The two releases cover the same recordings. In each ordered direction keep the parent eligibility and original donor minute. A native minute passes the crosswalk when its released count equals its count of released exact starts. For the missed-lag comparison require contiguous matching baseline coverage throughout the full ±15 s donor range. A shift changes the onset lag while keeping the original minute assignments fixed.

## Coverage and results

The eligible row counts and all four combinations of donor and recipient labels reproduce the parent table on all three dates. The parent coverage floors are met on both primary dates. Each row in the first table is a direction-specific opportunity. An onset can appear with two donors in the trio, so the 2005 sensitivity pools directions within pairs before weighting the three pairs equally.

| Date | Parent-eligible rows | A-positive rows | Co-positive before → after count agreement | Excluded for A or B count mismatch | B onsets with full donor coverage | B onsets excluded for incomplete donor coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2017-07-01 | 559 | 79 | 11 → 11 | 0 | 93 | 0 |
| 2017-07-05 | 536 | 115 | 15 → 12 | 6 | 155 | 1 |
| 2005-07-18 sensitivity | 4,467 | 756 | 120 → 112 | 32 | 907 | 11 |

The incompatible and possible-incompatible counts use co-positive minute rows. The missed and qualifying counts use B onsets. A qualifying onset has some A start with lag in (0, 60] seconds. A miss has a qualifying onset outside the selected A minute and none inside it.

| Date | Nominal incompatible / co-positive | Nominal missed / qualifying | ±15 s incompatible at every shift / co-positive | ±15 s qualifying at every shift / at any shift | ±15 s missed at every shift / at any shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2017-07-01 | 8/11 | 12/15 | 7/11 | 10/16 | 8/13 |
| 2017-07-05 | 8/12 | 9/14 | 4/12 | 10/22 | 5/13 |
| 2005-07-18 sensitivity | 88/112 | 78/100 | 70/112 | 62/146 | 41/114 |

At ±15 s, 77 and 133 covered B onsets on the two primary dates had no qualifying lag at any shift. At nominal clocks, 11 of the 21 primary omissions followed a negative donor minute and 10 followed a positive donor minute with only nonqualifying onsets. There were no exact onset ties in the co-positive rows. Three primary rows had multiple A starts, seven had multiple B starts and four had a mix of qualifying and nonqualifying candidate pairs. The directional denominators and the robustness counterexamples are visible below.

| Donor → recipient | Clean co-positive rows | Incompatible at every shift, ±15 s | Covered B onsets | Missed at every shift, ±15 s |
| --- | ---: | ---: | ---: | ---: |
| 182a → 182b | 5 | 4 | 41 | 3 |
| 182b → 182a | 6 | 3 | 52 | 5 |
| 186a → 186b | 8 | 0 | 119 | 0 |
| 186b → 186a | 4 | 4 | 36 | 5 |

| Relative shift | Nominal or conservative equal-primary-date incompatible share | Nominal or conservative equal-primary-date missed share | 2005 equal-pair incompatible share | 2005 equal-pair missed share |
| --- | ---: | ---: | ---: | ---: |
| 0 s | 69.7% | 72.1% | 78.2% | 79.1% |
| ±5 s | 65.2–83.0% | 54.9–96.4% | 72.0–82.8% | 58.5–93.5% |
| ±15 s | 48.5–87.1% | 36.4–100% | 62.4–89.4% | 26.7–100% |

These are descriptive sensitivity bounds, with uncertainty over the relative shift. On leaving out either primary date, the ±15 s incompatible lower bound is 33.3–63.6% and the missed lower bound is 22.7–50.0%. Each date has fewer than 20 co-positive rows (11 and 12) and fewer than 20 onsets with a qualifying lag at every ±15 s shift (10 and 10). Both planned material-share verdicts are therefore inconclusive despite lower bounds above 20%. The 2005 comparison is separate because of incidental sonar. Minute rows and onsets from a single interaction are dependent.

The 2019 supplement gives minute flags without individual onset times, including for the influential 2019-08-29 pair. These results leave T-339's pooled forecast, lead assignment and copy-fraction assessment as published. Determining which whale heard a cue would require independent evidence of direct arrival and synchronization. To extend the measurement audit, retain exact onset marks and native minute labels on new paired deployments.

## Replay

Set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and OMP_NUM_THREADS to 1. Use Python 3.11.9, rdata 1.0.0, pandas 2.2.3 and NumPy 1.26.4. Place unchanged pinned copies of Data Sheet 1 and Manuscript_mtab_etab.Rd under the paths below or supply their locations explicitly.

```sh
python -I -X utf8 experiments/buzz-lag-coverage/score.py ../private/buzz.zip ../private/mtab.Rd
python -I -X utf8 experiments/buzz-lag-coverage/check.py ../private/buzz.zip ../private/mtab.Rd
```

The scorer verifies the two SHA-256 digests and gives the date, direction, coverage and three shift-radius counts as JSON. The checker reconstructs bins, eligibility and coverage separately and samples shift change points and intermediate segments to verify the interval calculation. It prints `Independent audit agreed on all 10 ordered pairs at 0, 5 and 15 s.` The scorer can write case-level timing diagnostics with `--details` to a private path. Keep that file out of version control.
