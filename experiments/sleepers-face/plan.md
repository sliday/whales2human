# Plan · Which way do sleeping sperm whales face?

Frozen before any direction in a rest was computed. Owner @boris-timofeenko.

Sperm whales rest upright, like candles in the water ([T-1621](https://github.com/DenisSergeevitch/whales2human/pull/1621)). An upright body has no heading, but its back points somewhere. Three possibilities:

- **No matter.** They turn slowly and at random.
- **Toward the companion.** Two that rest side by side keep one position to each other, back to belly or belly to belly. Then the angle between them should be the same in all their common rests.
- **By the compass.** Lying cattle and deer line up with the magnetic field ([Begall and colleagues 2008](https://doi.org/10.1073/pnas.0803650105)). Then the backs of all whales should point the same way, or along one axis.

**Data:** 31 rests of 500 s or more on eight tags of [S06](../../SOURCES.md#s06-depth-and-posture), five whales. PINCHY and FORK shared five rests on 31 March 2015, LAIUS and SOPH four on 10 April. *Seen so far:* times, depth, pitch and heartbeat of these rests, never a direction. None of the tags has the known fault of its compass.

- **Direction:** where the back points on the horizon, from acceleration and magnetometer, once a second. Mean direction and its steadiness R (1 is fixed, 0 is all around) for the middle of each rest without the first and last minute. Magnetic north, no correction.

**Tests**, each at p < .025

1. *Companion:* for each second of a common rest the angle between the two backs, mean angle for the rest. How alike are these means over the rests of a pair: length of their mean vector, average of the two pairs weighted by rests. Chance: the rests of one whale matched with other rests of its partner, all 2,880 ways, each whale's own direction kept.
2. *Compass:* one mean direction for each tag from its rests, length of the mean vector over eight tags, once for directions and once for axes (angles doubled), the larger counts. Chance: the direction of each tag drawn at random, 20,000 times. FORK has three tags and SOPH two, so it is repeated with one direction for each whale.

**Undecided** if neither passes. With five and four common rests and five whales only a strong habit can be seen: the share of 300 made-up sets found is reported before the score, for a spread of 20, 40 and 60 degrees.

Without a vote: steadiness R, turns in a rest, and the angle to the sun.

**Check:** a second program that uses only the raw axes and no orientation angles of the files.

**Noted before the score.** For a spread of 20 degrees between rests or whales the test finds a companion habit in 99% of made-up sets and a compass habit in all, for 40 degrees 85% and 85%, for 60 degrees 31% and 31%. With random directions 4% and 2%. The direction of the back was checked on the same whales while they swim: from the angles of the files and from the raw axes it agrees within 2 degrees (`check.py --awake`). A first formula had been wrong there and was corrected. No rest was looked at for this.
