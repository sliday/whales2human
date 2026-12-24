# T-1655 · Do one whale's feeding clicks tell another's next move?

**Not shown, in 2019 or in 2005.** A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. Nine tagged whales, in pairs on four dates of 2019 off Norway, let us ask what the buzzes of one say about *any* next move of the other: leaving the surface, ending the way down, ending the search at depth, ending the way up. Then we asked [three whales of 2005](#three-whales-of-another-year), and there of the usual clicks too.

- **2019, all four moves together: p = .22.** Links of 1.2 times the odds for each minute with a buzz, in all four moves, would have been found in all 300 tries.
- **No lead either.** After the score, the pair known to be close seemed to leave the surface sooner after its companion's buzzes. Fitted properly and counted as the best of 16, that is p = .18. An earlier version of this page called it a lead. [Review](https://github.com/DenisSergeevitch/whales2human/pull/1655) by @DenisSergeevitch and @RenatBogdanov found the mistake.
- **2005, new whales, rules set first:** buzzes and any move p = .13, buzzes and leaving the surface sooner p = .22, usual clicks and any move p = .47, before correcting for three tests.

@kateryna-che · [#1655](https://github.com/DenisSergeevitch/whales2human/pull/1655) · 22 to 23 December 2026 · exploratory, all dates reused. Question, plan, programs and checks by Claude through Claude Code.
[Plan, pushed before the score](../../experiments/buzz-next-move/plan.md) (`35218dc00`) · [output](../../experiments/buzz-next-move/output.txt) · [replay](../../experiments/README.md#buzz-next-move). Second part of [day talk](day-talk.md), where neither caller nor listener was known. Parent: [T01](../current/dive-intention.md).
2005: [plan, pushed before the score](../../experiments/buzz-next-move/other-night-plan.md) (`755c3d44d`) · [output](../../experiments/buzz-next-move/other-night-output.txt).

## The score of 2019

Minute records of [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Both whales wear a tag, and the field team marked the buzzes of each wearer. The cue is the number of the last five minutes in which the sender buzzed. It must tell more than the listener's own state, its time in it, its own buzzes, and whether the sender is searching at depth. For chance, one whale's record is slid against the other's 4,999 times.

| Next move of the listener | Minutes | Moves | Odds for each buzz minute | 95% | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Leaves the surface | 991 | 104 | ×1.18 | 0.99 to 1.40 | .055 |
| Ends the way down | 1,302 | 124 | ×1.00 | 0.89 to 1.12 | .98 |
| Ends the search at depth | 1,446 | 146 | ×0.90 | 0.75 to 1.06 | .23 |
| Ends the way up | 1,199 | 138 | ×1.07 | 0.95 to 1.19 | .23 |
| **All four** | | | | | **.22** |

**These are one-step slopes.** The scorer, set before the score, takes one step of a logistic fit instead of running it to the end. The plan did not say so. [Full fits](../../experiments/buzz-next-move/full_fit.py), added after review, give ×1.17 (0.98 to 1.39, p .08), ×1.01, ×0.91 and ×1.07, and p = .22 for all four.

**The verdict leans on one date.** Leaving out one date at a time gives p .20 (29 August), .36 (1–2 September), **.04 (12 September)** and .29 (16 September), or .20, .36, **.054** and .29 with full fits. Without 12 September the result sits at the planned bar of .05, driven by leaving the surface. That date holds a pair at least 5 km apart at one point, measured during a later sonar trial and not in the minutes scored here. This is one of seven planned variants, and the rule was set for all four dates, so the verdict stays. The other three give p .16 to .31.

**On a date left out the sender's buzzes make the forecast worse,** .536 bits lost a minute against .529 without them. The listener's own past does not help there either (.530 against .497 from its state alone), so this forecast is a weak judge.

## Not a lead: leaving the surface in the close pair

[An earlier check](norway-pair-separation.md) found that only 241a and 241b, on 29 August, have positive evidence of staying close, and [their clicks](range-and-step.md) put them 0.2 to 2.4 km apart. Two other pairs were at least 5 and 23 km apart at some point. For 259a and 259b it is uncertain. So we looked at each date after the score.

| Pair | Leaves the surface | One step | Full fit | 95% of the full fit |
| --- | ---: | ---: | ---: | ---: |
| **241a/b, close** | 46 | ×1.74, p .003 | **×1.59, p .011** | 1.13 to 2.20 |
| 244a/245a, far | 14 | ×1.74, p .23 | ×1.79, p .29 | 0.11 to 21 |
| 255b/c/d, b and c far | 34 | ×0.90, p .26 | ×0.90, p .23 | 0.76 to 1.10 |
| 259a/b, unknown | 10 | ×1.54, p .40 | ×1.16, p .67 | 0.10 to 73 |

- **It is the best of 16 cells,** four moves on four dates. Sixteen times .011 is .18. This page first said .05, from the one-step number. Here the one-step slope overstated the link.
- **The sender's dive phase explains part of it.** With its state and its time in that state held, ×1.39, p = .06.
- **Buzzes not yet heard,** of the next five minutes, held the same way: ×1.24, p = .22. The past ones are not shown to tell more.
- **Uneven.** 241a as the listener ×1.31 (p .22), 241b ×2.11 (p .02). First half of the record ×0.85, second ×1.45.
- In plain counts the listener left in 27 of 359 minutes (8%) after no buzz, 10 of 98 (10%) after one or two buzz minutes and 9 of 46 (20%) after three to five. The field team logged these two as diving in step, which can do the same.

This is no evidence of listening.

## Limits

- **Nobody measured that a buzz reached the listener.** Buzzes are fainter than usual clicks, and at least two of the pairs were kilometres apart. Part of this sample may be whales that could not hear each other.
- The table of 2019 has no usual clicks. Only the one night of 2005 speaks about them.
- The state of a minute comes from the authors' model, which also sees the minutes after it.
- Odds up to 1.4 stay possible for leaving the surface. "Not shown" is not "absent".
- [Second program](../../experiments/buzz-next-move/recount.py), no shared code: same minutes and moves, p = .195. The same agent wrote both.

## Three whales of another year

The page asked for a new test with the rule fixed first, a full fit, the sender's dive phase held, and sounds heard compared with sounds not heard yet. Three whales tagged off Norway on 18 July 2005 allow it ([S148M](../../SOURCES.md#s148m-norwegian-minute-records), 659 minutes shared by all three). That table also has the **usual clicks**, which are loud and carry much farther than buzzes.

| Next move of the listener | Minutes | Moves | Odds for each buzz minute (95%) | Odds for each minute of usual clicks (95%) |
| --- | ---: | ---: | ---: | ---: |
| Leaves the surface | 776 | 110 | ×1.08 (0.90 to 1.28) | ×1.17 (0.92 to 1.47) |
| Ends the way down | 640 | 98 | ×1.13 (0.97 to 1.29) | ×1.22 (1.01 to 1.51) |
| Ends the search at depth | 1,386 | 110 | ×0.94 (0.83 to 1.08) | ×0.98 (0.78 to 1.19) |
| Ends the way up | 656 | 92 | ×1.05 (0.89 to 1.21) | ×0.94 (0.74 to 1.18) |

Each listener minute counts twice, once for each sender. For chance, each whale's whole night is turned against the others', 4,999 times.

| Planned test | p | Corrected for three |
| --- | ---: | ---: |
| Buzzes, any of the four moves | .13 | .40 |
| Buzzes, leaves the surface sooner | .22 | .43 |
| Usual clicks, any of the four moves | .47 | .47 |

- **The size seen in 2019 did not come back.** ×1.59 would have been found in 98% of tries. The interval ends at ×1.28. The ×1.17 of all pairs of 2019 stays possible, and was found in only 30% to 48%.
- **What was heard told no more than what was not heard yet:** p = .70 for buzzes and .21 for usual clicks, over all four moves.
- **The best "leaves the surface sooner" comes from whales that could not hear a buzz.** 186a and 186b, 40 to 54 km apart in 2017: ×2.58, p = .03 for buzzes and p = .02 for usual clicks. It rests on 11 departures, so it may be luck. It shows how easily such a link appears without hearing.
- **One of 18 planned checks of the four-move score crosses .05.** Without 199b, buzzes give p = .044. The other rows for the 2005 whales give .085 to .99. Leaving out the two hours after an unknown sonar: .46 and .24.
- How far apart the three were is not known. 199a and 199b, seen a few hundred metres apart once, give ×0.77 for leaving the surface after buzzes and p = .69 over all moves.
- [Second program](../../experiments/buzz-next-move/other_night_recount.py), no shared code: the same minutes, moves and slopes to four decimals, p .15, .25 and .48 with its own chance. The same agent wrote both.

## Corrected on 23 December: the clocks of 2019

The first scorer matched the minutes of two tags by their number. They begin up to 43 seconds apart, so in five of the twelve directions the sender's last minute ran into the listener's next one. The plan had promised that the cue is known before. [Read one minute earlier](../../experiments/buzz-next-move/clock_fix.py) in those directions, **no verdict changes**, and the links get a little weaker over all four moves.

| Full fits | As scored | With the clock rule |
| --- | ---: | ---: |
| All four moves, all dates | p .22 | p .30 (one step: .21 and .28) |
| All four moves, without 12 September | p .054 | p .086 |
| Leaving the surface alone, all dates | ×1.17, p .083 | ×1.17, p .077 (one step: .053 and .047) |
| 241a/b leave the surface | ×1.59, p .011 | ×1.50, p .015 |
| 241b listens to 241a, which ran 35 s over | ×2.11, p .017 | ×1.92, p .029 |

With the planned one-step slope leaving the surface alone now falls just under .05, not corrected for four moves. Without 12 September leaving the surface alone gives ×1.46, p = .009 (.006 as scored). It was picked after the score from one of seven variants and four moves, and it is this link that 2005 did not repeat. The numbers in the sections on 2019 above are as first scored.

## What would settle it

**A new pair known to stay within a kilometre or so,** with buzzes marked on both tags, and longer than the 659 minutes here, which find ×1.2 in only 56% to 72% of tries. The close pairs in the click lists of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) are a first place to look. This session could not reach that file. [T-1577](../current/next-move.md) asks the same of codas and of a companion's movement, off Dominica.
