# Plan: do hunting whales share a course at VAC, HAT, JAX and CHB in the season of 2017-2018?

Written on 2026-12-22, before any direction was computed from these recordings. Owner @abarsegov, with a Claude Code agent.

## Why again

A [planned test](far-plan.md) on 2018-2019 failed at these four sites: +0.06 (-0.12 to 0.32). But days that the plan had left out gave +0.54, and the season of 2019-2020, seen before, +0.61.
So either the test days were unusual or the other days were. No table we already have can tell. This season has not been read by anybody for whales. [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152) opened the first file of some of these recorders to check the format.

## Recordings

| Site | Recorders | Left out |
| --- | --- | --- |
| VAC | AMAR375, December 2017 to May 2018 (see below). AMAR506, June to November 2018 | from 2018-11-12 |
| HAT | AMAR509, AMAR381, November 2017 to November 2018 | from 2018-11-11 |
| JAX | AMAR504, AMAR494 | from 2018-11-07 |
| CHB | AMAR507, AMAR493 | from 2018-10-30 |

From the dates on the right the recorders of the earlier test were running. Four hydrophones in separate files at 8 kHz, so clicks are found between 1.4 and 3.7 kHz with the detector of the [first season at BLE](season-plan.md).
Hours enter with at least 30 clicks in the first 45 s, as before. When this was written, VAC had 390 such hours of 3,478 and the other recorders were still being counted.

**AMAR375 added at 22:45 UTC, before any direction was computed at any of these recorders.** The first version left it out, because its archive has no channel 4. Its channel 5 holds files of the same seconds and the same length as channels 1 to 3, so it should be the fourth hydrophone.
We take it only if the clicks agree: at least 80% of the loud ones must fit one array shape, the lowest value among the recorders of the earlier test. If not, AMAR375 stays out. Its recordings last 5 minutes, against 19 at AMAR506.

## Measure

[`far.py`](far.py) of the earlier test, not one line changed. At BLE in this same season, at 8 kHz, it gives +0.30 (0.18 to 0.34) on 14 station-days of AMAR508 and +0.33 (0.22 to 0.56) on 21 of AMAR501 ([pairs](far-first-control.csv)). So it works on such recordings.

## Prediction and failure

Unit: station-day. All sites together, one score.

- **Held** if the 95% interval lies above 0 **and** the score beats 95% of the scores with strangers.
- **Failed** if either is missed.
- **No verdict** if fewer than 15 station-days have a pair.

What we will say afterwards:

| Result | Conclusion |
| --- | --- |
| Held | Whales share a course at these sites too, but not on all days. One of two planned tests failed, and the page says so |
| Failed | Two planned tests failed. The shared course stays a finding at one site, and we stop looking here |
| No verdict | The question stays open |

Reported without a vote: the mean over station-days when each counts the same, as @SeiOkami [did for BLE](https://github.com/DenisSergeevitch/whales2human/pull/1731), every unread day of both seasons together, each site alone and left out, same side against opposite sides, without the two heaviest days, days in a row as one, six wrong verticals, and how much days differ from each other beyond the chance of few pairs.

## Rivals

As in the [earlier plan](far-plan.md#what-else-could-give-a-positive-score). **A current that carries all whales is not excluded** by a pass. At 8 kHz the pitch of a click no longer separates sperm whales from others, so we also report the rhythm.
A shared course is a shared situation and no evidence that one whale listens to another.

## Outcome, 23 December 2026, 02:20 UTC

**Held.** +0.56 (0.22 to 0.88) from 77 pairs on 15 station-days, strangers 95% below +0.23, p .0005. 13 of the 15 days are from HAT. [All output](far-first-test.txt), [page](../../discoveries/shared-course-hatteras.md).

- AMAR375 stayed out: 33% of its loud clicks fit one array shape, 80% needed.
- "Not on all days", as the table above puts it, is more than the data show. Days differ no more than chance gives ([side reports](far-first-side.txt)).
- [`far_first.py`](far_first.py) was written before the score, [`far_first_after.py`](far_first_after.py) and [`far_current.py`](far_current.py) after it.
