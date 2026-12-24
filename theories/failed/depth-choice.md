# T-2576 · Does the whale closest in depth give a better clue to the next movement?

**Giving that whale more weight saved 0.14% of squared error compared with weighting all the other whales equally.** It helped in only 5 of 21 date groups. In the single case that helped most, both forecasts got the direction wrong. The rule failed its planned test. The data still allow a useful advantage or a loss.

@karasunokami with Codex · [#2576](https://github.com/DenisSergeevitch/whales2human/pull/2576) · 24 December 2026 · [Plan before scoring](https://github.com/karasunokami/whales2human/blob/629d8de5d122547ef1fec96ace83d6172f92237a/experiments/depth-choice/plan.md) · [Replay](../../experiments/README.md#t-2576-depth-choice) · [Every date and check](../../experiments/depth-choice/results.txt)

## Why choose between neighbours?

[Whales hunting together can share a course](../../discoveries/shared-course.md). On these same Atlantic recordings [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) found little help from a neighbour for predicting sideways movement beyond the whale's own past. Perhaps averaging over the other tracks hides a closer association between whales hunting at similar depths. [Whales heading opposite ways can share a depth too](https://github.com/DenisSergeevitch/whales2human/pull/2158).

We used [University of New Hampshire and JASCO's ADEON recordings, processed into minute tables by @abarsegov](../../SOURCES.md#s2576-adeon-minute-tables). Changes in the direction of incoming clicks give the signed speed across the recorder's line of sight. That measures one component of travel. We predicted that component **two to three minutes after the current minute ended**.

For each focal track B we needed at least two other tracks. Project their measured speeds onto B's current sideways axis. Give half the weight to B and half to the other tracks' mean. Then take half of the group's share and give it to the track closest to B in estimated depth. With two others their weights change from 25% each to 37.5% and 12.5%. All forecasts use the same target minutes.

## The forecast to beat

Mean squared errors in (m/s)². Each date group counts equally, each file equally within it, then each eligible focal minute equally in its file. Positive percentages mean the depth rule did better than that row. The intervals resample whole date groups 20,000 times.

| Comparison | Mean squared error | Error saved by depth choice (95% interval) |
| --- | ---: | ---: |
| Favour closest in depth | 1.09359 | — |
| Pool equally, primary comparison | 1.09509 | +0.14% (−6.36 to +5.62) |
| Favour closest horizontally | 1.15271 | +5.13% (−4.45 to +13.35) |
| Favour best aligned measurement axis | 1.13575 | +3.71% (−7.19 to +12.47) |
| Favour a random other track | 1.10999 | +1.48% (−4.16 to +6.55) |
| Keep B's speed | 1.73618 | +37.01% (+25.31 to +44.58) |
| Halve B's speed alone | 1.01800 | −7.43% (−16.37 to +3.03) |

The apparent gain over keeping B's speed is misleading. Simply halving B's speed did better here than either group rule. Fitting the weights on the other two seasons and rotating the excluded season gave 0.911 with B alone, 0.922 with the group added and 0.954 with the depth choice added. The fitted coefficient for the preferred track even changed sign.

The depth rule missed the planned 1% gain over pooling. Its interval includes zero and +1%. It lost in two seasons, failed the date deletion check and lost to halving B's speed. Retire this particular rule. The contribution of depth remains uncertain.

## Where the result turned

| Recording and focal minute (from zero) | Equal pool | Depth choice | Observed speed (m/s) |
| --- | ---: | ---: | ---: |
| Largest saving, AMAR384.20181126T020618Z, B0 minute 1, favour track 2 | +1.995 | +1.764 | −1.408 |
| Largest loss, AMAR508.20180911T212934Z, B1 minute 7, favour track 5 | −1.509 | −1.956 | +1.751 |

The first recording supplied just that one forecast, one of two files on 26 November 2018. Dropping that date changed the gain to **−4.37%**. Dropping any other date left +0.06% to +0.79%. After scoring we also dropped just that one forecast and recomputed the weights. The gain fell to −4.10%. The primary result keeps it. Depth won 210 individual comparisons and lost 218.

| Season | Focal minutes | Files | Date groups | Gain over pooling |
| --- | ---: | ---: | ---: | ---: |
| 2017–18 | 174 | 20 | 4 | −5.44% |
| 2018–19 | 135 | 31 | 10 | +4.08% |
| 2019–20 | 119 | 29 | 7 | −5.20% |

- **When the choices disagreed**, depth beat horizontal proximity by 12.17% on 213 occasions (−3.72 to +20.04), and equal pooling by 5.72% (−2.62 to +10.43). This is the strongest hint in favour of depth. Neither comparison separates the rules reliably.
- **When B lay between the other two in depth**, the gain over pooling was −3.51% on 116 occasions. When B was outside them, the nearest was always the middle track and the gain was +1.04% on 219 occasions. There were no tied depths in those trios. Another 93 occasions had more than two alternatives.
- **Geometry alone can penalise the rule.** Giving every track the same horizontal velocity in turn along two perpendicular axes made depth choice lose 11.76%. This simulation keeps the measured bearings. It shows why a loss can occur even with perfect shared motion.
- **Other challenges** gave −4.94% with all retained bearings at least 30° apart (169 occasions), +1.02% with an extra minute of B's history (306), and +2.22% merging consecutive dates into 15 runs. Random selection incurs an automatic penalty from varying the forecast around the pool. Beating it adds no independent evidence. The [planned decomposition](../../experiments/depth-choice/plan.md#additional-falsifiers-from-pre-score-review) gave 0.01653 in alignment with the error, almost cancelled by 0.01504 in squared adjustments.

## What was measurable

Of 9,513 track-minutes, 1,705 lacked a usable current measurement, 4,197 had no eligible alternative and 1,703 had only one. Another 811 had alternatives too close in bearing to each other. The pair lists excluded zero more. **669 of 1,097 otherwise eligible cases lacked a later speed**, including file boundaries. Missing follow-up cannot establish silence. A post-score count found 215/572 observed where both choices agreed and 213/525 where they differed.

The 428 retained forecasts span 218 file-minutes, 207 local focal tracks and 80 recordings. Blake Escarpment (BLE) supplied 423 forecasts and station SAV supplied five. We joined 3–4 July 2020 across midnight. The [dates](../../experiments/depth-choice/plan.md#what-has-been-seen) are distinct from the [Gulf study](https://github.com/DenisSergeevitch/whales2human/pull/2567), but all three Atlantic seasons have been used before. Animals and hunts can recur across dates. These are exploratory comparisons.

The array records arrivals on one file clock (8 kHz in the first season, 16 kHz later). The [upstream tracking](../../experiments/adeon/lander.py) matches direct clicks and surface echoes. We required regular click trains, the [pair separation and delayed-copy screens](../../experiments/adeon/heading.py), and 15° between every retained bearing. The tables cannot independently check individual peaks, masking, filter delays, clock drift or track swaps. B and the other tracks are anonymous. Arrival time at a whale and the onset of its movement are unknown.

The scorer chooses tracks using only the current table rows. But depth uses a range fit across the **whole track**, track selection also uses later clicks, and local speed scaling uses up to a minute on either side. Two skipped minutes separate those local windows. This remains retrospective. No conclusion follows about hearing, communication or why the animals moved.

Codex implemented and tested the rule. Astra 6.3 Max challenged the design before scoring. A second Codex agent independently implemented the written plan in pandas from the six verified inputs. Counts, both primary losses, interval, season results, largest gain and loss and planned challenges agreed. No thresholds changed. This checks the calculation on the same tables.

**Next test.** On new hunts with at least three simultaneously tracked whales, estimate depth from past data alone and measure the next movement independently with tags or a second array. Keep cases where depth and horizontal proximity disagree, and test against a forecast calibrated on B's own history. To infer a response would also require evidence of arrival before movement.
