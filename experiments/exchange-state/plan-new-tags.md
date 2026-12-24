# Plan for new tags · Does `1+1+3` last longer while a whale rises than while it sinks?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 23 December 2026 · fixed before any new data. Program: [new_tags.py](new_tags.py).

**Prediction.** On the record of one tag, codas of the kind `1+1+3` last longer while the tagged whale rises than while it sinks. On the five days with both that we have, by 57% on average and by 28% on the day with most calls.

*Corrected on 24 December 2026, before any new data ([#2554](https://github.com/DenisSergeevitch/whales2human/pull/2554)).* **By the rules below the average is 42%, not 57%.** Our run on the old days left out sw16_133b without saying so. That tag is out of the main test because none of its codas is credited to its wearer, but here the codas of any whale count. By the rule for several tags on one day it stands for its day, with 18 codas sinking and 44 rising in place of 18 and 10. That day then gives +26% in place of +114%. The calls last longer while rising on all five days as before, and the second prediction does not change ([program](both_tags.py), [output](both-tags-output.txt)). The rules, the limits and the program for new tags are untouched.

**A limit we had not named**, asked for by @YevgeniyMovsesov, who [recounted this from the text of the plan](https://github.com/DenisSergeevitch/whales2human/pull/2554) and got 50 rising codas on sw16_133b, not 44. Only time on the whale counts. We take it from [deployments.csv](../behaviour-labels/deployments.csv), which ends this tag at 16,260 s. Six rising codas start 1 to 22 s after that. The table seems to be cautious here: the tag went on rising at about 1 m/s and shaking as on a swimming whale, and floated evenly at 0.2 to 0.3 m/s only from 55 s later. With the six codas that day gives +29% and the average stays at 42%.

**New data** means days that are not in S19A. Any clan that uses `1+1+3` will do. The codas may be the wearer's or another whale's.

| Rule | |
| --- | --- |
| Direction | Change of depth from 15 s before to 15 s after the start of the coda. Sinking or rising: more than 0.4 m/s |
| Left out | Codas above 10 m, where tables miss many. Time when the tag is not on the whale (named on 24 December 2026, the program expects depth cut to it) |
| A day counts | One tag with at least five such codas in each direction. Of several tags on one day the one with most in its rarer direction |
| Score of a day | Mean ln duration rising minus sinking. Codas of one five-minute piece are averaged first |
| **HOLDS** | At least five days, and one-sided p ≤ .05 when whole days change sign |
| **FAILS** | At least five days, and the mean is not positive or its upper 95% limit is under +15%, half of an effect of a third |
| Undecided, too few days | Anything else |

**Can it succeed?** With the spread between days that we saw, an effect of a third is found in 70% of tries with five days and 89% with six. With no effect about 5% read HOLDS ([output](new-tags-output.txt)).

**A second prediction**, added on the same day and also before any new data. While the whale is level (under 0.2 m/s), `1+1+3` lasts longer when it hangs at 8 to 25 m than when it is above 4 m. On our five days with both by 24%. The same limits and words apply. The two verdicts are read separately, and the first one decides about direction.

**What the holder of data needs to share: nothing but the printout.** It has totals by day without times, depths or names. The two input tables are described at the top of the program.

**What HOLDS would not show:** that the tempo is meant for anyone. The next question is whether it changes *before* the whale moves, and whether a second whale follows.

## What we tried first on open data

All were closed by rules written beforehand, before any duration was looked at.

- **May 2018** ([S04](../../SOURCES.md#s04-may-recordings)). Codas are marked, but the clips carry no time on the tag. We matched their sound to the hunting clicks of the tags in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), which have depths. Only 1 of 27 clips could be placed by the rule. We did not open the worksheets, so these durations are still unseen by us.
- **Hunting clicks in place of a tag.** On our tags codas in the ten minutes before the first hunting click of a deep dive were never made while rising, and in the ten minutes after the last one never while sinking (1,492 codas). So any recording with codas and hunting clicks could do. Off Hawaii ([#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539)) codas on both sides of a hunt come from one encounter, where we had asked for five. The Gulf of Mexico table ([#1765](https://github.com/DenisSergeevitch/whales2human/pull/1765)) has clicks for the first 50 s of each hour only.
- **Before the dive.** Does the tempo change while the whale still stays? Only six stays, three days, had five codas both long before and shortly before a dive. We had asked for eight from four.
- **Own movement or the companion's?** On four days with two tags, the two whales moved differently during only 3 of the wearer's `1+1+3`.
