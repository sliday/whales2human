# Plan: do whales kilometres apart drift in hunting depth together over the hours?

23 December 2026. @katymyk with Claude Opus 5.6 through Claude Code. Committed before the score. It answers what [T-1401](../../theories/current/shared-layer.md) left open.

**Question.** Whales of one day share a hunting depth that drifts over the hours (T-1401). If a wide layer of prey rises and sinks, whales kilometres apart should drift alike too. If whales drift alike because they stay together, whales apart should not.
T-1401 could not tell: seven pairs apart, and the four at a known distance were exposed to sonar.

**Closest results.** [T-1566](../../theories/current/same-depth-again.md) and [T-1603](../../theories/failed/far-depth.md) by @Danikanik use the same whales. They ask if two whales are nearer in depth in the *same dive* than in the dives beside it. Close companions are, whales 3 to 20 km apart are not. That score takes slow drift out on purpose, and T-1603 says that the question of drift over hours stays open. Here the drift is what we score. The dives are the same, so this is a new question on used recordings and not a new sample.

**Data.** Irvine, Mate, Palacios and Follett (2019), [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0: depth once a second and GPS, times in UTC, no sound. Files `accessory.csv.zip` and `gps.csv`, hashes in `goc.py`.

**Whales and time.** 4400837, 4405841, 4405843 and 4405963, tagged on 27 March 2007, from 27 March 21:50 UTC. 4400829, 4405883, 4405910 and 4405922, tagged on 2 April, from 3 April 00:00 UTC. To the end of each record. Both starts are those of T-1566 and T-1603.

**Hunt.** A dive runs from the first to the last second at 10 m or deeper. It counts if it reaches 200 m, does not begin in the first 60 samples of the record and ends before the record does. The hunt is the time from its first to its last second at 200 m or deeper, at least 10 minutes. Hunting depth is the median of the depths deeper than 80% of the greatest depth of the dive, in metres. T-1401 used clicks and there are none here.

**Unit.** One whale on one local date (UTC-7), by the middle of the hunt. T-1401 used one tag record, mostly shorter than a day.

**Match.** Two hunts of two whales on one local date that overlap by at least 5 minutes, as in T-1401. Distance is taken at the middle of the overlap from GPS, on a straight line between fixes at most four hours apart. Matches without it are left out. A pair counts on a date, in one arm, if both whales have three matched hunts there.

| Arm | Distance | Pair-days | Dates | Matches |
| --- | --- | ---: | ---: | ---: |
| **Near** | under 3 km | 19 | 8 | 215 |
| **Apart** | 3 to 20 km | 15 | 8 | 161 |
| Far, second place | over 20 km | 13 | 5 | 134 |

**Score and chance** are the functions of [`shared_layer.py`](../shared-layer/shared_layer.py), unchanged. For each match multiply how far each hunt is from its own whale's mean depth of the date. Sum, and divide by the sum over pairs of the root of the product of the two weighted sums of squares. +1 is full agreement and 0 none.
Chance: the depths of each whale on each date are turned round by their own random number of places, 9,999 times. One-sided.

**Rule**, that of T-1401:

- **A wide layer** if Apart has p at most .05.
- **Being together** if Near has p at most .05, Apart does not, and near minus apart has a 95% interval above zero (dates drawn with replacement, the same draw for both arms, 4,999 times).
- **Undecided** otherwise.

**Power**, on made-up depths at the real hunt times ([all rows](power.txt)). Share is the part of the variance in common.

| Share near / apart | Rule says, memory of 1 h and 3 h |
| --- | --- |
| none / none | undecided in 93% and 92% |
| .5 / .5 | a wide layer in 100% and 98% |
| .5 / none | being together in 86% and 72% |
| .5 / .25 | a wide layer in 72% and 55%, being together in 22% and 26% |

**If Apart passes, is it the time of day?** Whales may all hunt deeper at one hour of the day, by habit or because prey rises at night. Each partner is replaced by itself or a tagged neighbour on another date at the same clock time. If those agree as well, what the whales share is the clock and not the drift of that date. This will be written beside the verdict.

**Checks without a vote.** The pair 4405883 and 4405910, which was near on some dates and apart on others, alone and left out. Under 1, 1 to 5 and 5 to 20 km. Overlap of 1 and 20 minutes. Log depth. A straight trend taken out of each whale and date. Without any one date. A second program that shares no code.

**Known before the score.** The counts above, the results of T-1566 and T-1603, and that a whale's next dive resembles its last ([T-1567](../../theories/current/dive-memory-again.md)). In the same dive the leftovers of close companions go together (+.27) and those at 3 to 20 km do not (-.03), so Near is likely to pass. I have not compared the slow drift of two whales, nor looked at depth by the hour of the day.

**Limits known in advance.** One sea and eight whales. Most near pairs are of March and most apart ones of April. Three whales carry most of Apart. No sound, so nothing here can say what a whale heard.
