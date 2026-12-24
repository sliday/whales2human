# Plan: do hunting whales share a depth when every day counts alike?

Owner @cheack, with Claude Code. Parents: [Shared depth](../../discoveries/shared-depth.md) (T-1257) and [T-1522](../../discoveries/group-keeps-course.md) by @abarsegov. Exploratory: all three seasons were scored before, with other weights. It can pass no check of the progress bar.

## Question

Two whales that click in the same minute hunt at similar depths. In the planned season, 2019-2020, half of that comes from one day, 15 June 2020, and whales of other days at the same range are nearly as alike. **Is there a shared depth beyond range on a usual day, or do a few busy days make it?**

**Seen before this plan.** Real pairs less strangers, every minute alike: 2017-2018 +0.23 (0.16 to 0.57), 2018-2019 +0.42 (0.20 to 0.65), 2019-2020 +0.14 (-0.13 to 0.55) and -0.01 without 15 June 2020.

**Closest result.** [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) by @NikitaZhidkov asks whether one echo was counted for two. Among its checks is one number with days alike, +0.11, above zero on 23 of 35 days, for pairs 20 degrees apart in two seasons and with no interval. So a small positive value is likely. New here: all pairs, the third season, an interval, and how large an effect the test can see. All encounters are shared with these studies.

## Score

[`depth.py`](depth.py), on the published tables, SHA-256 pinned in it.

- **Depth** of each whale and minute, repaired for the [range fault](https://github.com/DenisSergeevitch/whales2human/pull/2272): with F the depth of the recorder (868 m BLE, 790 SAV, 460 WIL, 401 CHB), h the range and d the published depth, the half path is a = (-h + √(h² + 4Fd)) / 2 and the depth a·√(1 + h² / (F² - a²)). If a ≥ F, d stays. Then less the mean and over the SD of all whale-minutes of the site and season.
- **Real:** the product of the two depths, for every listed pair and every minute with both depths.
- **Strangers:** both whales replaced by whale-minutes of the same site and season, of other days, with a range within 10%. The mean product over all such couples whose two members come from different days. Without five or more whale-minutes for each, the minute is left out of both.
- **Value of a day:** mean of real less strangers over its pair-minutes. **Score:** the plain mean over station-days.
- 95% interval: station-days drawn again 10,000 times.

**Primary:** all three seasons together, 87 station-days. **It holds** if the interval lies above 0, and also without the two days known to be heavy, 10 September 2018 and 15 June 2020. **Not shown** otherwise, and then the upper end is the result.

Also shown: each season, days with ten or more pair-minutes, Blake Escarpment alone, real and strangers apart, every minute alike, the number of days above 0, the tables as published.

## What could this detect?

[`--check`](check.txt) gives the published values again to the second decimal. Then it makes 200 seasons for each row: every whale gets the depths of a whale of another day at its range, and a share of the variance is made common to the recording.

| Common share planted | Primary above 0 | 2019-2020 alone above 0 |
| ---: | ---: | ---: |
| 0 | 5 | 4 |
| 0.1 | 56 | 15 |
| 0.2 | 149 | 47 |
| 0.3 | 192 | 74 |
| 0.4 | 200 | 136 |

So the primary finds 0.2 in three of four tries. **A single season cannot decide:** 2019-2020 alone finds 0.3 in 37%. Its miss will not count as evidence of nothing shared.

A shared depth, if it holds, is no sign that whales listen to each other. One layer of food does the same.
