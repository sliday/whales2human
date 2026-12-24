# Plan · Does the gap between searching clicks foretell where a sperm whale goes next?

Frozen after a look at Dominica and before any other sea was opened with this question. Owner @boris-timofeenko.

**Why.** A sperm whale waits for its echoes, so the gap between two clicks tells how far it listens. If it listens farther than usual for its depth, it may have set its mind on something deeper. **Then the clicks would show the next move before the body makes it.** Another whale in hearing range could read it too, since clicks carry for kilometers. Earlier tests here asked whether the pace of one whale foretells the move of *another* ([T-1581](../../theories/failed/depth-direction.md), [T-127](../../theories/failed/search-time.md)). This one asks about the whale itself.

**Data:** click times and depths of 150 tags in several seas, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). They have served other questions here, none about the later depth of the same whale from its gap.

**Built on Dominica** (`results/dominica.txt`): 15 tags, slope +0.071 (0.025 to 0.108), 11 tags plus. One version of the method, the one below, was tried there.

- **Search phase:** deeper than 70% of the greatest depth of the dive, no gap below 0.25 s or above 4 s from 40 s before to 45 s after.
- **Now:** logarithm of the median gap in the last 10 s. **Later:** vertical speed from 10 to 40 s ahead, plus is down.
- **Taken out within each dive:** depth and its square, the place in the dive and its square, vertical speed in the last 10 s and in the 20 s before with their signed squares, and the products of the speed with depth and place. So a whale that is already going down gives no credit to its clicks.
- **Unit:** the tag, 100 rows or more. Slope in spreads of both.

**The vote, on all tags outside Dominica:** mean slope above zero, one-sided p < .025, against the gaps of each dive moved round 500 times. The interval comes from drawing whole dates.

- **The clicks show the next move:** p < .025.
- **They do not:** p above, and the interval ends below +0.05. Else undecided.

**Beside, no vote:** each sea by itself.

**Rivals if it holds:** the tilt of the nose. A whale that points down listens farther, and it goes on to go down. The speed now and before takes most of that out, but a nose that has just turned down has not yet moved the body. On the tags of Dominica with posture this can be told apart, and it is looked at next.

**Power** is reported before the score. **Check:** a second program that compares, within a dive, moments of like depth and speed.

**Power, before the score:** 35 tags outside Dominica have enough rows, 7,811 in all (Azores 20, Gulf of Mexico 7, Norway 3, Mediterranean 2, Kaikoura 1, not named 2). A slope of 0.02 would be found in 69% of made-up sets, 0.04 always, with 1% false alarms.
