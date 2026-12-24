# T-1387 · A whale did not return to the depth where it had just hunted well

**Failed: that a hunt with many feeding buzzes is followed by a hunt at the same depth.** On 29 dates more buzzes did not bring the next hunt nearer (-.18, one-sided p = .997).
The sign is the opposite of what we predicted, but that is not stable: it shrinks to -.07 with two other reasonable choices ([below](#the-opposite-sign)), and without the whales exposed to sonar it is not shown (-.11, two-sided p = .27), which half as many dates cannot settle.

*Corrected 2026-12-23 in [#2373](https://github.com/DenisSergeevitch/whales2human/pull/2373), after [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko:* 18 of the 35 tags are from whales exposed to sonar. We had written only "some". See [Without the exposed whales](#without-the-exposed-whales).

**Why we asked.** To say that one whale changed another's next move, we need to know what sets that move without company. [T-1376](https://github.com/DenisSergeevitch/whales2human/pull/1376) found that neighbouring hunts are alike in depth and left open why.
Staying where the food was is the simplest reason. It does not hold here.

@Danikanik · [#1387](https://github.com/DenisSergeevitch/whales2human/pull/1387). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/good-hunt/plan.md)
· [output](../../experiments/good-hunt/output.txt) · [replay](../../experiments/README.md#good-hunt). About single whales. It says nothing about communication.

## The test

A buzz is a run of clicks less than 0.1 s apart, made when a whale closes in on prey. It marks an attempt, not a catch. 35 tags list enough of them: 379 hunts on 29 dates, 21 of the tags off Norway.
For each hunt we ask how much nearer in depth the next hunt is than the whale's other hunts of that day, and whether that goes with buzzes per hour. Chance puts the buzz rates of a whale's hunts in random order.

| | Correlation | One-sided p for "more buzzes, nearer" |
| --- | ---: | ---: |
| **Next hunt, the planned score** | **-.18** | **.997** |
| Hunt before | -.08 | .89 |
| Next minus before | -.09 | .90 |
| Off Norway, 18 dates | -.20 | .99 |
| Warm water, 11 dates | -.14 | .89 |
| Three other limits for a buzz | -.12 to -.15 | .96 to .99 |
| Without any one date | | .99 or more |

If a whale covered only half of the usual depth change after its best hunt, the test would have found it 98% of the time, at three quarters 58%. So a clear return is unlikely, a slight one is not excluded.

## The opposite sign

All of this was done after seeing the score. Two-sided p.

| Version | Correlation | p |
| --- | ---: | ---: |
| As planned | -.18 | .006 |
| Depth and length of the hunt taken out | -.18 | .006 |
| Number of buzzes instead of the rate | -.16 | .017 |
| Nearness as a share of the usual distance | -.14 | .034 |
| Plain change of depth, not compared with other hunts | -.15 | .019 |
| **The same, with distance from the usual depth taken out** | **-.09** | **.19** |
| Going deeper next, rather than shallower | -.07 | .28 |
| Depth from all clicks, not only the usual ones | -.11 | .09 |
| Only whole hunts as neighbours | -.13 | .06 |
| **Both of these** | **-.07** | **.36** |

The last three rows come from [@yesetsissenov's recount](https://github.com/DenisSergeevitch/whales2human/pull/1387). We get the same numbers. **The plan did not state either choice:** hunts cut short by the record count as neighbours, though never as the hunt whose buzzes are scored,
and depth is the median of clicks more than 0.2 s from their neighbours. The verdict "not shown" holds in all four versions.

- **It might mean** that a whale moves on after using up a patch, or that prey scatter. Nothing here tells these apart.
- **It is not shown to be a reaction.** The hunt before leans the same way, and next minus before is not clear of zero.
- **Several reasonable versions are not significant.** The sign was also chosen by the data. It is a weak lead at most.

## Without the exposed whales

The click table does not say which whales were exposed to sonar. Its authors mark 32 of 150 tags in another file, and [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) lists them. We used 18 of those. [Plan](../../experiments/sonar-recheck/plan.md) pushed before the recount.

| | As merged | Without exposed tags |
| --- | ---: | ---: |
| Tags, dates, whole hunts | 35, 29, 379 | 17, 14, 155 |
| **Planned score, one-sided p** | -.18, .997 | **-.11, .87: still not shown** |
| Opposite sign, two-sided p | .006 | **.27** |
| The same, depth and length of the hunt taken out | .006 | .050 |
| The same as plain change of depth, distance from the usual depth taken out | .19 | .10 |
| **Depth from all clicks and only whole hunts as neighbours** | -.07, .36 | **+.03, .82** |
| A second program | -.17 | -.09, as low in 281 of 1,500 |

- **The verdict stays, but it is weaker.** A whale that covers half of the usual change of depth after its best hunt would now be found in 87% of tries, three quarters in 26%.
- **The opposite sign is neither shown nor refuted by this.** It is still negative on 10 of 14 dates. Of random sets of 14 of the 29 dates 58% also lose p ≤ .05, 9% as much as here (corrected 24 December: 52% and 8% came from a program that drew a new set for every tag, found in the review by @DenisSergeevitch). The exposed whales alone give -.22 (p = .012), and they are not shown to differ from the others (p = .39). In the version of the last row the sign turns.
- **This is no effect of sonar.** All exposed whales are from Norway, 18 of our 21 Norwegian tags. Leaving them out leaves out a population as much as an exposure. A finer way, not tried here, would keep their hours before the first sonar run ([S164F](../../SOURCES.md#s164f-double-deployments)).
- The points of this list and the last row come from the review of [#2373](https://github.com/DenisSergeevitch/whales2human/pull/2373) by @siriusfreak.

## Limits

- Buzz marks come from several teams. Many tags list none and are left out. Some marks may belong to a whale nearby.
- Median depth of the clicks is a blunt measure of where a whale fed. More than half of the tags were exposed to sonar ([recount without them](#without-the-exposed-whales)).
- A second program sharing no code finds the same 35 tags and 379 hunts and gives -.17. The difference is how ties are ranked.

## What would settle it

Freeze the opposite prediction, "more buzzes, a larger change of depth", and score it on new tags with buzz marks. Depth of each buzz instead of the whole hunt would sharpen it.
For listener tests the lesson is plain: the success of a whale's own last hunt does not give a ready forecast of its next depth.
