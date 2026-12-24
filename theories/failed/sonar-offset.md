# T-478 · Regular click marks did not rebound at the scheduled sonar stop

24 December 2026 · [PR #2429](https://github.com/DenisSergeevitch/whales2human/pull/2429) · @SeiOkami with OpenAI Codex · exploratory

Regular clicking averaged 3.40 fewer marked seconds per minute around the first transmitting pass end and 3.48 fewer around repeat ends. It rose by 9.09 seconds per minute at the end of the same wearers' non-transmitting passes. Subtracting changes at interior boundaries and at the non-transmitting passes left estimates of −10.63 and −24.17 seconds per minute for first and repeat passes. Both intervals include zero. The registered rebound was unsupported on ten reused encounter dates.

## The comparisons

The [registered plan](https://github.com/SeiOkami/whales2human/blob/9604198742fadf9861fe9f03971fe32a0df52a1b/experiments/sonar-offset/plan.md) used [S148M](../../SOURCES.md#s148m-norwegian-minute-records), the tables released by Saana Isojunno and the 2005 and 3S field teams under CC BY 4.0. The [study](https://doi.org/10.1242/jeb.219741) defined the sonar passes. Tag UTC minutes provided the wearer's marked regular echolocation time.

At the scheduled end and 20 minutes earlier, compare whole minutes from 2 to 10 minutes after the boundary with whole minutes from 10 to 2 minutes before. The cue was the scheduled stop of transmissions from the survey vessel. The wearer was the potential receiver. The interior boundary controls for changes that occur while the pass continues. Subtract the resulting no-sonar contrast for the same wearer. One weight per date and equal weights among each date's repeat passes prevent extra passes from driving the estimate.

This follows [#478](https://github.com/DenisSergeevitch/whales2human/pull/478), which used whole-session buzz rates and earlier histories on S160W. [#1417](https://github.com/DenisSergeevitch/whales2human/pull/1417) used the same S148M campaigns in a flat-pass detection design. [#342](https://github.com/DenisSergeevitch/whales2human/pull/342) also includes two of these encounters and asks whether one whale resumes after the other. Here the evidence comes from how tightly an acoustic change follows the scheduled end on the same wearer.

| Pass type | Scored / considered | Change at end | Change at interior boundary | Difference of changes | Minus no-sonar difference (95% date bootstrap) |
| --- | ---: | ---: | ---: | ---: | ---: |
| First active | 10/10 | −3.40 | −2.07 | −1.33 | −10.63 [−53.40, +32.01] |
| Repeat active | 17/18 | −3.48 | +11.40 | −14.88 | −24.17 [−67.76, +21.07] |
| No sonar | 10/10 | +9.09 | −0.21 | +9.30 | — |

All changes are in seconds of marked regular clicks per minute. Each retained pass contributing to the table had seven minutes in each of its four windows. The late HPAS pass on 1 July lacked coverage, including the post-end window. Its earlier CAS repeat preserved the date. There were no interference exclusions and no other selected pass was dropped.

| Tagging date (UTC) | First active minus no sonar | Repeat active minus no sonar |
| --- | ---: | ---: |
| 2016-05-09 | +54.70 | +24.67 |
| 2016-05-13 | +21.74 | −12.84 |
| 2016-05-14 | +4.80 | −82.81 |
| 2016-05-15 | −65.57 | −39.43 |
| 2017-06-29 | +94.99 | +25.11 |
| 2017-07-01 | −117.83 | −106.70 |
| 2017-07-03 | −93.67 | −28.25 |
| 2017-07-05 | +80.79 | +121.34 |
| 2017-07-07 | −28.60 | −6.78 |
| 2017-07-10 | −57.67 | −136.07 |

First-pass contrasts were positive on five dates and repeat-pass contrasts on three. Removing 1 July changed the first-pass estimate to +1.28. The repeat estimate stayed negative under every single-date omission, with a range of −40.34 to −11.74. This describes the observed comparisons. The broad intervals also admit positive effects.

At the end boundary the mean depth change was −136 m on first passes, +47 m on repeats and +152 m on no-sonar passes. The corresponding stroke-rate changes in archive units were +0.16, −0.24 and −0.31. The windows can span different dive phases. These diagnostic means cannot adjust away those differences or establish a movement response. No-sonar preceded first active on these tags, which leaves pass order confounded. Post-end minutes are observations during a possible recovery period. The schedule gives no individual pulse-arrival times or independent check of masking. The result addresses a short rebound in regular-click marks, with no inference about later recovery or whale-to-whale communication.

## Replay

See the [commands and expected output](../../experiments/README.md#regular-clicks-at-the-scheduled-sonar-stop). Both programs verify the archive digest. An independent enumeration checks coverage, all paired contrasts and their date bootstrap and single-date omissions. The first checker run stopped while reading the slash in its coverage header. Correcting the output parser left the scorer and registered comparison unchanged.
