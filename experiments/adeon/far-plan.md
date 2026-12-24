# Plan. Do whales share a course at other sites too, measured by bearing alone?

Written on 2026-12-22, before any click of the test recordings was detected in full or given a direction. Owner @abarsegov, with a Claude Code agent.
Track ID to follow the pull request number.

## Why

We found that sperm whales near one seafloor recorder [share a course](../../discoveries/shared-course.md) while they hunt. Nearly all of that came from **one site**, the Blake Escarpment (BLE).
Four shallower ADEON sites, 212 to 401 m deep, could not enter that test. Our method needs the echo from the surface to get the distance of a whale, and there it failed.
This is the main weak point of the finding. We now ask the question again in a way that needs no distance.

## Measure

Two whales with the same velocity drift round the recorder. On the same side they drift the same way round, on opposite sides opposite ways, whatever their distances. At right angles nothing follows.
For each pair the score takes the cosine of the angle between them, times the two drifts, each divided by its error and cut at 3. Summed over pairs and divided by the sum of the absolute values it lies between -1 and +1.
**It says that whales go the same way round more often than not. It does not say how fast they swim or how exactly they agree.**

[`far.py`](far.py) finds the whales: beams 6 degrees wide with at least 10 steady click intervals of 0.35 to 2 s in a minute, clicks centred below 4.6 kHz, followed for three minutes or more.
A pair overlaps by two minutes and lies at least 12 degrees apart. The vertical of the recorder is the normal of the plane in which most clicks arrive. No echo is used.

## Recordings

| | Recorders | Status |
| --- | --- | --- |
| Development, 2019-2020 | VAC AMAR510, HAT AMAR378, JAX AMAR495, CHB AMAR706 | Read for the first test, where three failed the entry rule and CHB entered with one recording |
| **Test, 2018-2019** | VAC AMAR510 (an earlier deployment of the same unit), HAT AMAR501, JAX AMAR511, CHB AMAR507 | **Not read by us.** We have counted clicks in the first 45 s of each hour, nothing else |

Left out of the test: [44 station-days](far-spent.csv) that [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) or [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152) used before, because both looked at bearings.
Also left out: every day from the start of the next recorder at the same site, 2019-10-19 at HAT, 2019-10-31 at CHB and 2020-01-12 at JAX.
[#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524) searched [77 more files](far-codas.csv) for codas. They stay in, and we also report the score without their days.
Hours enter with at least 30 low clicks in the first 45 s. In 2019-2020 such hours held 135 of the 153 recordings with two whales.

**Two counts corrected on 22 December at 22:07 UTC, before any test recording was scored.** The list of used days has 43 station-days, not 44. The other list stands for 1,413 files of #1524 on 77 station-days, 64 of them at VAC, not for 77 files (@DenisSergeevitch noticed the unit). Both lists of days are unchanged since the freeze.

## What we saw in development

[All output](far-development.txt), [every whale](far-development.csv.gz). Score **+0.61** (0.46 to 0.74) from 132 pairs on 44 station-days. Whales of different days at the same bearings give +0.04, 95% below +0.21.
The settings above are the first we tried. We did not vary them after seeing a score. The same measure gave +0.37 (0.29 to 0.45) on BLE 2018-2019, where the shared course is known.

## Prediction and failure

Unit: station-day. Intervals resample station-days. All four sites together, one score.

- **Held** if the 95% interval lies above 0 **and** the score beats 95% of the scores with strangers. A stranger is a whale heard by the same recorder on another day within 20 degrees of the bearing of the whale it replaces.
- **Failed** if either is missed.
- **No verdict** if fewer than 15 station-days have a pair.

Reported whatever they show, without a vote: each site alone and each left out, same side against opposite sides, without the two heaviest days, days in a row as one encounter,
without the days of #1524, and with the vertical wrong by 10 degrees in six ways.

## What else could give a positive score

| Rival | What we do |
| --- | --- |
| A route that all whales take at this site, such as along the shelf edge | Strangers of other days would score as well |
| The recorder turns | All whales drift the same way round, on opposite sides too. The plain product there must not be positive |
| One whale seen in two directions | Two directions of one whale would share its rhythm. In development we compared click times in the 68 pairs of VAC: the lag from one whale's click to the nearest of the other stayed within 20 ms from click to click in 0 to 7% of cases |
| A wrong vertical turns a change of depth into a drift | Six wrong verticals |
| **A current carries all whales** | **Not excluded here.** HAT, JAX and CHB lie near the Gulf Stream. Strangers cover only a current that is the same every day. A pass says shared movement, and not that the whales swim it |
| Few days with many pairs | Station-days as units, without the two heaviest, days in a row as one |

A shared course is a shared situation. **It is no evidence that one whale listens to another.**

## Outcome, 22 December 2026, 22:18 UTC

**Failed.** Score +0.06 (-0.12 to 0.32) from 112 pairs on 29 station-days, 95% of the strangers below +0.19, p .31. [Everything reported](far-test.txt), [without the days of #1524](far-test-codas.txt), [page](../../theories/failed/shared-course-elsewhere.md).

- One change to the code after the freeze and before the score, in commit 05143079. The first run on VAC stopped for lack of memory, so `lander.fit_array` now works in parts. On the other three recorders the result is the same to the last bit.
- For BLE 2018-2019 the text above says +0.37 (0.29 to 0.45). That came from an earlier draft of the program. The frozen program gives +0.36 (0.30 to 0.44).
- Everything in [`far_after.py`](far_after.py) was written after the score.
A pass would mean that the shared course is not a peculiarity of BLE. A failure with enough days would mean that we should stop speaking of sperm whales and speak of BLE only.
