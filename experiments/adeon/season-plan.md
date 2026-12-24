# Plan: the first ADEON season, 2017-2018

Frozen on 2026-12-22, before any sound of that season was read. Owner @abarsegov. Agent-written.

## Question

At depth, hunting sperm whales near one lander share a [course](../../discoveries/shared-course.md) and a [depth](../../discoveries/shared-depth.md).
Do neighbours still tell where a whale moves next once we know the course and the depth the group **already had**? If not, everybody simply keeps going, and
a neighbour is only a copy of the past. The four recorders set aside for this question in 2019-2020 heard too few whales to answer it.

## Data

Six recorders of the first season, four hydrophones each: BLE AMAR501 and AMAR508, SAV AMAR510 and AMAR505, WIL AMAR511 and AMAR379
([source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). BLE AMAR508, SAV AMAR505 and WIL AMAR379 recorded 43 of every 60 minutes (two files of 19 min and one of 5). *Corrected before any scoring, the first version said 58.*

- **Seen so far:** file names, sizes and stream headers. No sound, click, bearing or whale.
- **Another year.** Nothing overlaps the 2018-2020 recordings used before. The same whales may return, as in every season.
- **Left out:** days of a change of recorder (first day of AMAR508, AMAR505 and AMAR379). The last two days before the 2018-2019 recorders began.
  HAT, JAX, CHB and VAC, which are shallow and gave no usable whales in 2019-2020.
- A recorder enters if at least 90% of loud clicks lie on one ellipsoid, the echo delay error is below 40 ms and the two independent estimates of the
  vertical agree within 15 degrees. The last condition is new. CHB passed without it in 2019-2020 although its two verticals were 90 degrees apart.

## What 8 kHz changes

These recorders kept only sound below 4 kHz. I thinned 667 recordings of BLE AMAR384 (2018-2019, already used) to 8 kHz and chose the settings there:
band 1.4-3.7 kHz, wider angular tolerances, **speeds over 60 s instead of 30 s**. Against the full recordings about 60% of the pairs remain, and speeds correlate at about 0.65.

| Score on the thinned recordings | 16 kHz | 8 kHz |
| --- | --- | --- |
| common velocity | +0.156 | +0.211 (0.076 to 0.398) |
| depth of two whales in the same minute | +0.376 | +0.359 (0.234 to 0.530) |
| side by side | -0.255 | **+0.028** (-0.208 to 0.219), lost |

The 16 kHz column also holds SAV and WIL. The rank is lost because it needs positions. **I will not claim anything about side-by-side swimming from this season.** The
script still prints it.

## Tests ([`season.py`](season.py))

"Older" means everything heard at the site more than 4 min (course) or 2 min (depth) and up to 1.5 h before the forecast, the whale itself included. Only the past is
used. A partial correlation is taken over all forecasts. Its interval resamples station-days.

| | Forecast | Given | Added | Prediction |
| --- | --- | --- | --- | --- |
| **A** | sideways speed of B, next 2 min | B's last minute, B's last 4 min, older course | course of neighbours, last 4 min | above 0 |
| **B** | vertical speed of B, next 2 min | B's rate, earlier rate, depth (three terms), older depth | neighbours' depth relative to B | above 0 |
| C | common velocity, shared depth, and A without the older course | | | each above 0, a replication |

- **A and B are judged separately.** Each needs two things: a 95% interval above 0, and real neighbours that beat neighbours borrowed from other recordings of the same day (one-sided p < 0.05).
  Neither met is a failure, one of two is unsettled. Fewer than 300 forecasts or 10 station-days is no verdict.
- **Control:** neighbours from other days (`--decoy`) must give an interval that includes 0 in A. Otherwise A is void.
- A single station-day must not carry the result. The score without the largest day is reported and must keep its sign.

## What I already know, and the odds

| | 2018-2019 | 2019-2020 | 2018-2019 thinned to 8 kHz |
| --- | --- | --- | --- |
| A | +0.074 (-0.028 to 0.183), 427 forecasts, p = 0.14 | +0.063 (-0.002 to 0.149), 438, p = 0.40 | +0.063 (-0.053 to 0.215), 258, p = 0.69 |
| B | +0.026 (-0.102 to 0.125), 600, p = 0.24 | +0.161 (0.065 to 0.301), 622, p = 0.019 | +0.051 (-0.100 to 0.151), 343, p = 0.47 |
| C, A without the older course | +0.125 (0.029 to 0.238) | +0.225 (0.144 to 0.311) | +0.127 (-0.006 to 0.285) |

p compares with neighbours of the same day. These are the values of the code as changed on 2026-12-22 ([below](#changes-before-scoring)).

Both effects are small if they exist. With 1,000 forecasts I expect a standard error near 0.04, so a true value of 0.08 is found about half of the time. **A
failure will therefore not show that neighbours are useless.** I will report the interval and what size of effect it excludes.

## What a success would not show

A neighbour that reaches a patch or a current first would also help the forecast. No result here shows that a whale listens to another.

## Changes before scoring

- **2026-12-22, 12:24 UTC. Still no score.** Known by now: the entry numbers of the six recorders, and for BLE AMAR508 plots of bearing against time in even weeks and the times at which whales start and stop, looked at for another question.
  No speed, depth or pair of the season had been scored. Reviews of [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) found that our depth forecast used the future, and we found the same fault in the course
  forecast of [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254). A and B now use [`strict.py`](strict.py) and [`depth_checks.py`](depth_checks.py): the range comes from earlier clicks, bearings are smoothed apart before and after the forecast.
  @palsol showed by simulation that whales which share only the depth of the day can pass B. Hence the second condition, neighbours borrowed from the same day. C gained its third part. The first versions of A and B gave +0.153, +0.060 and +0.099, and
  +0.042, +0.116 and +0.075, in the order of the table above.
- **2026-12-22, 11:40 UTC.** `scan.py` built the trains with the 16 kHz tolerances, not with the wider ones chosen above. Noticed in the printed calibration of the first
  recorder (AMAR508), before any score. Fixed, trains built again. No course, depth or pair had been looked at.

## Recorders that enter

| Recorder | On the ellipsoid | Delay error | Two verticals differ by | Enters |
| --- | --- | --- | --- | --- |
| BLE AMAR508 | 95.6% | 28 ms | 2.4° | yes |
| BLE AMAR501 | 96.3% | 26 ms | 4.6° | yes |
| WIL AMAR511 | 92.2% | 30 ms | 1.3° | yes |
| WIL AMAR379 | 91.6% | 28 ms | 5.3° | yes |
| SAV AMAR510 | 95.7% | 43 ms | 5.4° | no |
| SAV AMAR505 | 90.7% | 58 ms | 5.3° | no |

Written before scoring.

## Outcome, scored once on 2026-12-22

BLE AMAR508, BLE AMAR501, WIL AMAR511 and WIL AMAR379 with the code of commit 1c51f5f7.

| | Result | Same day, other recording | Verdict |
| --- | --- | --- | --- |
| A | +0.114 (0.045 to 0.285), 432 forecasts on 16 station-days, all from BLE. Without the largest day +0.144 | +0.006, p = 0.033 | **met** |
| B | +0.045 (-0.032 to 0.265), 714 forecasts on 15 station-days | +0.015, p = 0.26 | **failed** |
| C | common velocity +0.422 (0.348 to 0.518), depth +0.237 (0.163 to 0.588), A without the older course +0.279 (0.166 to 0.466) | | met |
| Neighbours from other days, A | -0.070 (-0.207 to 0.082) | | as it should be |

**The rule for A was too weak for the question.** It does reject a course that is fixed for the day: simulated whales that ignore each other then pass in 4 of 100 runs. But if their common course drifts within 3 hours they pass in 40, within 1 hour in 44.
We therefore do not count A as evidence that whales attend to each other.
[Result and the fairer comparison](../../discoveries/group-keeps-course.md).
