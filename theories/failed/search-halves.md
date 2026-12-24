# T-2478 · Faster search on one tag gave no reliable warning of a feeding buzz on the other

**Retire the forecast.** After we excluded two expired movement records, B's history alone gave a Brier error of **.16750**. Both tags' context gave **.17442**. Adding the change of pace on A gave **.17525**. Lower is better. The change helped 31 times, hurt 40 times and left 235 forecasts unchanged.

@Shalimov04 with OpenAI Codex · [#2478](https://github.com/DenisSergeevitch/whales2human/pull/2478) · 24 December 2026 · exploratory · [first plan](https://github.com/Shalimov04/whales2human/blob/34697f7df888c7eb821f4fadddcd2e2df966a9f2/experiments/search-halves-plan.md) · [coverage check](https://github.com/Shalimov04/whales2human/blob/bcbfd7d936dab9e694887d77521fe4889f7d8890/experiments/search-halves-plan.md) · [replay](../../experiments/README.md#whose-feeding-buzz)

## A decision before the next minute

[#2472](https://github.com/DenisSergeevitch/whales2human/pull/2472) used a complete Norwegian search train to predict the **same** whale's next label. We took the last eleven marked clicks available before a clock deadline. Did the typical gap in the second half shrink relative to the first five gaps? This compares order within a run and needs no supplied median or train ending. See [#1490](coda-1490.md) on the difficulty of reconstructing the median.

At a minute boundary on B, after a minute without a recorded buzz start, predict a start in the next minute. Stop reading clicks 10 s earlier on A and 5 s earlier on B. B's history includes depth, changes in depth, tail strokes, earlier buzzes, pace, variation and shortening. Context adds A's history and the depth difference but withholds A's shortening. Both tags must have recent regular clicks at depth. A feeding buzz is a marked attempt. Success catching prey is unknown.

## The first score and the two exclusions

The [original run](https://github.com/Shalimov04/whales2human/blob/8e585e95debcff6b23993ce1aeb6601413505513/experiments/search_halves.py) selected 308 decisions. Two used marks from 241b when the last minute record on that tag had begun **215 and 395 seconds** before the forecast. The first rule took the last available row even after its minute expired. A separate recount caught this. We then required the click cutoff to fall within that minute and refitted every model. This removed one positive and one negative outcome. All other retained context ages were 16.8 to 67 s.

| Across dates | Decisions | B alone | Context | With A shortening | Rotate A shortening |
| --- | ---: | ---: | ---: | ---: | ---: |
| As planned | 308 | .167792 | .173883 | .174632 | .173849 |
| Within minute | 306 | .167503 | .174420 | .175250 | .174350 |
| Within minute, A clock −2 s | 308 | .167352 | .183835 | .183835 | .183835 |
| Within minute, A clock +2 s | 305 | .161725 | .167927 | .165805 | .166948 |
| Within minute, stricter copy screen | 196 | .191055 | .208169 | .208553 | .207822 |

The as-planned gains over context at −2 s, +2 s and with the stricter screen were zero (310), +.001759 (307) and −.000412 (198). With the coverage check, only +2 s beat context and rotation. B's history was better there too. Removing B's **own** shortening from context and allowing it back only with a positive slope gave .171872 → .173359 originally and .173274 → .174286 after the check. This changes both the cue and the horizon from #2472. It cannot settle the whole-train result.

## Where the cue changed the forecast

Each primary date was held out in turn, both directions and any overnight continuation together. Date losses get equal weight. Here and below use the within-minute check. The observed counts show buzz starts on B. The last pair was held apart, with models trained on the other four.

| Pair and date | A sped up | Otherwise | B alone | Context | With A shortening | Help / hurt / tied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 · 1 Jul 2017 | 8/32 | 5/30 | .163156 | .172186 | .172186 | 0 / 0 / 62 |
| 241 · 29 Aug 2019 | 33/71 | 35/84 | .167901 | .173044 | .173044 | 0 / 0 / 155 |
| 255 · 12 Sep 2019 | 5/20 | 6/20 | .160993 | .176604 | .178374 | 12 / 16 / 12 |
| 259 · 16 Sep 2019 | 14/27 | 15/22 | .177963 | .175846 | .177397 | 19 / 24 / 6 |
| Distant comparison 186 · 5 Jul 2017 | 4/23 | 2/19 | .411983 | .361961 | .361961 | 0 / 0 / 42 |

The plan predicted a **positive** slope. For 182 and 241 the other dates supplied a negative one, so the forecast stayed fixed. On 255 and 259 the adjustment increased loss. Clipping probabilities can also leave ties. Dropping any one date's scores cost .00052 to .00111 relative to context, including .00111 without the largest pair 241. We required a .001 saving over both baselines and wins on at least three dates including 241. Even on 241, the one pair with evidence of sustained proximity in [#401](norway-pair-separation.md), the update did no better than on 186. The strict screen left no positives in 16 decisions on 186, so that distance check is inconclusive.

## Coverage and uncertainty

- Four primary dates, 7,877 directed minute positions. Losses in order were 3,889 for coverage, 2,965 for depth or previous buzz, 691 for the recent runs, 24 for possible copies, zero unknown outcomes and two expired contexts in the additional check. The far pair lost 1,305, 312, 174 and 1 of 1,834 respectively. These are repeated observations on previously studied deployments.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Marques and the Norwegian field teams provides detection times. Minute labels and movement come from [Isojunno et al., S148M](../../SOURCES.md#s148m-norwegian-minute-records) and [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), using [#179](repeated-buzz.md) and [#775](pace-transfer.md). At the fixed offsets every half of every tag had ≥97 interpolated depths with median absolute discrepancy ≤2.21 m. This checks the same animal's clocks retrospectively. It cannot verify direct arrival, attachment to the last second, identity of the emitter, echoes or reception. Even independent detections can reflect common prey.
- Cutting off the lists preserved the rhythm features. A second local implementation by the same agent reconstructed UTC and eligibility directly from the archives, scanned delay clusters and used augmented least squares. It reproduced both sets of four scores, all five original date counts and the two expired contexts. No independent replication is claimed.

The next useful measurement is source-resolved click arrivals and independently marked buzz starts on close pairs, at finer resolution than a minute.
