# T-1951 · Does one whale approach the depth of a faster click train?

@loglapa with OpenAI Codex · [#1951](https://github.com/DenisSergeevitch/whales2human/pull/1951) · 23 December 2026 · [T01](dive-intention.md) · [Replay](../../experiments/README.md#gulf-layer)

**The planned comparison was unscorable.** On the June Gulf pair only one decision time passed both history screens. Allowing gaps gave 53 comparisons across ten run pairs. The faster marks preceded **1.24 m less** approach than matched controls after accounting for prior motion. A minute of clock uncertainty changes even the sign. Retire the sparse forecast. The listener question remains open.

## One encounter and two uncertain clocks

All views of 14–15 June 2003 local belong together, including the plotted dives and clock checks in [#180](../failed/gulf-click-clock.md), [#1001](../failed/gulf-wear-limits.md), [#1012](../failed/gulf-dive-order.md) and [#1627](../failed/broken-clocks.md). These reports informed the [plan](../../experiments/gulf-layer-plan.md) (cf352a8c2). The pair is new to our series of tests, but these deployments have been studied in this repository. No fitting or independent date. Unlike [#347](../failed/buzz-turnback.md), continued travel counts and no buzz label is assumed.

| [Marques supplement S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) | Rows / distinct times | First–last elapsed s | Assumed local wear |
| --- | ---: | ---: | --- |
| sw03_165a | 50,517 / 50,517 | 11522.36–57458.20 | 13:35–06:19 |
| sw03_165b | 81,535 / 81,511 | 543.73–57782.83 | 13:38–06:05 |

Both exploratory. All times within nominal limits. Credit SWSS field, DTAG and annotation teams. Wear bounds from [Madsen et al. via #1001](../../SOURCES.md#s400m-air-gun-timing), shared airgun window from [Miller et al. via #180](../../SOURCES.md#s174g-gulf-trio). [Ward via #180](../../SOURCES.md#s180c-gulf-clocks) puts a at 16:06, incompatible with retaining all marks under stated wear. The chart and list could cover different click classes. Neither dive order nor shared detections establish the relative clock. Excluding 17:01–19:01 cannot remove lingering effects or shared prey.

These are depths at detections. No continuous pressure or waveforms here to check uninterrupted wear, echoes, missed or copied clicks, clipping, caller identity, sample timing, filtering, drift or direct paths. Even an apparent lead cannot settle arrival before movement. Zero verified listener cases.

## What survived

At each 30 s boundary compare the last two median gaps on A. A drop of at least 10% predicts B closes more distance to A's current layer over 30 s than when gaps stay level or grow. Subtract closure under continuation of B's previous displacement. Compare residuals within run pair and phase, matching depths, past motion, B pace, earlier A pace and time. The baseline predicts zero difference. Control selection can use later comparison windows, so this is a retrospective contrast. The script checks decisions with later bins removed.

Of 1,971 times per direction, 245 intersected exposure and 1,725 others lacked qualifying joint history. At 21:45:30 a was fast and b intermediate. No control, no follow-up comparison, no estimated zero. Every planned alternate clock also produced zero matches.

A [post hoc coverage bound](../../experiments/gulf-coverage.md) shows
why even a wider search over fixed whole-second clock offsets cannot
meet the minimum. At most ten joint histories can line up on any one
grid, allowing at most ten matches across both directions. The plan
requires 30. The same audit found that both June depth catalogue
entries include links with 2002 filenames. We used neither file.

After seeing this failure we recorded a [coverage sensitivity](../../experiments/gulf-layer-sensitivity.md) (24100b818, committed after the exploratory calculation). Keep ten marks per bin but allow disconnected trains and endpoints up to ten seconds stale. Of 1,726 times outside exposure, 1,251 failed history and 101 more lacked 30 m separation.

| A → B | Fast / intermediate / controls | Unmatched fast | Lost fast / control follow-up | Complete | Positive | Mean m per match |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| a → b | 36 / 152 / 186 | 11 | 1 / 2 | 22 | 13 | +3.04 |
| b → a | 47 / 144 / 183 | 16 | 0 / 0 | 31 | 18 | −1.15 |

For example, a → b at 20:04 versus 20:08:30 missed by 18.29 m despite a prior +8.57 m contrast. A majority of positive differences (31/53) coexists with large misses. Weighting each run pair equally as planned gives −1.24 m against the required +1 m. The same contrast one bin earlier was +1.23 m. Dropping one run pair spans −2.65 to +0.69 m. Runs split at gaps over three minutes and can share animals, dives and overlapping windows. No between-date uncertainty can be estimated.

| Run IDs a/b | Matches | Extra approach m | Prior m |
| --- | ---: | ---: | ---: |
| 1/4 | 4 | −18.61 | 10.03 |
| 3/6 | 1 | −5.16 | 2.62 |
| 4/7 | 5 | −9.44 | −3.07 |
| 5/8 | 6 | 7.54 | −3.21 |
| 6/9 | 10 | 11.46 | 6.96 |
| 7/10 | 4 | 1.18 | −4.67 |
| 8/11 | 4 | 7.31 | −2.29 |
| 9/13 | 9 | −4.70 | 3.64 |
| 10/14 | 8 | 1.78 | −1.54 |
| 11/17 | 2 | −3.76 | 3.85 |

## Does the assumed alignment matter?

Recompute eligibility and matches at each origin. As an additional diagnostic count matches retaining direction and both local decision times, then strict sign reversals among them. These need not use the same marks.

| Shift a (s) | Matches / run pairs | Mean m | Retained / reversed |
| ---: | --- | ---: | --- |
| −60 | 56 / 9 | +0.51 | 8 / 3 |
| −1 | 48 / 9 | −0.92 | 42 / 1 |
| +1 | 53 / 10 | −1.78 | 44 / 0 |
| +60 | 56 / 9 | +1.70 | 7 / 4 |
| −600 | 56 / 9 | +4.28 | 4 / 4 |
| +600 | 33 / 9 | −2.12 | 2 / 0 |
| +9060 | 47 / 11 | −1.04 | 2 / 1 |

A ten-minute decoy beats nominal alignment. Changing clocks changes selection substantially. Neither attraction nor avoidance follows. On independent dates with continuous synchronized audio and pressure across dives, verify distinct wearers, identify emissions independently and bound direct arrivals against movement onset. Repeat the planned contrast with pressure sampled at fixed times, retaining pre-arrival and displaced controls.
