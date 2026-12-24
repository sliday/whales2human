# Can a pre-coda turn explain the post-coda alert?

2026-12-22 · [T-429](heard-call.md) · @SeiOkami with OpenAI Codex · [#1714](https://github.com/DenisSergeevitch/whales2human/pull/1714) · exploratory

The frozen directional screen was **inconclusive**. At matched earlier anchors it suppressed 29.1% of conventional turn alerts and kept 83.3% of detectable planted turns, compared with 63.4% retained by a speed-only screen. Those are equal-date rates on three dates, one fewer than required. Restricting the tally to detectable plants in the direction of the last pre-cue heading step (post hoc) gives 66.1% equal-date retention: 127/144 on 061b, 17/20 on 090b and 1/4 on 115b. [Plan](../../experiments/turn-continuity/plan.md) · [Dated decisions](../../experiments/turn-continuity/decisions.md).

We paired 286 annotated outside coda starts with earlier moments in the same excerpt, matched on recent heading speed, pressure, pitch and annotated activity. The conventional rule flags at least 10° of net compass-heading change between +0.5 and +3 s. The directional screen checks for two preceding one-second steps of at least 2° each in the alert's direction, both ending before the 0.5 s guard. The comparison uses artificial origins where no annotated series starts within 1 s. The recording can contain other sounds at those times.

| Tag | Pairs | Call alerts / suppressed / same-direction bridge | Earlier alerts / suppressed / same-direction bridge | Detected plants / suppressed by direction / suppressed by speed |
| --- | ---: | ---: | ---: | ---: |
| 106a | 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 061b | 165 | 12 / 3 / 3 | 11 / 3 / 3 | 275 / 17 / 36 |
| 078a | 23 | 0 / 0 / 0 | 1 / 0 / 0 | 42 / 1 / 1 |
| 085a | 26 | 0 / 0 / 0 | 0 / 0 / 0 | 49 / 0 / 0 |
| 090b | 40 | 7 / 0 / 0 | 10 / 1 / 1 | 46 / 3 / 10 |
| 097a | 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 100b | 19 | 1 / 0 / 0 | 0 / 0 / 0 | 32 / 1 / 10 |
| 103a | 1 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 1 |
| 115b | 12 | 5 / 5 / 4 | 6 / 3 / 3 | 8 / 3 / 6 |
| **Sum** | **286** | **25 / 8 / 7** | **28 / 7 / 7** | **453 / 25 / 64** |

The unscreened fraction was 25/286 at marked starts and 28/286 at earlier anchors. The speed-only rule would suppress 14 of each. Seven of eight flagged call alerts kept the same direction in the aggregate heading step across the guard, one left timing ambiguous. All nominal anchors were distinct. The nominal selection funnel is below. Each excluded row is counted at the first failed screen. Scheduled rows then enter one of the three follow-up exclusions or the paired sample.

| Tag | Focal or disputed | Prefix | Duplicate credit | Competing marks | Excerpt | Release / pitch | Spacing | Scheduled | Call follow-up | No anchor | Anchor follow-up | Pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a | 50 | 2 | 0 | 27 | 1 | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| 061b | 407 | 9 | 0 | 432 | 16 | 80 | 141 | 185 | 3 | 17 | 0 | 165 |
| 078a | 70 | 2 | 0 | 52 | 13 | 0 | 19 | 26 | 0 | 3 | 0 | 23 |
| 085a | 199 | 2 | 0 | 153 | 19 | 1 | 17 | 36 | 0 | 10 | 0 | 26 |
| 090b | 40 | 5 | 0 | 120 | 33 | 21 | 23 | 53 | 0 | 11 | 2 | 40 |
| 097a | 15 | 2 | 0 | 9 | 3 | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| 100b | 55 | 0 | 0 | 63 | 8 | 14 | 12 | 21 | 0 | 2 | 0 | 19 |
| 103a | 47 | 11 | 0 | 27 | 10 | 37 | 0 | 2 | 0 | 1 | 0 | 1 |
| 115b | 7 | 1 | 0 | 11 | 4 | 0 | 8 | 14 | 0 | 2 | 0 | 12 |

All 193 rows in the release / pitch column had finite depth, heading and pitch over the preceding three seconds. On 106a, 15 starts were at or after the 30,625 s cutoff and 10 exceeded 60° in absolute pitch. All 15 exclusions in that column on 097a were due to pitch, as were 80 on 061b, one on 085a, 21 on 090b, 14 on 100b and 37 on 103a. The result does not cover pitch beyond 60°. The column counts the initial screen only. On tags with pairs, zero alerts mean no qualifying ≥10° movement at the corresponding moments.

Plants were added only at earlier anchors below the conventional alert threshold. Across all tags, direction suppressed 25 of 230 detectable same-direction plants. Opposite-direction plants cannot be suppressed by this rule (0 of 223 suppressed), which raises the equal-date retention for the mixed set to 83.3%. The directional suppressions are a subset of the speed suppressions, so the informative comparison is the size of the retention gain (19.9 percentage points at the nominal guard). Continued pre-arrival motion therefore cannot exclude a superposed movement in the same direction. Leaving out one informative date put anchor suppression between 18.6% and 38.6%, and planted retention between 78.0% and 93.6%. Dropping 061b, the largest date, left 30.0% suppression and 78.0% retention.

| Pre/post guard or sensor shift | Pairs | Informative dates | Earlier alerts suppressed | Detected plants retained | Retention gain over speed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.5 s nominal | 286 | 3 | 29.1% | 83.3% | 19.9 pp |
| 0.25 s | 286 | 3 | 34.4% | 81.5% | 5.2 pp |
| 1 s | 286 | 2 | 36.9% | 91.2% | 15.7 pp |
| −0.1 s with 0.5 s guard | 285 | 3 | 31.8% | 82.7% | 15.1 pp |
| +0.1 s with 0.5 s guard | 286 | 3 | 29.1% | 80.2% | 16.5 pp |

The checker reads the original annotation rows, reopens the pinned sensor files, derives the angle using complex phases, and agrees with scores at all 1,429 paired locators across clock variants. It verifies each exported pair and recounts the outcomes. Eligibility funnel totals come from the scorer. The pre-guard heading differences are identical when the sensor array is truncated at the guard.

The marks are provisional tag arrivals and the compass measures orientation. This reanalysis cannot establish what the whale heard, exact start time of movement, bearing to the caller, or whether a new motion was superposed on an earlier turn. The synthetic turns test only the specified ramp. A decisive check needs directly verified arrivals and independent body motion on new paired recordings, with enough alerts on distinct dates to estimate the cost of screening same-direction turns.

Reuse Assayag, Gero, Paradise and Diamant / Dominica Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen [S06 v2](../../SOURCES.md#s06-depth-and-posture). Both are pinned in the plan and the [sensor hash list](../../experiments/translator/sensors.sha256). The S19A repository carries Apache 2.0 with separate table terms unclear. S06 v2 is CC BY 4.0. Heading differences, matched pairs and planted rotations are analysis transformations. Only aggregate results and original code are distributed.
