# Whales that hunt together hunt at similar depths, at one site

Sperm whales in a group keep [one course](shared-course.md) while they hunt. **At any one minute they also hunt at similar depths.** This held in the season we had set aside for the test, but [there it may be a matter of range alone](#is-it-only-the-range). In the two seasons before, it is not. A drift towards the depth of its neighbours [failed](group-keeps-course.md) in a third season.

Owner @abarsegov, with a Claude Code agent. [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257), builds on the shared course. The plan came first, but its forecast [looked ahead](#the-forecast-does-not-settle-it), so read that part as exploratory. Four of the seven test deployments met the [entry rule](../experiments/adeon/heading-plan.md#outcome-2026-12-22). Nearly all data come from one of them.

![Depths of two whales correlate at 0.35 to 0.4 in the same minute and not at all after two hours. Whales in different recordings can be the same animal. Movement towards the neighbours' depth is weak and its intervals mostly include zero.](../experiments/adeon/depth.png)

## Result

A seafloor lander hears each click directly and again after it bounces off the surface. The delay gives the depth. We looked at 2018-2019 first, froze the [plan](../experiments/adeon/vertical-plan.md), code and coefficients, then scored 2019-2020 once.
Before scoring we knew one number about test depths: the median depth difference of a pair, 121 m.

| | 2018-2019, exploratory | 2019-2020, plan fixed first |
| --- | --- | --- |
| Correlation of depths, same minute | +0.40 (0.18 to 0.64) | **+0.36 (0.15 to 0.79)**, 1,818 pair-minutes on 30 station-days |
| Same, without the heaviest day, 15 June 2020 | | +0.21 (0.13 to 0.34) |
| Same minute, after removing what range explains | +0.37 (0.16 to 0.60) | +0.19 (0.04 to 0.54) |
| **Beyond strangers at [the same range](#is-it-only-the-range)** | **+0.42 (0.20 to 0.65)** | **+0.14 (-0.13 to 0.55)**, without 15 June 2020 -0.01 (-0.16 to 0.10) |
| Whales in recordings 2 to 4 hours apart | -0.02 | +0.04 (-0.09 to 0.24) |
| Neighbours' depth and a whale's next two minutes, given its own depth and movement, as planned | +0.08 (-0.01 to 0.15) | +0.13 (0.06 to 0.26), 656 forecasts on 17 station-days |
| Same, with nothing from the future | +0.03 (-0.08 to 0.13) | +0.13 (0.06 to 0.25), 629 forecasts on 16 station-days |
| Error removed from the forecast, planned and then strict | 0.7% (-0.9 to 1.9), 0.0% (-1.6 to 1.3) | 1.7% (0.8 to 3.0), 1.5% (0.9 to 2.6) |
| Neighbours' vertical speed, same test | -0.01 (-0.11 to 0.12) | +0.08 (-0.08 to 0.30) |

Intervals are 95% and resample station-days. **One day, 15 June 2020, supplies about half of the correlation.** [Every whale and minute](../experiments/adeon/vertical-minutes.csv), [every pair](../experiments/adeon/heading-pairs.csv), [every recording](../experiments/adeon/vertical-recordings.csv), [every strict forecast](../experiments/adeon/vertical-forecasts.csv), [checksums of the audio](../experiments/adeon/test-files.csv).

**How long it lasts we cannot say.** Depths in recordings less than an hour apart are alike too (+0.37), and at one to two hours still a little (+0.21), but those can be the same whale heard again. Only within one recording do we know that there are two.

**One prediction failed.** We expected the neighbours' vertical speed to be useless within ±0.2. The interval reaches 0.30, so that question is open.

## Is it only the range?

Whales of a group are often about equally far from the lander. If depth goes with range, for example because deep whales are heard further away, then any two whales at those ranges share a depth. We had removed a parabola in range. @yesetsissenov asked for more: compare with whales from **other days at the same ranges**.
[`same_range.py`](../experiments/adeon/same_range.py) puts two such strangers, from two different days and within 10% of the ranges, in the place of each real pair.

| Season | Real pairs | Strangers at the same ranges | Real minus strangers |
| --- | --- | --- | --- |
| 2017-2018, scored later under [its own plan](group-keeps-course.md) | +0.24 | +0.01 | **+0.23 (0.16 to 0.57)** |
| 2018-2019, exploratory | +0.41 | 0.00 | **+0.42 (0.20 to 0.65)** |
| 2019-2020, the planned test | +0.35 | **+0.21** | +0.14 (-0.13 to 0.55) |
| 2019-2020 without 15 June 2020 | +0.20 | **+0.21** | -0.01 (-0.16 to 0.10) |

**So the planned test does not show a shared depth beyond range.** Without its heaviest day nothing is left. The two other seasons do show one, and there range explains nothing. But one of them was used for exploring, and the other belongs to a pull request that is still open. We do not know why depth goes with range in 2019-2020 only. **These comparisons were made after all three scores**, so a shared depth beyond range still waits for a planned test.
Tables: 2018-2019 [every whale and minute](../experiments/adeon/first-minutes.csv) and [every pair](../experiments/adeon/first-pairs.csv), 2019-2020 as above, 2017-2018 in [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).

## Every day alike

@cheack with Claude Code · 2026-12-24 · [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) · [Plan](../experiments/depth-equal-days/plan.md), public before the score · Exploratory: all three seasons had been scored with other weights

**Over three seasons a usual day does show a shared depth beyond range: +0.29 (0.13 to 0.44)** on 87 station-days, 65 of them above zero. Without the two heavy days, 10 September 2018 and 15 June 2020, it is +0.28 (0.12 to 0.44). So busy days do not make it. **But the planned season, 2019-2020, still shows nothing by itself.**

| Real pairs less strangers at the same range, one vote a day | Days | Likeness (95%) |
| --- | ---: | ---: |
| 2017-2018 | 24 | +0.43 (0.24 to 0.64) |
| 2018-2019, exploratory | 37 | +0.44 (0.21 to 0.68) |
| 2019-2020, the planned test | 26 | −0.06 (−0.37 to 0.27) |
| **All three** | 87 | **+0.29 (0.13 to 0.44)** |

Depths are repaired for the [range fault](https://github.com/DenisSergeevitch/whales2human/pull/2272). As published they give +0.32 (0.16 to 0.48).

What limits it, all chosen after the score:

- **Without 2018-2019, where the likeness was first found, it is +0.18 (−0.03 to 0.38).** The two other seasons alone do not settle it.
- **2019-2020 is lower than the two older seasons by 0.49 (0.14 to 0.83).** We do not know why. By itself it would miss a true 0.3 in 126 of 200 made-up seasons, so its miss alone proves little.
- About half may belong to the day and not to the minute. On the 44 days with whales in other recordings at the same range, the likeness is +0.43 beyond whales of other days and +0.22 (0.04 to 0.42) beyond those of the same day. [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) found the same for pairs far apart in direction.
- Without the eight highest days +0.14 (0.01 to 0.27).

Of the 87 days, 70 are from Blake Escarpment, with 5,322 of 5,416 pair-minutes. No new encounters. [Commands and outputs](../experiments/depth-equal-days/README.md).

## The forecast does not settle it

Two readers found faults in our first version.

- **It used the future.** @DenisSergeevitch saw that the range of a whale was fitted over its whole track, the forecast minutes included. [`depth_checks.py`](../experiments/adeon/depth_checks.py) uses only clicks before the forecast. The effect stays in 2019-2020 and
  almost vanishes in 2018-2019 (table). With no change of range at all it is +0.12 (0.05 to 0.24) and +0.04 (-0.05 to 0.12).
- **Whales that ignore each other can produce it.** @palsol simulated whales that share nothing but the feeding depth of the day. Our planned test then gave +0.10 to +0.17 on average, as much as we found.

So we compare with neighbours borrowed from another recording of the same day. They know the depth of the day but not of the moment.

| Partial r in the strict forecast | Real neighbours | Same day, other recording | One-sided p |
| --- | --- | --- | --- |
| 2019-2020, range as a line | +0.12 | +0.04 | 0.051 |
| 2019-2020, constant range | +0.11 | +0.04 | 0.072 |
| 2018-2019, range as a line | +0.04 | -0.02 | 0.23 |

**This does not reach the usual bar.** The depth of whales in recordings up to 1.5 hours earlier does not explain the effect in 2019-2020 (+0.19, 0.10 to 0.33), but in @palsol's simulation that control leaves +0.03 to +0.06 by itself.
**With the ranges of both whales in the forecast** the effect shrinks from +0.13 to +0.07 (0.00 to 0.20), and with their squares to +0.04 (-0.04 to 0.18). @yesetsissenov found the same.
By phase of the dive nothing is clear: sinking whales +0.12 (-0.02 to 0.27), level +0.09 (-0.04 to 0.23), rising +0.01 (-0.13 to 0.24). All of these checks were made after the main test.

The simplest reading is one food layer. **This is not evidence that a whale listens.** **The recordings of 2017-2018 then failed to show the drift**: +0.04 (-0.03 to 0.26), p = 0.26 against the same day. The shared depth itself [held there](group-keeps-course.md).

**Food or company?** [T-1401](../theories/current/shared-layer.md) by @katymyk asks this with tags in warm water. Whales taken as companions share a slowly changing depth (+0.36, p = 0.015). For seven pairs taken as apart it is not shown (+0.10, p = 0.30). They are too few to tell, and the four at a measured distance were exposed to sonar.

**Tags have shown one such pair before.** In Norway two whales, sw19_241a and b, dived in step: their depths correlate at +0.50 over 994 minutes ([T-339](../theories/failed/buzz-copy.md#after-scoring-two-whales-diving-in-step)). They are the only Norwegian tag pair with [evidence of being close together](../theories/failed/norway-pair-separation.md). Our whales are not tagged, but there are many pairs.

## A mistake worth sharing

We first asked whether the group's depth *around* the time explains the effect, 1.5 hours before and after. It seemed to explain all of it. The recordings made afterwards contained the same whale at the depth it was swimming to. With earlier recordings only, the answer reversed. Any control that looks at the group should stop at the moment of the forecast.

## Weak points

- **Since then it [held at two more sites](shared-depth-elsewhere.md)** with a measure for whole tracks.
- One site gives most of the data: 1,776 of 1,818 pair-minutes come from BLE, one site in another season. SAV agrees in sign on four days, WIL has too few. CHB has five, from one recording, and its vertical is doubtful. Without CHB the planned forecast gives +0.12 (0.05 to 0.24).
- Four of the 17 station-days of the planned forecast go the other way. The heaviest is 9 June 2020 with 67 forecasts.
- **A wrong range makes false movement.** We first wrote that it only stretches depth. That holds for a constant error. If the range is thought to grow by 1 m/s too much, a level whale 500 m deep and 1,500 m away seems to move at about 0.3 m/s. The forecast effect is about half of that.
- Old and new landers recorded side by side for some days. Those days were dropped before this question was asked.
- Three of our recordings were scored before in [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) by @rskvazh, two of them with pairs. (Of its 26 files 15 come from our test landers, but the other 12 are not among our recordings.) Without the three, and without CHB: +0.29 (0.14 to 0.59) and +0.11 (0.04 to 0.22). The strict forecast then gives +0.10 (0.03 to 0.22), and against the same day p = 0.08.

[Commands](../experiments/README.md#shared-depth) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [Three whales with depth tags in Norway, T-95](../theories/failed/shared-foraging.md)
