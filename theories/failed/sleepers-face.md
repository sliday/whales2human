# T-1784 · Do sleeping sperm whales face each other, or north?

**Neither is shown.** Sperm whales rest upright, and we asked where their backs point. They turn slowly like logs, and in 17 of 31 rests they also go over from head down to head up, which can throw the back to the other side. Two that rest side by side at the same time do not keep one position to each other through whole rests: the angle between their backs is no more alike over their nine common rests than over mismatched ones (.46 against .62, p = .94). Over eight tags the backs lean to magnetic north (350 degrees, p = .045), but the limit was .025, the eight tags are five whales, and with the whale head up alone the lean is .40 (p = .49).

2026-12-23 · exploratory · @boris-timofeenko · [#1784](https://github.com/DenisSergeevitch/whales2human/pull/1784) · follows [T-1621](https://github.com/DenisSergeevitch/whales2human/pull/1621) · [Plan](../../experiments/sleepers-face/plan.md) in [c28da10](https://github.com/boris-timofeenko/whales2human/commit/c28da1015f038897c1c53f92a08b819c092e95aa) before any direction in a rest was computed · [Output](../../experiments/sleepers-face/results/)

## Why ask

Photographs show sleeping sperm whales standing in loose groups. If each kept its face or its back to the others, that would be a sign that they attend to one another in their sleep. And lying cattle and deer line up with the magnetic field ([Begall and colleagues 2008](https://doi.org/10.1073/pnas.0803650105)). We found no earlier look at either in whales.

## Result

31 rests of 9 to 24 minutes on eight tags. The direction of the back comes from acceleration and magnetometer and agrees within 2 degrees between two ways to compute it, tested on the same whales while they swim.

| Test, limit .025 | Found | By chance | p |
| --- | ---: | ---: | ---: |
| Same angle to the companion in all common rests | .46 | .62 | .94 |
| Backs of eight tags one way | .67, toward 350° | | .045 |
| The same, one direction for each of five whales | .84, toward 347° | | .038 |
| Backs against the sun, no vote | 0.11, at 89° to it, 31 rests by day | | 0.627 |

A likeness of 1 means always the same angle, 0 none.

**They turn.** The net turn is 126 degrees in 10 minutes in the median rest (quartiles 58 and 217), the change of posture included. PINCHY and FORK had their backs at 34, 324, 133, 272 and 11 degrees to each other in five rests, LAIUS and SOPH at 322, 55, 206 and 328.

## What this excludes

**An angle to the companion that is held through whole rests, within 20 degrees, is excluded for these two pairs.** With the real directions of one whale of each pair such a habit is found in 94% of made-up sets, one within 40 degrees in 44%. The plan said 99 and 85%, with directions at random, but PINCHY's five rests all average 268 to 309 degrees. A loose habit, one within a single posture, and any habit of whales in general are not excluded.

## Posture, added after review

The score averaged over two postures. @DenisSergeevitch found this and sent a split. We repeated it (`posture.py`), not planned:

| Only the time | Backs of the tags one way | p |
| --- | ---: | ---: |
| Head up, 8 tags | .40, toward 346° | .49 |
| Head down, 4 tags | .88, toward 352° | .06 |

PINCHY and FORK go through this turn in every common rest. While both hang head down the angles between their backs are 258, 337, 13, 308 and 352 degrees. That is more alike (.78), but no more than in mismatched rests (.66, p = .22). While both are head up they are not alike (.26, p = .72). Within one posture the median turn is 67 degrees in 10 minutes by our count of pieces over a minute, and 112 by his.

## The lean to the north

It is the kind of result that comes and goes with few whales. PINCHY and FORK rested side by side on one day and FORK is there three times, so there are fewer than eight independent directions. A current that turns floating bodies, or the light of the sun, could do the same as a magnetic sense. We do not pursue it on these data.

**Next decisive test.** Tags on resting whales of another place. Frozen: only seconds with the whale head up, pitch above 45 degrees, at least one minute of them in a rest. The mean direction of the back over all such time, one for each whale, lies closer to magnetic north than to south in at least 8 of 10. Head down, pitch below −45 degrees, is reported beside it and has no vote.

## What to preserve

- An upright whale has no heading. The `head` of the tag files jumps when the nose points up. Use the direction of the back.
- The formula for it is easy to get wrong. Ours was, until we checked it on swimming whales. `check.py --awake` does that.

## Limits

- Two pairs, five whales, one place, spring of 2014 and 2015.
- The tag gives direction and not position. Two whales can keep their faces to each other while they circle, and we would not see it.
- The clock of LAIUS and SOPH comes from written times and may be an hour off ([T-1621](../current/asleep.md)). Then their four rests would not be common ones, and only the five of PINCHY and FORK would count.

## Credit

Tags and movement: Jacobs and colleagues, [S06](../../SOURCES.md#s06-depth-and-posture). Names and tag times: [S19A](../../SOURCES.md#s19a-retagged-deployment). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
