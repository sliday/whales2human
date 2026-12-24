# Plan: is the rank there in the season nobody reported?

Owner @cheack, with Claude Code. Parent: [Side by side](../../discoveries/side-by-side.md) (T-1256, @abarsegov). **Exploratory.** It can pass no check of the progress bar.

## Why

The finding rests on two seasons at one site, 2018-2019 and 2019-2020. A third, 2017-2018, was recorded at 8 kHz. Its [plan](../adeon/season-plan.md) promised to claim nothing about side-by-side swimming from it, because in a trial the score was lost when recordings of 2018-2019 were thinned to 8 kHz (-0.255 became +0.028). The program printed the score all the same. The finding's page does not say that the season exists.

**Already seen, before this plan.** The score of the season stands in one line of an output file of open [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272): -0.393 (-0.626 to -0.272), 585 rows, 28 station-days, random courses -0.002, p .004. No text there mentions it. So the direction of the plain score is known and is no test.

**Not seen by us, and not found anywhere:** the season against whales that never met, with a course the pair had no part in, and without its heavy days.

## Two explanations

- **Rank:** neighbours are beside each other more than whales of different days would be at the same places relative to their own courses.
- **Geometry:** a whale is easier to hear, or its course easier to see, from some sides. At 8 kHz, where the method lost a known rank, this could make the whole score. Then real pairs and strangers score alike.

**Closest result and shared encounters:** T-1256 on 2018-2020, no shared recordings. [#2593](https://github.com/DenisSergeevitch/whales2human/pull/2593) asks the same of tagged whales in other seas. The recordings of 2017-2018 are those of [T-1522](../../discoveries/group-keeps-course.md), used there for course and depth.

## Score

[`rank.py`](rank.py), own code, from `season-windows.csv` and `season-pairs.csv`. The distances in these tables have a known fault. Undoing it gives the corrected tables of #2272 to 2 m (median).

- For each pair and minute, cos 2(angle between the line joining the whales and the course), weighted by the squared speed of the course. -1 is side by side.
- **Primary: real less strangers, with the course from other recordings of the site within 1.5 h.** The pair has no part in that course.
- Second: the same with the course of everyone in the recording.
- Strangers are whales of other days at the same site, each turned to its own group's course.
- 95% intervals resample station-days. Also without the heaviest day, without the three heaviest, and with every day alike.

## Decision

- **Supports the rank** if the primary interval lies below 0, the primary value stays below 0 without the three heaviest days and with every day alike, and the second value is below 0.
- **Does not support it** if the primary interval includes 0.
- **Rests on few days** in every other case.

We expect support, because the plain score is known. Support would add a season at the same site, not a second place. The whales may be the same animals.

## What could this study detect?

`--check` ([output](check.txt)) was run before the score and prints no score of 2017-2018.

- **The code finds the published result.** 2019-2020: -0.451 against -0.474 with the course of everyone, -0.506 against -0.474 with other recordings. The tables lack minutes without a speed, so the numbers are not the same.
- **Already seen there:** real less strangers is -0.657 (-0.778 to -0.413) in the primary reading. In the second it is -0.320 (-0.469 to +0.052), and nothing is left of it without the three heaviest days (+0.056). That is why the primary reading is the one with the course from other recordings.
- **False alarms** when each day's partners come from another day: 25 of 400 in the primary reading, 21 of 400 in the second, where 10 are expected. The primary interval is too narrow, so an upper end just below 0 is weak.
- **8 kHz should weaken a rank and not remove it.** With speeds that agree at .65, as measured for the thinned recordings, and ranges off by 0 to 30%, the season 2019-2020 falls from -0.44 to between -0.30 and -0.24, with an sd of .10. The loss in the trial was larger than this explains. We do not know why.

*Corrected before the score: the false-alarm counts first read 24 and 12. The program went through the days in a changing order, so its draws did not repeat. The order is fixed now. No rule changed.*

**Correction after the score, 24 December 2026.** The title and the two paragraphs on what was seen are wrong in one point. The plain score *was* reported: @abarsegov gives it as -0.39 (-0.63 to -0.25) in the [weak points of T-1522](../../discoveries/group-keeps-course.md#weak-points) and says that it is not counted. We searched for "side by side" and missed "side-by-side". Our apologies to the author. The text above stays as it was frozen. No rule and no number depends on it.
