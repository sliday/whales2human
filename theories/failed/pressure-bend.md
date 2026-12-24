# T-2475 · Following the second whale when regular clicking breaks off

**Uneven spacing on tag A did not improve the forecast of a change in vertical speed on B.** On 714 forecasts the mean squared error was 0.03756 from B's history, 0.03911 with context from both tags and **0.03934** with the unevenness cue. The cue helped on 403 occasions and hurt on 311. The losses were larger.

There is a cost to requiring regular clicks through the outcome. It would exclude 177 forecasts. In those ten-second intervals B's depth strayed **44 cm** on average from a straight line, against **25 cm** in the 537 retained. The excluded intervals had larger mean bends on all five dates.

@Shalimov04 with OpenAI Codex · 2026-12-24 · [#2475](https://github.com/DenisSergeevitch/whales2human/pull/2475) · [plan before scoring](https://github.com/Shalimov04/whales2human/blob/1ea86016521d45b9833aaf1d87b5978dfe411427/experiments/pressure-bend-plan.md) · [replay](../../experiments/README.md#pressure-through-breaks-in-clicking) · exploratory.

## A forecast with follow-up through pauses

In [#1153](click-brake.md) pressure was read at click marks. Scoring needed B to keep clicking regularly. The authors proposed using pressure on a fixed grid. We did this on five pairs off Dominica. The first four dates were used in training there. These data cannot replace the separate 2018 and 2021 tests.

In each 40-second block A and B both had regular marks for the first 30 s. At second 30 we predicted how far B's depth at 35 s would deviate from the midpoint of its depths at 30 and 40 s. Use log(1 + distance in metres). We expected a larger bend after more uneven intervals on A from 10 to 20 s. This leaves ten seconds to account for a move already underway. B's own history includes its earlier bends, vertical speeds and click rhythm. Context adds A's movement and click history except the proposed cue and final dispersion. The timing control substitutes the cue from the preceding scored block in that direction, wrapping within date.

| Date | Both directions | B alone | Context | With cue | Rotated | Gain over context |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 140 | .041129 | .043621 | .043833 | .043916 | −0.49% |
| 2 Mar 2015 | 174 | .039289 | .040123 | .040067 | .040430 | +0.14% |
| 19 Mar | 56 | .032150 | .031345 | .032125 | .031384 | −2.49% |
| 31 Mar | 206 | .040810 | .043840 | .043822 | .043820 | +0.04% |
| 1 Apr | 138 | .034533 | .038841 | .038818 | .038830 | +0.06% |
| Four groups | 714 | .037560 | .039107 | .039336 | .039264 | **−0.59%** |

We held out 31 March and 1 April together and each other date in turn. Give directions, then dates within group, then groups equal weight. Adding the cue cost 4.73% against B alone. We required a 1% saving against both forecasts, a win against rotation and a saving against context in every group. The fitted slope per training SD was +.01577, +.01316, +.01661 and +.00038 respectively. Across individual rows the mean decrease in squared error on wins was .00102 and the increase on losses .00150.

## What regular follow-up would leave out

Only for this comparison, pool individual rows and split the **same predictions** by how B's next marks turned out. A regular follow-up needs ≥6 marks over ≥6 s, finite listed depths and internal gaps from .25 to 1.5 s. The two counts in each cell below use A's cue below and at or above the training median.

| Date | Regular, low / high | Bend (m) | Other, low / high | Bend (m) |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr | 50 / 63 | .264 | 16 / 11 | .432 |
| 2 Mar | 64 / 69 | .285 | 23 / 18 | .479 |
| 19 Mar | 20 / 22 | .275 | 6 / 8 | .343 |
| 31 Mar | 72 / 76 | .237 | 29 / 29 | .489 |
| 1 Apr | 66 / 35 | .223 | 24 / 13 | .351 |
| Pooled | 272 / 265 | .255 | 98 / 79 | .438 |

Regular follow-ups gave .031142 → .031316 with the cue. The others gave .070686 → .070480. Neither saving reaches 1%. The other intervals can include missing detections, very fast trains or actual pauses. We cannot tell which occurred from a gap. Conditioning on the continuation of regular marks would change which movements we measured. This does not explain the earlier result on other dates.

## Attempts to break the result

- Of 7,018 directed grid positions, 6,250 lacked the required histories, 52 failed the shared-delay screen and two failed the pressure guards. All 714 remaining outcomes were observed. They cover 357 blocks, with the two directions kept together.
- Leave out one group's scores without refitting and the gain over context ranges from −0.84% to −0.11%. Without the largest group, 31 March and 1 April, it is −0.81%. Moving the second clock −2 s gave −0.50% on 705 rows with one missing outcome. +2 s gave −0.86% on 712. A stronger shared-delay screen gave −0.40% on 602. The cue still lost.
- Truncating click and pressure files at decision time preserved all primary histories. A second program by the same agent read the sources independently, found delay clusters by sorted spans, sampled pressure in centiseconds and solved penalized least squares with extra rows. It matched all four counts, scores and the follow-up split. It counted 50 other bins with too few marks, then 86 with too short a span and 41 with an outlying gap.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) listing times from the Marques supplement and Dominica teams, [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 pressure and [S1821W](../../SOURCES.md#s1821w-wear-estimates) attachment estimates. We used [#429's correction](next-click.md#a-clock-that-is-11-seconds-off) for 091a. A and B are two tag records. Shared detections can survive a veto and a missing mark can make a train look uneven. Neither arrivals nor echo paths identify a listener here. Common prey could change both movement and rhythm.

Retire this warning. Keep continuous pressure through irregular follow-up. For a new test, combine it with independently localized arrivals and prey tracks on unused encounters.
