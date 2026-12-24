# Packet 03 - after seeing the unmasked counts

Given afterwards: 2003-09-10 15, 2018-05-20 11, 2019-08-29 16, 2021-08-03 4, together 46 hunts of 8 listeners.
My blind result: 14, 11, 16, 4 = 45 hunts of 8 listeners. choices.md, calc.py and result.json are unchanged.
Everything here was run knowing the target, so it is not a blind result.

## Answer
Yes, one reading: **rule 5(a)**, which companion hunts count. I had asked that the *start* of the companion's hunt be seen (first run of a tag beginning 480 s or more after its record).
I would drop that and count every hunting run of the companion, seen start or not, its phase counted from its first listed click.

**Why.** The text asks for "both ends seen" only of the listener's hunts. Of the companion it says "hunted for at least 10 of the 20 minutes". The seen start was my own addition, made because a phase needs a start.
choices.md did not list the reading without it, which was a gap in my list of readings.

**What it changes.** One hunt comes in: sw03_253a, first click at 678.1 s. Its only companion hunting then is sw03_253b, in its first run, which begins at tag second 148 and so has an unseen start. It covers 19.1 of the 20 minutes.

**How sure.** The total alone would only have told me that one 2003 hunt was missing, not which rule was wrong. I found the rule by trying 14 other readings, and only this one gives all four dates.
Equal counts do not prove the same 46 hunts. One thing outside the counts agrees: the plan prints a spread of the stay of 3.3 min; within listeners I get 3.29 with this reading and 3.08 with my first (dividing by n).
One does not: the plan's spread of the cue is 1.54, and I get 1.59 (first reading 1.47), so some detail of the cue still differs.

## Counts by date under each reading tried
| Reading (one change each) | 2003 | 2018 | 2019 | 2021 | All | Listeners |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| As taken | 14 | 11 | 16 | 4 | 45 | 8 |
| **Companion's start may be unseen** | **15** | **11** | **16** | **4** | **46** | **8** |
| Companion: whole hunts only | 13 | 10 | 16 | 4 | 43 | 8 |
| Companion: whole hunts of 20-70 min only | 13 | 10 | 12 | 4 | 39 | 8 |
| Every start taken as seen, listener too | 16 | 11 | 16 | 4 | 47 | 8 |
| Every end taken as seen, listener too | 15 | 12 | 16 | 4 | 47 | 8 |
| Clicks on both tags judged per pair | 14 | 11 | 16 | 4 | 45 | 8 |
| Clicks on both tags: only the first of the five | 14 | 11 | 16 | 4 | 45 | 8 |
| Clicks on both tags: from all clicks, not only usual | 13 | 11 | 16 | 4 | 44 | 8 |
| Median depth over all clicks of the run | 14 | 11 | 16 | 4 | 45 | 8 |
| Usual click: a gap of exactly 0.2 s allowed | 14 | 11 | 16 | 4 | 45 | 8 |
| 10 of 20 minutes summed over companions | 14 | 11 | 16 | 4 | 45 | 8 |
| No 10-minute rule for the companion | 14 | 13 | 19 | 10 | 56 | 9 |
| No lower limit of 20 min | 14 | 11 | 16 | 4 | 45 | 8 |
| No upper limit of 70 min | 14 | 11 | 17 | 4 | 46 | 8 |

Run before I knew the counts (in result.json): clicks-on-both-tags rule only on 2018 and 2021: 16, 11, 20, 4 = 51; without that rule: 16, 12, 20, 8 = 56;
Norway only before the first sonar: 14, 11, 0, 4 = 29; no baseline rule: 14, 11, 25, 4 = 54.

## Score under the matching reading (9,999 draws)
| | As taken (blind) | Companion's start may be unseen | Same, but such a hunt not used for the usual number |
| --- | ---: | ---: | ---: |
| Slope, min per buzz per ten minutes | 0.138 | 0.296 | 0.269 |
| One-sided p | .365 | .214 | .235 |
| Lowest slope without one date | -0.411 | 0.074 | 0.049 |
| Slope of the next 20 minutes | 0.199 | 0.129 | 0.178 |

The verdict stays **not supported**, because p > .05. The reasons change: steps 2 and 3, which failed in my blind result, hold under the matching reading. One hunt of 46 does that, so those two steps are fragile here.

Scripts: after_counts.py (all readings), after_counts2.py (scores). No published result was seen beyond the counts in the message.
