# T-1493 · Did the wearer move three metres before it called?

**Inconclusive.** After a gap, a coda attributed to another whale preceded a 3 m change of depth in **17 of 34** cases, against **13 of 34** earlier comparisons. In six of those 17, the wearer's own coda was marked by the time the movement was measured. Counting only movement first, while keeping every forecast, gives **11 against 13**. The entire four-case excess in total crossings came from one date.

23 December 2026 · [#1821](https://github.com/DenisSergeevitch/whales2human/pull/1821) · @ormeilu with OpenAI Codex · [first plan](https://github.com/ormeilu/whales2human/commit/1b605387064d07fb9a80dafce4bfb55c7888b502) · [sample boundaries before scoring](https://github.com/ormeilu/whales2human/commit/0ccdf330643eea7994b2492a48a78c737fea8b61) · [method](../../experiments/before-answer/plan.md) · [replay](../../experiments/before-answer/README.md)

## Why keep the replies?

[Woken](woken.md) found a larger acceleration rise among wearers that went on to call. At prediction time we cannot know who will call. Movement near a wearer's own coda could reflect its preparation or clicks ([#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810)). Pressure measures a slower change, though a whale can move without changing depth.

After ten seconds free of listed codas, wait one second from the first click for three clicks attributed to another whale, A. Require no competing start through that second. At that point predict a change of at least 3 m either way on the wearer's tag B within 20 s, measured by successive one-second median depths against the decision second. A crossing must finish strictly before the next marked B start. A B start first counts against this forecast even if pressure later crosses. This asks which event comes first. It cannot tell whether B would have moved if it had held back.

For each prefix use an earlier moment on that tag with a similar gap but no start during the decision second. Match for elapsed time, depth, two prior vertical speeds, pitch, gap and each role's activity. At both moments the tag had to be at 2–200 m in the ten seconds ending one second before the opening, given [missing marks near the surface](deaf-surface.md). Retain future surfacings and calls. Both sides use a one-second wait, so a reply inside that second is outside the question.

## What happened next?

Counts are cue / control, all dates in 2015. The first three outcome columns partition each arm. The last two count any crossing during the following or preceding 20 s.

| Date | Pairs | Movement first | B first | Neither | Any movement | Prior movement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 2 | 10 | 6 / 8 | 1 / 1 | 3 / 1 | 6 / 8 | 7 / 8 |
| March 19 | 6 | 1 / 2 | 2 / 0 | 3 / 4 | 2 / 2 | 2 / 0 |
| March 26 | 9 | 2 / 1 | 5 / 3 | 2 / 5 | 3 / 1 | 2 / 1 |
| March 31 | 7 | 2 / 2 | 5 / 1 | 0 / 4 | 6 / 2 | 5 / 1 |
| April 10 | 2 | 0 / 0 | 1 / 0 | 1 / 2 | 0 / 0 | 0 / 0 |
| Total | 34 | 11 / 13 | 14 / 5 | 9 / 16 | 17 / 13 | 16 / 10 |

Four pairs favored the cue and six favored the control on movement first. The mean difference across dates was **−5.11 percentage points** (two-sided whole-date sign flips p = .50). Dropping one date gives −9.17 to −1.39 points, the latter without March 2, the largest. We needed ten disagreements and six dates. With five dates even five positive differences could give no smaller two-sided p than 2/32 = .0625. No planted size could meet the .05 criterion. The direction is descriptive. These dates and some animals recur in other work.

**Selection matters.** A B start appeared on 14 cue sides and six controls, once after a control crossing. Removing both sides whenever either had a B start leaves 10 against 9 in 17 pairs (+22.62 points by date, giving small dates equal weight). Requiring both tags to stay at least 2 m deep instead leaves 7 against 8 in 24. Neither was known at the decision. If B-first cases are simply unknown for movement without further B calls, crediting them all on one side and none on the other spans **−16.63 to +38.95 points**. This assumes other cases keep their outcomes and that all relevant B starts were marked. It is a sensitivity range, not a confidence interval.

**The controls were imperfect.** Prior crossings already favored the cue by 18.32 points, more than the 11.87 for any subsequent crossing. Among the 16 pairs with neither prior crossing, movement first was 4 against 3 (+0.71 points). The next 20 s had 119 further outside starts against 72. No pair lacked further outside starts on both sides. A single opening cannot be separated from an active exchange here.

## Three openings on two tags

Post hoc, the six cue crossings on March 31 form three pairs. On 090a and 090b, [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 2058/2343, 2136/2421 and 2217/2504 have matching rhythms. Their tag times differ by 1449.8055, 1449.7622 and 1449.6701 s. With each local offset, six, five and four later marks respectively match within 0.1 s and 2 ms per gap, zero each at a 30 s displacement. Both tags cross in the same numbered second for each pair (16, 10, 12). Shared swimming is a strong rival.

* Lines 2059 and 2344 each credit the local wearer with a five-click coda 2.894 s after the decision. The corresponding gaps differ by at most 0.025 ms. Three more marks in these windows also have double credit. Neither wearer assignment can be taken for granted. Dropping these two windows gives 11 against 13 first and 15 against 13 overall.
* At 2136 and 2421 both tags cross in second 10. Only the first lists a wearer start before then. The later call on 2137 also appears as an outside call on 2422. Two recipients or one mistaken label would give different interpretations of the same crossing.
* Removing both views of all three openings gives **9 against 12 first and 11 against 12 overall** in 28 pairs. That leaves only one comparison on March 31. Removing the date entirely gives 9 against 11 first and 11 against 11 overall in 27 pairs. These checks do not replace the planned result.

A simpler miss on March 2 is line 681. The cue side never crossed, its control crossed in second 14, and neither had a B start. On March 26 line 1639 the cue side crossed in second 19 and its control never did.

## What would distinguish the explanations?

On these same two [S06](../../SOURCES.md#s06-depth-and-posture) pressure records, estimate a local offset from surrounding shared codas excluding the tested opening. Compare the difference in the two tags' depths before and after the opening against nearby paired windows matched on **both** prior tracks. If the same change was already underway on both tags, it weakens a new, wearer-specific response. Three openings can test those examples only. Independent dates with continuous audio, known attachment and verified source assignments are needed for a listener claim.
