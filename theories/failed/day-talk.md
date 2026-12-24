# T-1655 · Do the codas of a day tell what the group does that day, or the next?

**Not shown.** Off the Galápagos in 2023 one team recorded calls and also wrote down, every five minutes, what the whales at the surface were doing. We put the two together for the first time here.
A **coda** is a short pattern of clicks. The length, the rhythm and the "vowel" of a day's codas did not go with how much the group socialised.

- **Same day** (21 days): no link, p = .63. A strong one (true correlation .7) would have been found in 91% of tries, a middling one (.5) in only 36%.
- **Next day, beyond the day itself** (15 days): p = .13. This is **undecided**. The test finds even a strong link in only 68% of tries.

So a strong tie between the form of the calls and the group's state is unlikely on these days. Weaker ties, and any answer within minutes, stay open.

@kateryna-che · [#1655](https://github.com/DenisSergeevitch/whales2human/pull/1655) · 22 December 2026 · exploratory. Question, plan, both programs and the checks by Claude through Claude Code.
[Plan, pushed before the score](../../experiments/day-talk/plan.md) (`9f23be06d`) · [output](../../experiments/day-talk/output.txt) · [replay](../../experiments/README.md#day-talk). Parent: [T01](../current/dive-intention.md).

A [second part](buzz-next-move.md) asks the same of tagged pairs, where caller and listener are known.

## Why we asked

Nearly all listener tests here take the next move from a tag. (The plan says all. That is wrong: [newborn contacts](../../SOURCES.md#s237m-newborn-contacts) came from video.) Notes of what a group was doing had not been used. They also touch a rival that many pages name: the *situation* may shape the calls and the behaviour alike.

## The score

Codas from [S03](../../SOURCES.md#s03-galapagos-codas), behaviour from [S1645E](../../SOURCES.md#s1645e-galapagos-group-behaviour). The unit is a day, because S03 gives no time of day. The outcome is the share of five-minute notes that say "socialising". Days are compared only with near days of the same block, since groups differ in dialect. For chance, the days' behaviour is dealt out again inside each block.

| Form of the day's codas | Same day, r | Next day, r |
| --- | ---: | ---: |
| Clicks in a coda | +.27 | +.32 |
| Unevenness of the gaps | −.18 | +.38 |
| Share of the vowel *i* | −.23 | −.55 |
| **p for the largest of the three** | **.63** | **.13** |

**The vowel rests on far fewer codas than the other two.** The source gives no vowel for 313 of the 687 codas. On the 21 scored days 346 of 640 have one, 5 to 25 a day, against 8 to 53 codas for clicks and gaps. Without the vowel the joint p is .53 for the same day and .30 for the next. With only days of ten or more known vowels it is .67 (20 days) and .10 (13 days). [Checks](../../experiments/day-talk/review.py) added after review.

**The 15 days of the forecast** lie in four blocks: 17 and 20 to 22 February, 22 and 23 March, 8 to 11 April, 29 April to 3 May, each with the day after it. 15 February has only itself in its block and drops out. **17 February is followed by the 18th, which has behaviour notes but no codas,** so the plan's blocks do not list it. The scorer lets it in by a special case, set before the score but not written in the plan. It falls between 17 and 20 February, with no change of group known between them. Without it, after the score: 14 days, p = .08, vowel r −.62. Still above the planned .025.

The plan asked for .025 on the smaller p. On a day of nothing but socialising a coda had 10% more clicks than on a day without any, and −8% to +29% fits.

## Attempts to turn it round

- **Is the form just noise from day to day?** No. Odd and even codas of a day agree. The day means are reliable at .70, .87 and .74. The calls do change between near days, but not visibly with the state.
- **Other definitions,** all planned: resting counted in, adults as weights, mixed states out, medians, days with few codas out, each block out. Same day p .36 to .79. Next day p .05 to .74.
- **The vowel is the nearest to a lead,** and it is not one. Alone it has p = .06 for the next day. It leans on 29 April to 4 May: without those days r is −.30 and the joint p .74. Leaving out 8 to 12 April instead gives p = .050, the lowest of 24 rows.
- **Turned round,** with the day before as the outcome: p = .20.
- **Going down instead of socialising:** more fluke-ups on days of uneven codas, r +.53, p = .09. No decision was tied to it.
- A second program sharing no code gives the same days and correlations, p = .64 and .11.

## Limits

- **Nobody heard anybody here.** Callers and listeners are unknown, and a day is far too long for an answer. No claim about a listener follows, for or against.
- S03 holds about 30 codas for most days, whatever the whales did. **It is a quota, so counts of codas a day say nothing about how much they called.** The known link of codas with socialising could therefore not be used to check that the method works.
- A day's 30 codas may come from one hour and one or two callers. The reliability above then flatters the day means.
- Groups are known on 10 of the dates only. A change of group inside a block would add noise.
- One season, five blocks, 21 days. Both programs were written by the same agent.

## Note of 24 December 2026

[T-2543](../current/afternoon-gathering.md) splits the same behaviour notes by hour of the day. In 2023 the whales were noted as socialising or resting in 48 to 55% of the steps before 15 h and in 37% after it, though this difference is not shown beyond chance. So a comparison within a day should hold the hour still. The result here compares whole days and does not change.

## What would settle it

**The clock times of the 687 codas.** The behaviour table has 1,183 five-minute steps on 28 dates, with the number of adults and the animals that raised their flukes to dive. With times, one can ask whether a coda in one step tells who goes down in the next, beyond the state already seen. That is the listener test this project lacks, on whales without tags, and it needs no new field work.
