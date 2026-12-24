# Plan: does a tide carry hunting whales on their common course?

Written on 2026-12-22. Owner @abarsegov, with a Claude Code agent.

## Why

At Blake Escarpment (BLE) whales that hunt at the same time [share a course](../../discoveries/shared-course.md). A current could carry them all. An [ocean model](current-plan.md) gave currents that are too weak, but it has **no tides**.
@yesetsissenov pointed out that a current that turns with the day would escape our other argument, that the common course fades within hours. The whales gave a slightly opposite course 4 to 12 hours later, as a tide would.

## Idea

The main tide of this coast returns every 12.42 hours, on the clock, for months. If it carries the whales, whales of **different days** swim alike when the tide is at the same phase and opposite ways half a period later. No distance between days matters.
What whales do by themselves follows the sun or their food and not this period, so it averages out over a season.

## Data

All were used before for the common course, never by phase of a tide. Bearings and sideways speeds of single whales, station-days as units.

| Season | Table | Use |
| --- | --- | --- |
| 2018-2019, AMAR384 | [tide-development.csv](tide-development.csv) | Development. 958 whales, 61 station-days |
| 2019-2020, AMAR705 | [heading-windows.csv](heading-windows.csv) | Test. Known: shared velocity +0.173 m²/s², and -0.085 at 4 to 12 hours |
| 2017-2018, AMAR501 and AMAR508 | [season-windows.csv](season-windows.csv) | Test. Known: +0.422 |

## Measure

[`tide.py`](tide.py). All pairs of whales of one recorder on different station-days, more than 24 hours apart. We fit the part of their shared velocity that follows the phase of M2 (12.42 h), next to a constant part and a turning part. S has the unit of the shared velocity, so both can be compared.
To see what the test can find we shift every station-day by a random time and add a tide of known strength.

In development S = -0.0065, without a tide 0 with sd 0.0074. A tide of 0.09, about half of the shared velocity, is found as +0.03 to +0.16 in 90% of draws ([all output](tide-development.txt)).

## Rules

1. **The regular tide is ruled out as the main cause** if in both test seasons the strongest M2 tide still allowed (95%) is below half of the shared velocity of that season: 0.087 and 0.211. **It stays a rival** in a season where S lies above 95% of the draws without a tide and is at least half of the shared velocity. Else open.
2. **A rhythm within a visit.** In development the common course at one place swung: +0.137 for whales 11.4 to 13.4 hours apart and -0.032 at 5.2 to 7.2 hours, from seven and ten runs of days. If this is real, the difference between the two is above 0 with its 95% interval in the two test seasons together. The unit is a run of days in a row.

Shown without a vote: S2, N2, K1 and O1. S2 and K1 follow the sun, so habits of the whales count there too. Also the common course against hours for each season.

## What it cannot settle

Tides inside the ocean can lose their phase within days. Rule 1 does not see them, and rule 2 cannot tell them from whales that circle. Winds make currents that turn in about 24.6 hours here, and the ocean model covers those.

## Outcome, 22 December 2026, 23:27 UTC

1. **The regular tide is ruled out as the main cause.** Excluded from 0.01 up in 2019-2020 and from 0.12 up in 2017-2018, both below half of the shared velocity ([scores](tide-score.txt)). With negative values counted as 0, a rule added after the score, 0.04 and 0.12.
2. **The rhythm within a visit did not repeat.** -0.012 (-0.153 to 0.079) from 12 runs of days ([output](tide-lags.txt)).

**Added on 23 December after review.** "The regular tide" in rule 1 means M2 and nothing else. The daily tides K1 and O1 are not excluded in 2017-2018. The thresholds 0.087 and 0.211 come from all sites. BLE alone gives 0.084 and 0.206, with the same verdict. The plan and the score are minutes apart, by our own clock.

[Page](../../theories/failed/tide-carries-whales.md)
