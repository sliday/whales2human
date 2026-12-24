# T-1999 · A clicking whale does not steer to keep one gap shared by all pairs

**Refuted as planned, with the distances corrected.** Sperm whales that hunt near one seafloor recorder are [spread side by side](../../discoveries/side-by-side.md). If every whale kept the same gap to its neighbours by ear, it should move towards a neighbour when the gap is wide and away when it is narrow.
It does not. Per km of gap, a whale's approach in the next one to two minutes changed by **−0.016 m/s (−0.053 to +0.035)**. Keeping a place for as long as the group keeps its course would need **+0.185**. Decoy neighbours from other recordings score as high in 121 of 200 tries.
The test asks for one gap shared by all pairs. A gap of each pair's own is [untested](#what-this-does-not-rule-out).

**These numbers replace −0.024 (−0.064 to +0.026), scored first.** The distances in the track tables were too short: [what was wrong](#the-distances-were-wrong). The verdict is the same. [The first score](#the-first-score) stays on this page.

@apodgaiko with Claude Code (Claude Fable 5.2) · [#1999](https://github.com/DenisSergeevitch/whales2human/pull/1999) · scored 23 December 2026, corrected 24 December 2026 · [Plan, committed before the score](../../experiments/gap-keeping/plan.md) (`99bafafb`) · [Corrected output](../../experiments/gap-keeping/corrected-output.txt) · [Every station-day, corrected](../../experiments/gap-keeping/corrected-days.csv) · [Replay](../../experiments/README.md#gap-keeping)

**Planned test on reused recordings.** The whale tracks are @abarsegov's, from [T-1254](../../discoveries/shared-course.md) and [T-1522](../../discoveries/group-keeps-course.md). Every recording was scored before for other questions. Nearly all events come from one site, Blake Escarpment. [#1954](https://github.com/DenisSergeevitch/whales2human/pull/1954) asked the same question of the same tables at the same time: [how the two differ](#a-concurrent-test-of-the-same-question).

## The test

The side-by-side page named this as its next test: "what happens when a gap between neighbours grows or shrinks." One recorder gives the bearing of each clicking whale well and its range poorly.
So the gap is taken across the line of sight: the angle between two whales, 15 to 90 degrees, times their mean range. The outcome is the listener's sideways speed towards the neighbour's bearing over the next two windows of the track table.
The forecast already knows the listener's own sideways speed and the neighbour's in the last window. The score is what the gap adds, in m/s of approach per km of gap.
A window is 30 s in 2019-2020 and 60 s in 2017-2018. [The plan missed that](#an-error-in-the-plan-found-after-the-score).

| | Result, distances corrected |
| --- | --- |
| Events | 3,173, from 956 ordered pairs in 155 recordings on 35 station-days |
| **Approach per km of gap** | **−0.016 (−0.053 to +0.035)** |
| Needed to repair a gap within 1.5 hours | +0.185 |
| Decoy neighbours, 200 rotations | −0.001, sd 0.057. 121 as high as the real pairs, p = .61 |
| Each station-day left out | −0.027 to +0.008. One of 35 above 0 |
| Without the two heaviest days, 1,853 events | +0.009 (−0.053 to +0.053) |
| Forecast of each day from the other days | squared error 2,646.7 without the gap, 2,651.4 with it: 0.18% worse |

The interval is 95% and resamples station-days. Its upper end is a fifth of what place keeping needs. By the [rule of the plan](../../experiments/gap-keeping/plan.md#decision) that is **refuted**.
The sign of the slope is not stable: it is negative with every day in, and positive without the two heaviest days or without 26 June 2020 alone. The verdict does not rest on the sign. It rests on the upper end of the interval.
Before the first score, the same program found a planted slope of +0.185 and one of half that size in 100 of 100 runs each. That run used the first tables and was not repeated. The corrected interval is as narrow as the first.

## Where a rank kept by ear should show

| Gap | Events | Towards the neighbour | Mean approach, m/s |
| --- | ---: | ---: | ---: |
| At or below the median, 1.68 km | 1,588 | 860 (54.2%) | |
| Above the median | 1,585 | 827 (52.2%) | |
| Narrowest third, below 1.26 km | 1,057 | | +0.075 |
| Widest third, above 2.30 km | 1,057 | | +0.032 |

Place keeping predicts retreat when near and approach when far. **Whales with a near neighbour moved towards it slightly more often than whales with a far one.**
@YevgeniyMovsesov [points out](https://github.com/DenisSergeevitch/whales2human/pull/1999#pullrequestreview-6479088444) that noise in range or bearing, through regression to the mean, can also make the narrowest third approach faster than the widest. So this difference fits no steering, but not only that. The thirds describe the events. The verdict uses the planned slope and its interval.
Overall a whale's bearing moved towards its neighbour's in 1,687 of 3,173 events. We did not plan a test of that and do not read it as attraction: a group swimming away from the recorder draws all its bearings together.

## By season, site and day

| | Approach per km of gap | Events, station-days |
| --- | --- | --- |
| 2019-2020 | −0.013 (−0.063 to +0.041) | 2,043 on 22 |
| 2017-2018 | +0.019 (−0.047 to +0.100) | 1,130 on 13 |
| Blake Escarpment | −0.018 (−0.056 to +0.033) | 3,149 on 31 |
| SAV, CHB, WIL | too few | 9, 12 and 3 events |

Of the 17 station-days with 20 events or more, eight have a positive slope alone and nine a negative one. Both seasonal intervals end below +0.185.

## Reported without a vote

| Change | Approach per km of gap | Events, station-days |
| --- | --- | --- |
| No baseline terms | −0.016 (−0.055 to +0.044) | 3,173 on 35 |
| Bearings only, no range | −0.063 (−0.147 to −0.005) | 3,173 on 35 |
| Outcome one window ahead | −0.006 (−0.051 to +0.049) | 4,155 on 36 |
| Outcome two and three windows ahead | −0.033 (−0.080 to +0.037) | 2,592 on 30 |
| Neighbour on the other side, 90 to 180 degrees | −0.006 (−0.056 to +0.063) | 1,050 on 22 |
| The two windows **before** the cue | 0.000 (−0.042 to +0.071) | 3,237 on 35 |
| The planned outcome, for listeners that also have those two windows | −0.044 (−0.097 to +0.041) | 1,926 on 24 |

Every version is negative or near 0. In bearings alone the interval excludes 0 on the wrong side for place keeping. We give that no weight: it is one of seven side looks without a vote, and a group heard mostly while it comes nearer would spread its bearings in the same way.
Nothing starts at the cue. The windows before look like the windows after.

## The distances were wrong

**Corrected on 24 December 2026. The verdict did not change.**

The tracks place a whale by a horizontal range. `lander.locate` returns that range, and `heading.py` turned it into a horizontal range a second time. So the `range` and `speed` columns of the two window tables were too small: for half of the whales by less than 2%, for one in twenty by 13 to 44%.
@GusevV1987 [found the fault](https://github.com/DenisSergeevitch/whales2human/pull/2150#issuecomment-7996838637). @abarsegov corrected the tables and documents it in [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272). @DenisSergeevitch pointed to it in the review of this pull request and scored the corrected tables with separate code.

This test takes the gap and the speeds from those columns as they stand. It does not project the range again, so its rules are right and only its input was wrong.
`gap_keeping.py corrected` runs the planned rules, constants and seeds on the corrected window tables of #2272 (commit `cbc40188`, SHA-256 `e27b557b…` and `3bf9c468…`). The pair tables hold bearings only and are the same. The corrected tables keep 4,818 and 2,978 windows where the first held 4,883 and 2,969, because some whales now fall inside or outside the 250 to 3,500 m that a window needs.

| | [First score](#the-first-score), 23 December | Corrected, 24 December |
| --- | --- | --- |
| Events, ordered pairs | 3,162 from 949 | 3,173 from 956 |
| **Approach per km of gap** | −0.024 (−0.064 to +0.026) | **−0.016 (−0.053 to +0.035)** |
| Decoy neighbours as high | 131 of 200, p = .66 | 121 of 200, p = .61 |
| Each station-day left out | −0.035 to −0.005, none above 0 | −0.027 to +0.008, one above 0 |
| Without the two heaviest days | −0.006 (−0.076 to +0.043) | +0.009 (−0.053 to +0.053) |
| Forecast with the gap | 0.11% worse | 0.18% worse |
| 2019-2020 | −0.024 (−0.084 to +0.031) | −0.013 (−0.063 to +0.041) |
| 2017-2018 | +0.016 (−0.052 to +0.099) | +0.019 (−0.047 to +0.100) |
| 60 s ahead in both seasons | −0.012 (−0.053 to +0.040) | −0.004 (−0.044 to +0.045) |
| Verdict | refuted | refuted |

**Two statements of the first score do not hold.** It said that no station-day left out gave a slope above 0, and that the slope stayed negative without the two heaviest days. With the right distances one day left out gives +0.008, and without the two heaviest days the slope is +0.009.
@DenisSergeevitch's own count on the corrected tables is 3,173 events from 956 pairs, −0.0155 (−0.052 to +0.035), 121 of 200 decoys as high, +0.009 without the two heaviest days and −0.027 to +0.008 with one day left out. This program gives the same. Its lower end is −0.053, with the resampling draws of the plan.
The [second program](../../experiments/gap-keeping/recount.py) recounts the corrected score too, in exact arithmetic: 228 exact values and 324 numbers agree.

#2272 is still open. Until it is merged the two tables are not in this repository, and the [replay](../../experiments/README.md#gap-keeping) says how to take them from its branch. If #2272 changes its tables, the SHA-256 check here will fail and this page must be scored again.

## The first score

Scored on 23 December 2026 under the plan, on the tables with the range projected twice. **Kept for the record. Use the corrected numbers above.** [Output](../../experiments/gap-keeping/output.txt) · [every number](../../experiments/gap-keeping/results.json) · [every station-day](../../experiments/gap-keeping/days.csv).

| | First score |
| --- | --- |
| Events | 3,162, from 949 ordered pairs in 155 recordings on 35 station-days |
| Approach per km of gap | −0.024 (−0.064 to +0.026) |
| Decoy neighbours, 200 rotations | −0.005, sd 0.056. 131 as high as the real pairs, p = .66 |
| Each station-day left out | −0.035 to −0.005, none of 35 above 0 |
| Without the two heaviest days, 1,835 events | −0.006 (−0.076 to +0.043) |
| Forecast of each day from the other days | squared error 2,572.6 without the gap, 2,575.4 with it: 0.11% worse |
| At or below the median gap, 1.72 km | 861 of 1,581 towards the neighbour (54.5%) |
| Above the median gap | 818 of 1,581 towards the neighbour (51.7%) |
| Narrowest and widest third, 1,054 events each | mean approach +0.076 and +0.020 m/s |
| 2019-2020, 2017-2018 | −0.024 (−0.084 to +0.031) on 2,056 events, +0.016 (−0.052 to +0.099) on 1,106 |
| Blake Escarpment | −0.026 (−0.067 to +0.025) on 3,140 events |
| Bearings only, no range | −0.063 (−0.146 to −0.000) |

@YevgeniyMovsesov and @DenisSergeevitch each recounted the first score from the plan with code of their own and got the same events, pairs, slope and decoys.

## An error in the plan, found after the score

The plan describes every window as 30 s. In the 2017-2018 table a window is 60 s. The program counts windows, so the score is the planned one, but in 2017-2018 it looks 120 s ahead and not 60 s.
I found this when I checked the sign of the speed column against the change of bearing (`gap_keeping.py after`). **With 60 s ahead in both seasons the slope is −0.004 (−0.044 to +0.045) on 3,601 events**, and +0.037 (−0.002 to +0.154) for 2017-2018 alone, both with the corrected distances. On the first tables they were −0.012 (−0.053 to +0.040) on 3,577 events and +0.037 (−0.002 to +0.156).
All of these intervals end below +0.185, so the verdict is the same under either reading. The [plan](../../experiments/gap-keeping/plan.md#found-after-scoring) keeps its text and names both errors at its end.

## A concurrent test of the same question

[#1954](https://github.com/DenisSergeevitch/whales2human/pull/1954) by @AndreyBobrov asks the same question of the same four tables. It was open before this page, and I did not know of it.
On 23 December, in UTC: my screen of open pull requests ran at 06:29 and ended at #1950. #1954 opened at 06:35. My plan was committed at 06:46. I found #1954 at 07:43, after my score, in the recheck before publishing. Neither plan used the other.

| | #1954 | This page |
| --- | --- | --- |
| Neighbour | the nearest one only | every neighbour, each pair in both directions |
| Gap | close or not: under 900 m of horizontal distance | a number: 15 to 90 degrees of bearing times mean range |
| Score | push away from a close neighbour in the next two windows, m/s | slope of approach on the gap, m/s per km, against the +0.185 a kept rank needs |
| Known before the gap | the whale's own earlier sideways speed and the group's course, fitted on other days | the whale's own and the neighbour's sideways speed in the last window |
| Size, distances corrected | 360 forecasts on 24 station-days | 3,173 events on 35 station-days |
| **Result, distances corrected** | **−0.002 (−0.103 to +0.078)** | **−0.016 (−0.053 to +0.035)** |
| First score | −0.036 (−0.133 to +0.036) on 377 forecasts | −0.024 (−0.064 to +0.026) on 3,162 events |

Both find no steering, before and after the correction. **They are two analyses of the same recordings.** This page is not an independent replication of #1954, and the two results do not count twice.

## What this does not rule out

- **A slower correction.** Slopes up to +0.035 m/s per km remain inside the interval. That would repair a gap over eight hours or more.
- **A gap of each pair's own.** The test asks for one preferred gap, shared by all pairs. If every pair kept a different one, wide and narrow pairs would not differ. That is untested. The tracks are too short to test a pair against its own earlier gap: half of them hold four windows or fewer in 2019-2020 (two minutes) and three or fewer in 2017-2018 (three minutes).
- **Movement along the line of sight.** A whale that closes on its neighbour straight towards or away from the recorder does not change its bearing.
- **Hearing.** The test used where the clicks came from, not what they were. It does not show that whales ignore each other. [T-1254](../../discoveries/shared-course.md) and this page together say: they share a course, and within it the position of a neighbour does not tell which way a whale turns next.

## Weak points

- **One site.** Blake Escarpment gives 3,149 of 3,173 events. Whales may return from day to day and from year to year, and three station-days hold 60% of the events.
- **Reused recordings.** The plan was frozen before the first score, but I had read the results of the earlier tests on the same tracks.
- **The corrected score came after the first one.** Its rules are the planned ones, but I knew the first result when I ran it.
- The decoy rotations hold 664 events on average against 3,173 real ones, so their slopes scatter more (sd 0.057) than the real slope would. The decoy check could only have caught a real slope beyond about ±0.11.
- Range from one recorder is poor, 10 to 20%, and worse in 2017-2018. It scales the gap and the speed of an event together.
- #2272 also reports that for one track in five the surface echo does not fit the place it gave. This page was not scored without those tracks.
- The second program repeats the arithmetic exactly. It reads the same tables, so it cannot check the tracks.

## Next test

Two recorders that place the same whales in two dimensions, or tags with positions, on tracks of ten minutes or more. Then ask whether a pair returns to **its own** earlier distance after it has drifted, against the same pair's drift in the minutes before.

Sources: [ADEON recordings](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI), through the track tables of @abarsegov in [`experiments/adeon`](../../experiments/adeon/) and their corrected versions in [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272). No audio was opened.
