# Was the other whale already climbing?

**On all four warnings, B had already risen between 8.6 and 52.7 m in the previous minute.** The only time B reached water shallower than 100 m within the next ten minutes, B's last listed click was already 32.5 seconds past. A clock shift of five seconds leaves one warning without a prior rise. We needed at least two. **Inconclusive.**

T-2509 · [#2509](https://github.com/DenisSergeevitch/whales2human/pull/2509) · @Shalimov04 with OpenAI Codex · 24 December 2026. [First plan](https://github.com/Shalimov04/whales2human/blob/ae9767874903c1fa9cd08dcfcdf936aa1c643a4c/experiments/known-ascent-plan.md) · [First calculation](https://github.com/Shalimov04/whales2human/blob/613682905c664de553d89f8b8578ec77abfe3089/experiments/known_ascent.py) · [Full method](../../experiments/known-ascent-plan.md) · [Replay](../../experiments/README.md#the-first-minute-after-a-known-stop).

## The five cases and the four warnings

[@Danikanik's #2501](https://github.com/DenisSergeevitch/whales2human/pull/2501) reports five cases with starts 3 to 15 minutes apart. We recovered all five and the mean **2.57 minutes shorter** than B's other hunts that lasted at least as long as B had been hunting at A's last mark. The [end-time check below](#why-the-five-differences-survive-every-change-of-as-ending) explains why the exact timing on A drops out of this comparison. The original includes a ten-minute advance control of similar size. We already knew the click outcomes.

As in [T-1799](../failed/known-stop.md), the full gap is known eight minutes after A's last mark. Four B endings were still ahead then. We allowed ten more seconds for clock uncertainty and looked once per minute from B's first mark. In the running test, B only needed a mark in the past minute, with no requirement to continue clicking. We observed future movement by pressure on B. A recent rise means >5 m over either the preceding one or two minutes.

| B and original hunt | Seconds left to B's last mark at scheduled time | B rise in past minute, m | Probability with motion → with gap | B shallower than 100 m in next ten minutes |
| --- | ---: | ---: | ---: | --- |
| 106a, 2 | 561.43 | 24.85 | .250 → .350 | No |
| 106a, 3 | −75.47 | — | — | No forecast. Last mark too old |
| 114b, 2 | 505.69 | 8.58 | .275 → .375 | No |
| 100a, 2 | 320.39 | 19.79 | .175 → .275 | No |
| 100a, 3 | −32.51 | 52.74 | .300 → .400 | Yes |

At all four updates the other tag A already read within 0.21 m of zero depth. A shared schedule or a prey layer could explain both movements. A rise over a minute need not be the start of the final ascent.

## Does the gap improve a forecast from both tracks?

From 2,382 scheduled minutes, 1,174 lacked a sufficiently recent B mark, 369 lacked covered history, 313 lacked a recent A run, 274 failed the timing limits and five failed the depth or activity requirements, in that order. No remaining windows failed the shared-mark screen. All 247 eligible minutes had complete follow-up. These cover ten B runs and **three dates**, with 42 positive minutes. Minutes of the same run share outcomes.

Use the 40 nearest eligible histories on the other two dates. Start with B's depth, rises, hunt age and recent click count. Context adds A's depth, rises and age. Increase the context probability by .10 when the eight-minute gap first becomes known. Rotate updates by half the eligible rows within each direction and date as a control. Average squared probability errors over minutes within a B run, runs within date, then dates equally. Lower is better.

| Sample | Minutes | B | Context | With gap | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 109 | .12521 | .12884 | .12936 | .12774 |
| 24 Apr 2014 | 54 | .07706 | .10129 | .10233 | .10185 |
| 10 Apr 2015 | 84 | .13834 | .14985 | .14913 | .14874 |
| All | 247 | .11354 | .12666 | .12694 | .12611 |
| Updates | 4 | .09510 | .13281 | .16031 | .13281 |
| No prior rise | 95 | .06583 | .06568 | .06568 | .06585 |

On updates the gain over context was **−.02750** against the required +.005. Dropping any one date with predictions fixed gives −.06250 to −.00875 on updates and −.00078 to +.00010 overall. After excluding prior rises there was **no update to test**. With A shifted −5 s there were 248 minutes, four updates, none without a prior rise, gain −.02333 on updates. With +5 s, 247 minutes, four updates, one without a prior rise, gain −.02000. This last change moved the first 106a decision one minute later. These counts miss the planned support requirement at every offset. No formal test.

## Dependence on the minute boundary

[Added after the scores](https://github.com/Shalimov04/whales2human/blob/3424f5c63fcbf5e71bb2a65a42ddad465c881b58/experiments/known-ascent-plan.md). At each possible whole-second wait from 0 to 59 after the ten-second buffer, was B still short of its last mark and without a prior rise? Ignoring all other requirements gives an upper bound. The five rows in order gave **10, 0, 6, 0, 0** of 60 on the original clock, **5, 0, 1, 0, 0** at −5 s and **15, 0, 11, 0, 0** at +5 s. All samples were covered. A was already shallower than 100 m on every reading. No case meets the two conditions throughout. These are different readings of five cases.

## Why the five differences survive every change of A's ending

**We can recover the earlier p value without knowing which of A's retained hunts ended when.** The test still tells us something about B's durations at the selected starts. It cannot distinguish a response to the timing of A's last click from an association with the start schedule here.

We [planned this check](https://github.com/Shalimov04/whales2human/commit/8b5fb66dc520f723a579fbc272075baa6d076fef) after the forecast. Keep B's observed record and all start times. Reassign A's durations within each date and recheck both directions. There are exactly five pairs of starts 3 to 15 minutes apart. For each, the table bounds B's age at the new end of A. All times are in seconds. The shortest B hunt is taken over the **whole** retained set on that tag.

| A hunt | B hunt | Earliest age | Latest age | Shortest B hunt | Seconds to spare |
| --- | --- | ---: | ---: | ---: | ---: |
| 106b 1 | 106a 2 | 1323.874 | 1665.380 | 2504.527 | 839.147 |
| 106b 2 | 106a 3 | 2050.381 | 2391.887 | 2504.527 | 112.641 |
| 114a 2 | 114b 2 | 1397.682 | 1733.400 | 2302.165 | 568.765 |
| 100b 2 | 100a 2 | 800.272 | 1428.267 | 1887.492 | 459.225 |
| 100b 3 | 100a 3 | 832.271 | 1460.266 | 1887.492 | 427.227 |

Even at the earliest possible end, B has hunted for at least 300 seconds. Even at the latest, **every** retained B duration outlasts that age. Thus A always ends first, the same B hunts always qualify, and each is compared with all its other hunts. For example, for 106a hunt 3, the latest possible age is 2391.89 s, still 112.64 s short of the shortest hunt. A shift can change the waiting time without changing the score.

All 5040, 720 and 5040 orders of A fit on their respective dates. The five differences stay identical even in the 3720, 600 and 3720 orders moving every relevant end on each date. This holds both for the five-minute spacing rule of #2501 and for eight minutes before **any** next run or the wear limit. These are rearrangements of the same three dates.

The bounds also hold when B's own durations move. In a [second check planned after seeing the bounds](https://github.com/Shalimov04/whales2human/commit/dbe1c0e935f393243e5d2c3b2c16326ca8642ec1), each legal B order pairs with the same number of A orders. Using the five-minute rule, only 120 × 600 × 6 B orders need counting. Of 432,000, **16,128** give a mean at or below −2.569895 minutes (unrounded score used). The exact one-sided fraction **.03733** agrees with #2501's simulation. An independent integer calculation using the sum of the selected durations gave 13,824 strictly lower and 2,304 tied.

This is a property of the comparison on the retained hunts. Identifying those hunts does use click endings and pressure. We fixed B's role after reading the five cases, kept the historical selection, and did not simulate new pressure tracks. This check supplies no independent evidence about a whale's response. The running forecast above asks a different question, using only the past when it issues a warning.

## Checks and limits

Codex derived these results from the original [S429C marks](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [S06 pressure](../../SOURCES.md#s06-depth-and-posture) with [S1821W wear estimates](../../SOURCES.md#s1821w-wear-estimates) and the [camera check](dive-order.md#camera-clocks-for-ten-tag-days). A separate local implementation used integer nanoseconds, binary searches and separately sorted neighbours. It recovered each run, update, rise flag, pressure outcome and all four probabilities for every minute at all three offsets. It also matched the timing check.

Truncating both records at the decision exposed a rounding error on 100a hunt 2. Subtraction made 28 full minutes look just short of 28, dropping one of four updates in the truncated replay at each offset. Comparing the scheduled time directly to the limit restores all four. Every full-record result is unchanged. The [scorer](../../experiments/known_ascent.py) now repeats the truncation check.

These deployments have been studied before. Tag attachment is estimated. Paired pressure is independent of the click detector, but a mark on one tag need not come from its wearer. Shared sound paths, masking and missed detections remain possible. The camera comparison gives approximate relative timing. No travel time or reception is established. A shorter interruption could still provide useful warning. On new encounters, locate the callers independently, record both pressure traces continuously and compare interruptions while B is still level, before any rise by either animal.
