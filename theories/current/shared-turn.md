# T-1929 · Whales up to 10 km apart change course and speed in the same hour

**They change together.** What a whale's own last three hours do not foretell about its next hour, we call its news. For whales within 5 km of each other the news of the same hour agreed at **+0.70** on a scale from -1 to 1 (187 pair-hours, 14 pairs, p = .0001).
**It fades with distance:** +0.87 within 1 km, +0.33 at 5 to 10 km, not detected beyond 10 km. From 10 to 20 km there are only 27 pair-hours.
**It is not a lasting feature of the place.** Whales that passed the same spot on the same course on another day agreed at only +0.06.
**What it is not:** proof of a signal. That groups of sperm whales turn together, slowly, was described from a boat by [Whitehead (2016)](https://doi.org/10.1111/mms.12338). New here are the distances, the timing within an hour, and the test against the place.

@Danikanik · [#1929](https://github.com/DenisSergeevitch/whales2human/pull/1929). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/shared-turn/plan.md) · [output](../../experiments/shared-turn/output.txt) · [replay](../../experiments/README.md#shared-turn)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: GPS of 26 whales, no sound. Positions on whole hours. From the movement of each hour we take away what the whale's own last one and three hours foretell. Chance: the news of one whale is turned by a random angle for every six hours.

| Distance | Agreement (95%) | p | Pair-hours |
| --- | ---: | ---: | ---: |
| **Within 5 km (decides)** | **+0.70** | **.0001** | 187 |
| 0 to 1 km | +0.87 (+0.69 to +0.94) | .0005 | 69 |
| 1 to 2 km | +0.68 (+0.41 to +0.85) | .0005 | 47 |
| 2 to 5 km | +0.49 (+0.37 to +0.60) | .0005 | 71 |
| 5 to 10 km | +0.33 (+0.20 to +0.44) | .0005 | 87 |
| 10 to 20 km | -0.06 (-0.25 to +0.29) | .66 | 27 |
| 20 to 80 km | -0.05 (-0.23 to +0.24) | .69 | 115 |
| 80 to 300 km | -0.10 (-0.21 to -0.01) | .92 | 66 |

## Trying to break it

- **The place** ([second plan](../../experiments/shared-turn/place-plan.md), pushed before its score). In 3,140 pairs of visits to one spot on one course, at least a day apart, the agreement was +0.057 (p = .0002). A lasting slope or feeding ground has a small part. A place that made 20% of the news would have given about +0.21.
- **Wind, tide, or errors of the satellites** would reach whales 10 to 80 km away too. Nothing is seen there.
- **A current that carries both** ([current.py](../../experiments/shared-turn/current.py)) is too weak an explanation. It would have to change by 0.43 m/s on each axis from one hour to the next, in a way the last hours do not foretell. A change of 0.1 m/s gives an agreement of only +0.04, 0.2 m/s gives +0.15. The large changes agree best: where both whales changed by more than 0.8 m/s, 88% of the pairs of changes point within 45 degrees of each other (26 pair-hours, by luck 25%). With a tide fitted to each set and taken away the agreement is +0.69. Only the set of June 2008 shows a tide at all (0.13 m/s, p = .001). The current itself was not measured.
- **One pair or group.** Every pair with at least 8 hours is above zero, from +0.37 to +0.94. There are only **four** sets of whales that share neither a whale nor a near hour: +0.82, +0.45, +0.65 and +0.66. Without any one it stays between +0.53 and +0.78. (An earlier version counted six groups by date. One pair was in two of them, and one had no near hour.)
- **The day of tagging.** Later than 48 hours after the first fix of its own set it is lower but there: +0.49, p = .0005, 73 pair-hours of five pairs. (Corrected from +0.44, where the clock of one set began anew.)
- **5 to 10 km** rests mostly on one pair, 58 of 87 pair-hours, at +0.27. The other nine pairs give +0.44, p = .013.
- **Only rest and travel?** No. Turning left or right agrees at +0.57, speeding up or slowing down at +0.52 (both p = .0001).
- **The other hour.** One whale's news against the other's an hour later: +0.05, p = .26. A day, two or three days later: nothing.
- Four or six satellites, shorter gaps between fixes, steps of two hours: +0.64 to +0.77.
- A second program sharing no code, with another kind of chance: +0.699, p = .0005.

The checks on tagging, turning, single pairs, size and currents were chosen after the score.

## What this means for the question of the project

- Whales more than a few hundred metres apart cannot see each other. Something they hear, or something in the water they share for a few hours, such as moving prey, may keep them together. So may a habit or untagged whales between them. **These data cannot tell the two apart.**
- A forecast that uses only what the companion did an hour ago comes too late. That is why [its course](https://github.com/Danikanik/whales2human/blob/research/companion-course/theories/failed/companion-course.md) and [the way to it](https://github.com/Danikanik/whales2human/blob/research/towards-companion/theories/failed/towards-companion.md) did not help.
- [Shared course](../../discoveries/shared-course.md) found a common course at depth, and no common changes within minutes. Here the changes are common within an hour.
- *Later:* [T-2418](lost-and-found.md) asked if whales that drifted more than 40 km apart find each other again. In the Gulf of Mexico this is undecided (38 meetings, 27 by accident, p .15).
- *Later:* [T-2496](passing-strangers.md) compared strangers with companions in the Gulf of Mexico, by the day and not by the hour. Whales mostly apart before agree too (+0.59, companions +0.86), though the longest of those meetings joined groups that had been near before. Company or place stays undecided there.
- **A target for sound:** on tags with sound and position, look at the hour in which both whales turn, not at the next one.

## Limits

- By the day instead of the hour, whales near each other also move alike in six new seasons off the Bahamas, the Azores and in this gulf (+0.55 to +0.97). A seventh, Azores 2023, is too short to judge and may lie below 0. What the next season will show is undecided ([T-2551](next-collection.md)).
- One sea, March to June of 2007 and 2008, four independent sets of tagged whales. Straight lines between GPS fixes 15 to 90 minutes apart.
- Both programs were written by the same agent. A second agent of the same kind recounted the main number from this text alone (+0.699) and found the errors corrected above. That is no outside check. Other questions were scored on these tracks the same day.
- Pairs were tagged near each other, so nearly all are companions. Whether strangers that meet would turn together is not known.
- The hour is the finest step here. Who began is a separate question.
