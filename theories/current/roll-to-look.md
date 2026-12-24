# T-1993 · Do sperm whales lie on a side to look sideways?

**Only when it is rolled over does a sperm whale bend more toward back and belly than toward its flanks. Upright it does not.** On a side 64% of the turning of its nose goes toward back or belly, on 22 of 22 tags, and upright 49%, on 10 of 22. Over all postures it is 59%. The nose swings 1.29 times as fast from left to right on a side as upright (18 of 22 tags, p = .0001). Both votes of the plan passed. But the plan supposed a back that bends more easily up and down in any posture, and **that reason is not borne out**. The split by posture was made after the score, by @sergey-nechaev in review. So whether whales lie down *in order to* look sideways stays open. Killer whales, from which the prediction came, show the same contrast between upright and side, and more strongly (41% against 62%). But belly up they turn mostly toward their flanks (30%) where sperm whales do not (61%).

2026-12-23 · planned test, both votes passed, below the mark for a strong claim · @boris-timofeenko · [#1993](https://github.com/DenisSergeevitch/whales2human/pull/1993) · [Plan](../../experiments/roll-to-look/plan.md) in [653a94a](https://github.com/boris-timofeenko/whales2human/commit/653a94af5d28a68cdb3ef125b6f0ab1e6d3baddb), before any turning was split along the axes of the body · [Output](../../experiments/roll-to-look/results/)

## Why ask

Sperm whales off Dominica are on a side, rolled by 45 to 135 degrees, for 45% of the time below 400 m, left and right in turn ([T-1869](https://github.com/DenisSergeevitch/whales2human/pull/1869)). Why is not known. The beam of the clicks leaves along the nose. If the back bends easily up and down and badly to the sides, a whale must lie down to sweep the beam from left to right.

## Result

66 hours at the bottom of dives, 22 tags, 14 dates. The nose within 60 degrees of level, moments of fast rolling left out.

| | Found | Tags | One-sided p over dates |
| --- | ---: | ---: | ---: |
| **Vote 1.** Turning toward back or belly, share of all | **59%** (even would be 50) | 22 of 22 | .00006 |
| **Vote 2.** Turning seen from above, on a side against upright | **× 1.29** | 18 of 22 | .0001 |
| The sharper half: turning up and down, on a side against upright | × 0.84 | 17 of 22 below one | .05 |
| Second program, the same three | 60%, × 1.35, × 0.85 | 22, 20, 16 of 22 | |

## Upright the leaning is absent

@sergey-nechaev recounted both votes with a program of their own and then split the first by roll. We get the same (`bands.py`). Exploratory, after the score:

| Roll | Time | Toward back or belly, share | Tags above half | Toward back or belly, degrees a second | Toward a flank |
| --- | ---: | ---: | ---: | ---: | ---: |
| **0 to 30, upright** | 26% | **49.1%** | **10 of 22** | 0.91 | 0.95 |
| 30 to 60 | 17% | 56.7% | 20 of 22 | 1.08 | 0.82 |
| 60 to 120, on a side | 29% | 64.1% | 22 of 22 | 1.28 | 0.71 |
| 120 to 150 | 14% | 61.8% | 21 of 21 | 1.26 | 0.78 |
| 150 to 180, belly up | 15% | 61.0% | 22 of 22 | 1.24 | 0.79 |

If the back simply bent more easily up and down, upright whales should show it. They turn as much toward the flanks. Two readings are left. Upright whales may steer to the sides more, which hides the supple direction. Or the leaning belongs to what whales do when they roll over, such as hunting. These data do not tell them apart. From upright to a side the one part grows by 40% and the other shrinks by 25%, so it is not only more movement in every direction.

**The two votes are not two confirmations.** Both measure how the split changes with posture.

**The nose swings toward the belly.** On a side a third of the turning seen from above is net turning to one hand, the side of the belly. So as the whale rocks from one side to the other the nose goes to and fro. The tie of side and swing is there on 22 of 22 tags, and it is weak (r = −.18 from second to second).

## Trying to break it

- **A tag that sits crooked.** With the axes tilted by 10 degrees in pitch or roll, each way, the share is 56 to 60% and the ratio 1.16 to 1.41, all with p below .004.
- **Fast rolling** left in: 57% and × 1.32.
- **A mistake of ours.** The second program at first gave a share of 49%. Its formula had the sign of the roll the wrong way round. We checked the sign by geometry alone, on five tags, without looking at any turning: the back leans to the left when the right side is up. With the right sign it gives 60%. The first output is kept in `check-wrong-sign.txt`.
- **Tags that had come off** ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). Sixteen records hold up to 45 minutes of a tag that floats up alone. Without them vote 1 is 59% on 22 of 22, vote 2 × 1.28 on 18 of 22, p .0001. Up and down it is × 0.85, p .056, so in the first program this half is not shown. The second program gives the same as before (× 0.85, p .014).
- **Killer whales** (`orca.txt`). Below 30 m they turn 2.6 times as fast on a side as upright, on 15 of 15 tags. But up and down they turn 1.9 times as fast as well, and over all postures 48% goes toward back or belly. **Split by roll** (`orca_bands.py`, after review by @DenisSergeevitch, who found the gap in our comparison) it is 41, 47, 62, 45 and 30% from upright to belly up, higher on a side than upright on 15 of 15 tags. Upright and belly up the flanks lead, on a side back and belly do. That is what an animal does that turns mostly level with the horizon, whatever its body allows. Sperm whales differ in the last band: belly up they keep to back and belly, 61%.

## What was known

- That whales bank to turn is known. Blue whales roll into a turn and then bend their back, which is more supple that way ([Segre and colleagues 2019](https://doi.org/10.1093/icb/icy121), abstract only read).
- Finless porpoises roll and are thought to sweep their beam over more water by it ([Akamatsu and colleagues 2010](https://doi.org/10.1242/jeb.037655), abstract only read).
- Sperm whales seem to scan by regular pitching and yawing in step with their clicks ([Laplanche and colleagues 2006](https://doi.org/10.1121/1.2184987), abstract only read). Seen from outside, a whale that pitches on its side yaws.
- **The question was put in 2011.** [Eva Hartvig](https://hdl.handle.net/10023/3139) studied the roll of 51 tagged sperm whales in four seas. At depth they were mostly on a side or upside down, by day and by night, so it was hardly for looking up at the light. As work for the future (page 86 of the thesis) the thesis proposes to test whether they roll when they change direction, by setting heading against roll. This page is that test. We found it only after the score, and searched the text of the thesis for any result on it and for a side, left or right, and found none.
- Rolling at the catch was measured by [Fais and colleagues (2016)](https://doi.org/10.1038/srep28562).
- **What we did not find elsewhere** is the measure in sperm whales: how the turning splits along the body, and how it changes hands when the whale lies down.

## What it means

- A whale on its side does sweep its nose faster from left to right. That this is why it lies down is not shown: the supple back that would explain it is not seen upright, and a gain of 30% is small for a whale that lies down half of the time.
- For [T-1894](scan-step.md), the even step sideways: the sweep it measures is made partly by bending on a side. Models of the turning need the posture.

**Next decisive test.** Tags from other seas with acceleration and compass. Frozen: on a side a share above 57%, upright one that is lower by 8 points or more, **and belly up (150 to 180 degrees) a share above 55%**, each with one-sided p < .025, on at least 8 tags. Without the last mark an animal that only turns level with the horizon, as the killer whales seem to, would pass. And a tag on the head, which would show whether the head turns on the neck.

## Limits

- The tag sits on the back. If the head turns against the trunk we do not see it.
- One island, all tags used before, some whales on two or three of them.
- Strokes are smoothed away below 0.08 Hz, so nothing is said about quick turns.
- 64% of the time the whales roll faster than 2 degrees a second and is not in the votes.

## Credit

The question: Eva Hartvig (2011). Movement: [S06](../../SOURCES.md#s06-depth-and-posture), with the Dominica Sperm Whale Project. Killer whales: [S1850K](../../SOURCES.md#s1850k-killer-whale-tags). The split by roll and the limit that follows from it: @sergey-nechaev, in review. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
