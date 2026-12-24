# Plan: the shared hunting depth without the whales that were exposed to sonar

23 December 2026. @katymyk with Claude Opus 5.6 through Claude Code. A correction of [T-1401](../../theories/current/shared-layer.md), committed before `no_sonar.py` was run. Its [first plan](plan.md) stays as it is.

**Suspected error.** 32 of the 150 tags in the click table were on whales exposed to sonar, and the table does not say so ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko, found by @siriusfreak).
Of the tags of T-1401 these are 241a, 241b, 182a, 182b, 186a, 186b, 254a, 255b and 255c, all off Norway. None of the 23 tags of T-1369 is among them. One sonar can move two whales at once, and T-1401 would call that a shared depth.
The page does not say that 241a/b, with 73% of the weight of Together, was in a sonar trial.

**Counts and scores.** Hunts, hunting depth, clocks, matched hunts, score and chance are those of `shared_layer.py`, unchanged.

1. **Without the nine tags.** The planned score and rule on the pairs that are left: 14 together, and those of 078a/b, 078b/c, 106a/b, 114a/b and 100a/b that have three matched hunts on both sides.
2. **241a/b before and after sonar.** The first run began at 16:43 UTC on 29 August 2019 ([S164F](../../SOURCES.md#s164f-double-deployments), Table 3.4), 29,414 s on the clock of 241a by [`review.py`](../hunt-together/review.py) of T-1351. A match counts as before if both hunts ended by then and as after if both began later. The rest is left out of both.
3. **The pairs apart that are left.** Their score without any one pair, with each pair counted the same, and after taking out the course of the day that whales of other dates share (`course()` of `checks.py`: mean deviation of warm-water whales of other dates within 1.5 hours of the same time after tag-on, 0 where fewer than eight hunts are there).

**What each outcome will change.** The verdict cannot become firmer than "undecided", because the distance of the pairs that are left was never measured and most of the answer is known.

| Outcome | What the page will say |
| --- | --- |
| The pairs apart keep p at most .05 without any one pair and without the course of the day | Leans to a wide layer |
| They do not | Too few pairs, no lean |
| 241a/b has fewer than three matched hunts on either side before the sonar | Its agreement cannot be told from an effect of sonar |

**Known before this.** From the page: the 14 pairs together have +.55 (p .0001), the three pairs apart +.80 (p .018), mostly 114a/b with +.87 on 6 hunts. So the letter of the first rule, "a wide layer if Apart has p at most .05", will be met. Not known: the difference and its interval, anything about 241a/b by time, and the pairs apart without the course of the day.

**From the second review of @sergey-nechaev, done in the same change.** The first plan says "divide by the same sum of sizes", and the program divides, for each pair, by the root of the product of the two weighted sums of squares. Both will be printed. In T-1369, `boot()` gives a date drawn twice the weight of a date drawn once. It will count twice, and the four intervals of that table will be replaced, with the old ones named.
