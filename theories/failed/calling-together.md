# T-1710 · A call before leaving does not forecast that two whales leave together

**Failed as a forecast. Whales that had just called near the surface did not reliably leave together.** Two companions rest at the surface, and each then dives. If a coda was listed from ten minutes before both were up until a minute after, we forecast that they leave together.
On five known dates this held for 6 of 8 such rests, but these were days when companions often left together anyway: by chance 5.0 of the 10 joint rests would hold a coda, and 6 did (**p = .30**). On four other dates 5 rests had the cue and **none ended together**. Four of those five come from one pair.

**A tempting count falls with it.** A coda anywhere in the rest was listed in 8 of 10 rests that ended together and 2 of 15 that ended apart. The joint rests were also longer, in all 18 same-date comparisons. Over equal time the difference is +23 points, p = .19.

@whiterabbit74 · [#1710](https://github.com/DenisSergeevitch/whales2human/pull/1710) · 22 December 2026 · exploratory, on reused dates. Question, plans, scoring and recount by Claude (Opus 5.6) through Claude Code
· [plan 1](../../experiments/calling-together/plan.md) and [plan 2](../../experiments/calling-together/plan-2.md), each public before its score · output [1](../../experiments/calling-together/output.txt) and [2](../../experiments/calling-together/output-2.txt) · checks [1](../../experiments/calling-together/checks-output.txt) and [2](../../experiments/calling-together/checks-2-output.txt) · [replay](../../experiments/README.md#calling-together)

**Two of the nine new rests end in a sensor fault** (added 23 December 2026, [check](../../experiments/plan-gaps/pressure-fault.md)). 133b lies at the surface, and for about 1.5 s its pressure record breaks and shows 291 m. The program reads a dive. Without the fault the new dates have 3 rests with the cue out of 7, and none ended together (chance .040, not .009). In test 1 it is 0 of 7 with a coda, not 1 of 9. The verdict rests on the known dates and does not change. The numbers on this page are for the pressure as recorded.

## Why we asked

If companions agree on a dive by calling, a rest with calls should end with both leaving. [T-1405](last-minute.md) found no coda in the last minute before leaving. In passing it counted codas in the whole rest, 8 of 10 against 2 of 15, and warned that long rests may explain it. Nobody had tested that on other dates or over equal time.

## The tests

Both whales are above 10 m for at least a minute, and each then dives below 200 m. Together means that they leave within 60 s of each other. A coda counts on either tag, whoever made it.

| Rests with a coda | Left together | Left apart | Planned score |
| --- | ---: | ---: | --- |
| **Test 1**, during the rest, known dates (5) | 8 of 10 | 2 of 15 | over equal time +.23, p = .19 |
| Test 1, new dates (4) | 0 of 0 | 1 of 9 | untested, 3 calling rests needed |
| **Test 2**, while coming up, known dates | 6 of 10 | 2 of 15 | within dates p = .30 |
| Test 2, new dates | 0 of 0 | 5 of 9 | none of 5 together, chance .009 if the known share held |

Test 1 decided nothing. We wrote test 2 after seeing it, to remove its two faults. The window has the same length for every rest, and the later whale is still under water for most of it, where a tag lists nearly all calls ([T-1487](../current/deaf-surface.md)).
Its plan said before the score: if not shown on the known dates, the idea is retired as a forecast on listed codas.

## Trying to turn it round

- **The new dates lean on one pair.** Four of the five calling rests are 133a and 133b on 12 May 2016. Without them one is left, and its miss has a chance of .28. So the contradiction is local. The verdict rests on the known dates, where the forecast was not shown.
- **We knew the endings.** None of the nine new rests ended together, and we knew that before plan 2. Only the number of calling rests was unseen.
- **Other windows.** Starting 5 or 15 min before gives the same p = .30, stopping when both are up .53. Leaving out one date gives .13 to .72.
- **How much does length explain in test 1?** If codas fell evenly in time, 6.2 of the 10 joint rests would hold one, and 8 did (p = .11). If length did not matter it would be 4.0 (p = .002).
- **Definitions in test 1.** A surface line of 5, 10 or 25 m and 30, 60 or 120 s for "together" give p between .13 and .19. Leaving out one date moves the difference from −.11 to +.48 (p = .04 at best, one of four).
- **Wrong clocks?** Three of the four new pairs have only nominal clocks. An hour either way gives no joint departure on those three.
- **Separate recount.** A second program without shared code gives the same counts in both tests and the same +.233.

## What survives

**Coming up together looked better than calling, on the known dates only.** All 5 rests that began with both coming up within a minute of each other also ended together (p = .05, one of three limits printed without a decision). On the new dates 2 of 9 began so, and neither ended together. Not a finding.

## What this cannot say

- **An effect is not excluded.** Test 2 would show a strong rule, 80% against 10%, in 84% of made-up cases, and a moderate one, 60% against 15%, in 40%.
- **Listed is not heard.** A tag at the surface lists about 10% of the calls. Calls during the rest itself remain largely unseen.
- **No listener is shown.** The two companions may have made the codas themselves.
- The whales of the new dates may not be close companions, and pairs of one date are not independent.

## When to ask again

With sound or a hydrophone close by through whole rests, on new dates that have both kinds of ending. Forecast at a fixed time, and beat "they came up together".
The pair tagged on 20 May 2018 (sw18_140a and b) cannot serve from the public click table: it gives depth only at clicks, none above 92 m, so no departure from the surface can be timed. Its full pressure record would do.

Data: depth from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0), codas from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), field recordings by the Dominica Sperm Whale Project. No source rows published.
