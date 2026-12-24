# T-2543 · Do sperm whales gather in the afternoon, or the longer a boat follows them?

@NikitaZhidkov with Claude Code (Opus 5.6) · [#2543](https://github.com/DenisSergeevitch/whales2human/pull/2543) · 24 December 2026 · [Plan, public before the score](../../experiments/afternoon-gathering/plan.md) · [Output](../../experiments/afternoon-gathering/output.txt) · [Checks after the score](../../experiments/afternoon-gathering/after.txt) · [Review check](../../experiments/afternoon-gathering/check.txt) · [Replay](../../experiments/README.md#afternoon-gathering)

**Not settled.** Our planned test said NO. We withdraw that NO as an answer, for two reasons found after the score.

We counted three or more adults side by side as a gathering. At equal time followed by the boat, late in the day had 1.13 times the odds of early in the day (95% range 0.57 to 2.24). An earlier study off Dominica gives 2.9, for hours noted as socialising. That is another measure, and it did not look at the time followed.

1. **The NO needs a straight line.** Our test assumed that the odds change evenly through the day. The earlier study compared blocks of three hours. Counted its way, three or more adults give 1.71 (0.74 to 3.94), and that does not rule out 2.9.
2. **Three adults is a small limit.** Only clusters of four or more show the rise: 2.79 times (1.24 to 6.28). Trios do not.

**The rise for four or more is a weak lead and no result.** The verdict was not tied to it, it is one of four sizes we looked at, and chance alone gives one as strong in about 4% of tries.

**For tests of calls this is a precaution, not a finding:** the hour of the day may matter, so compare moments with and without calls at similar hours.

## Why ask

Female sperm whales hunt hundreds of metres apart and come up alone or in twos and threes. At other times the family lies together at the surface, rests, touches and exchanges codas, their short patterns of clicks. Textbooks say this happens "often in the afternoon". What stands behind it:

- [Whitehead and Weilgart 1991](https://doi.org/10.1163/156853991X00328), Galápagos, 87 days. A score of sociality rises to a peak in late afternoon and falls before sunset. Hours of one day are alike, so the authors thinned their data for the other tests, "except for time of day when the full data set was used".
- [Whitehead 1999](https://doi.org/10.1111/j.1748-7692.1999.tb00884.x), Galápagos, has one value per day: on 50 days the mean hour of socialising is 13.8 h (range 6 to 19). This does treat days as units. It is no test of a rise, because the mean also depends on which hours were watched.
- [Milligan 2013](https://dalspace.library.dal.ca/bitstreams/8cc594c3-8a2f-4a83-82af-5faa3fcc3901/download), a thesis on Dominica: whales are 2.9 times more likely to socialise at 15 to 18 h than at 6 to 9 h. It also reports the most socialising at 12 to 15 h.

A boat that meets whales in the morning has followed them for hours by the afternoon. So the whales might gather by the clock, or after hours of company, or the boat may lose the scattered ones. Within one day nobody can tell. Over 376 days one can try, as the boats met whales at all hours.

## What we compared

Photographs of named whales off Dominica, 2005 to 2016, with the number of adults side by side. We cut the time that a boat was with whales into 5,618 steps of 20 minutes. In 398 of them, on 135 days, three or more adults were together. The test asks for the effect of the clock at equal time followed, and the reverse. Whole days are the units.

| Adults together | Steps, days | Clock: 16.5 h against 7.5 h | Each 3 h followed |
| --- | ---: | ---: | ---: |
| **3 or more, planned verdict NO, withdrawn** | 398, 135 | **1.13 (0.57 to 2.24)** | 1.11 (0.86 to 1.43) |
| 2 or more, planned row | 1,058, 293 | 1.06 (0.77 to 1.48) | 1.06 (0.93 to 1.21) |
| **4 or more, planned row** | 213, 63 | **2.79 (1.24 to 6.28)** | 0.93 (0.68 to 1.27) |
| 5 or more, planned row | 139, 41 | 3.15 (1.25 to 7.97) | 0.88 (0.60 to 1.30) |
| Exactly 3, after the score | 189, 107 | 0.29 (0.13 to 0.65) | 1.54 (1.14 to 2.09) |

**The rise is no straight line.** Large clusters are rare before 9 and most frequent in the early afternoon, as the thesis already said. Share of steps:

| | 5 to 9 h | 9 to 12 h | 12 to 15 h | 15 to 19 h |
| --- | ---: | ---: | ---: | ---: |
| 3 or more | 4.1% | 7.2% | 8.7% | 6.4% |
| **4 or more** | **1.1%** (7 of 641) | 3.0% | 5.1% | 4.3% |

**In the blocks of the thesis,** at equal time followed, against 6 to 9 h. Computed after the score:

| Adults together | 12 to 15 h | 15 to 18 h |
| --- | ---: | ---: |
| **3 or more** | 2.55 (1.21 to 5.38) | **1.71 (0.74 to 3.94)** |
| 4 or more | 6.75 (2.23 to 20.44) | 5.82 (1.89 to 17.92) |
| Exactly 3 | 1.00 (0.42 to 2.37) | 0.42 (0.16 to 1.09) |

## What went wrong with the plan

**The line.** It fits a midday hump badly, and our made-up whales all followed an even rise. So the trial before the score could not warn us.

**The limit of three.** We gave two reasons for it. One or two adults are 88% of all clusters here, and families off Dominica are smaller than Galápagos groups. And a trial found the published effect too rarely with four. But off the Galápagos hunting whales come up in clusters of one to three, so four would have been the more faithful limit. Whether trios off Dominica are hunting whales we do not know.

A longer trial after the score gives [47% for four or more](../../experiments/afternoon-gathering/power4.txt), against 83% for three. The plan said "a third".

## How firm are the two sizes

The same changes for both. All were computed after the score, except the planned 2.79:

| Changed | Clock, 4 or more | Clock, exactly 3 |
| --- | ---: | ---: |
| As planned | 2.79 (1.24 to 6.28) | 0.29 (0.13 to 0.65) |
| Clock alone, time followed not held | 2.48 (1.31 to 4.71) | 0.56 (0.29 to 1.08) |
| The same day only, clock and following together | 5.14 (1.77 to 14.96) | 0.80 (0.39 to 1.64) |
| First hour of a follow, when the boat has just come | 4.36 (1.28 to 14.82) | 0.93 (0.36 to 2.40) |
| A follow ends after 1 h without a photograph, not 2 | 2.88 (1.48 to 5.62) | 0.61 (0.31 to 1.22) |
| The same after 4 h | 1.08 (0.37 to 3.15) | 0.27 (0.10 to 0.68) |
| **Time followed counted from the first photograph of the day** | **0.99 (0.29 to 3.40)** | 0.21 (0.08 to 0.56) |

**Trios show no rise. That they become rarer is not firm:** the fall is clear only when the time followed is held as a straight line and a follow may contain gaps of two hours or more.

More rows for four or more:

| Changed | Clock |
| --- | ---: |
| First hour after the first photograph of the day | 2.77 (0.77 to 9.95), 14 days |
| 2005 to 2010, partly the days of the thesis | 3.32 (1.28 to 8.65) |
| **2011 to 2016, new days** | **2.47 (0.75 to 8.17)** |
| No mature male that day | 2.10 (0.75 to 5.93) |
| Without 2010 | 2.17 (0.80 to 5.90) |
| Without any one day | 2.37 to 3.24, always above 1 |
| Days in a row counted as one | 2.79 (1.21 to 6.44) |

- **It does not stand on the new years alone,** nor without 2010 or without days with a mature male. All point the same way.
- **Clock and company are not separated.** If the time is counted from the first photograph of the day, the clock effect is gone and the time followed takes its place (1.48 for each 3 h, 0.89 to 2.48). For three or more adults that reading even gives the boat a yes (1.54, 1.07 to 2.21). Clock and time followed then run too close together to be told apart.
- **Our ranges are too narrow.** We gave each day the whales of another day, so that no clock can be left. A yes should then come in 2.5% of tries. It came in 6 to 8% for three or more and for four or more. A rise as strong as the real one for four or more came in about 4% (p = .042, against .011 by the formula).
- **We looked at four sizes.** At least one of them says "clock" in 14.5% of such tries.
- **Observers.** A photographer who notes large clusters more readily later in the day would give the same picture. The share of steps with any photograph hardly changes with the hour (57 to 62%).

## The Galápagos in 2023 do not show it

A later season by the same laboratory in the same waters has notes every five minutes on 28 days ([S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour)). This was a planned side row.

| Clock, 16.5 h against 7.5 h | At equal time followed, planned | Clock alone, after the score |
| --- | ---: | ---: |
| 4 or more adults together | 0.50 (0.19 to 1.32) | 0.38 (0.19 to 0.79) |
| Noted as socialising or resting | 0.74 (0.31 to 1.80) | 0.61 (0.30 to 1.24) |

**This season gives no sign of a rise.** Whales were together most often from 9 to 15 h and least after 15 h. Three limits:

- About 25 useful days of one season, and we did not test how trustworthy these ranges are.
- The two seas are not measured alike. Here a step exists only if a cluster was noted, and 54% of steps have four or more adults. Off Dominica steps without any photograph count too, and 3.8% have four or more.
- The source does not describe its columns, and we do not know how notes were chosen.

## A fault in the table of photographs

On 5 March 2010 cluster numbers 201026028 to 201026036 are used twice, in the morning and again from 10:22 for other clusters. Our rule joined them, so lone morning whales became "three adults" for hours. We kept the planned count. With reused numbers split:

| Adults together | Steps | Clock |
| --- | ---: | ---: |
| 3 or more | 387 instead of 398 | 1.25 (0.65 to 2.40) instead of 1.13, still NO by the planned rule |
| Exactly 3 | 178 instead of 189 | 0.33 (0.15 to 0.73) instead of 0.29 |
| 4 or more, 5 or more | no change | no change |

## What this does not say

- It does not refute the afternoon gathering, and it does not confirm it.
- No sound was used. Nothing here is about codas themselves.
- Hours in which no whale could be named leave no rows. Whales that rest without showing their tails may be missed. Nights are not covered.

**How it was checked.** The author agent wrote a [second program](../../experiments/afternoon-gathering/recount.py). Then another agent of the same model reviewed the study with [its own program](../../experiments/afternoon-gathering/check.py), written from the plan. Both give the same counts, factors and ranges. The review found the straight line, the unsteady trios, the wrong chance level and the reused numbers. No person has checked it.

**Correction, 24 December 2026.** The first version of this page gave as its main reason that trios and larger clusters "go opposite ways". It also said that a false yes for four or more was "a little above" our aim. Both were wrong as stated. No planned number changed.

## Next test

Photographs or notes from other years with **four or more adults and blocks of three hours fixed in advance**. With as many days as here a test finds the published size only about half the time, so it needs roughly twice as many: a rough estimate. The five-minute notes from the Galápagos since 1985, with the times at which whales were met, would do. They are not public as far as we know.

## Sources

Photographs: **Christine M. Konrad, Timothy R. Frasier, Hal Whitehead, Shane Gero** and the Dominica Sperm Whale Project ([S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0). Galápagos 2023: **Ana Eguiguren, Luke Rendell, Elizabeth Zwamborn, Isabel Fernandez-McAuley, Hal Whitehead** ([S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour), CC BY-NC-SA 4.0, no rows published). Earlier work on the hour of the day: **Hal Whitehead and Linda Weilgart** 1991, **Hal Whitehead** 1999, **Marina Milligan** 2013 ([S2543A](../../SOURCES.md#s2543a-gathering-by-hour-of-day)).
