# T-1785 · Whose next gap does a late click predict?

**A late hunting click was a much better warning on the tag that
recorded it.** When tag B's own click was late, its next interval
reached three seconds **23.01 vs 3.68 times per 1,000**. When the
other tag A was late, B's rates were **7.02 vs 6.45**. We retire
the forecast of five extra gaps per 1,000 on the other tag.

@alex-karo with OpenAI Codex · [#1785](https://github.com/DenisSergeevitch/whales2human/pull/1785)
· 2026-12-22 UTC · [first plan](https://github.com/alex-karo/whales2human/blob/39b75f305e4b43ebdaa8e7a95a52d8d54681582f/experiments/whose-warning/plan.md)
· [replay](../../experiments/README.md#t-1785-whose-warning)

[The same animal's warning](https://github.com/DenisSergeevitch/whales2human/pull/1767)
suggested a way to separate a shared break from each animal preparing
its own. Earlier [longest-gap](marked-break.md) and [restart](coda-1588.md)
forecasts used longer windows. Here we ask at each B click, while B
is still clicking regularly, whether **the very next interval** is long.

## What counts as a warning?

Use the [Marques supplement and field teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
table. At each B click take the latest A mark 2 to 3.5 seconds earlier.
Each tag needs ten regular intervals. A click is late if its interval
is 5% to 40% longer than the median of the previous five. The reference
band runs from 5% early to just under 5% late. Compare within two-minute
blocks for the same pair and direction, matching both depth trends,
B's pace and run length, and whether B itself was late. For the own-tag
check hold A's status fixed instead. See [all rules and offsets](../../experiments/whose-warning/plan.md).

Each matched group contributes in proportion to the product of the
two counts divided by their sum. Each date has equal weight. The
fractions below are raw counts of gaps of at least three seconds
in matched forecasts. The last two columns give weighted differences
per 1,000 for the two comparisons. A plus sign means more gaps.

| Date | A late | A on time | A difference | B's own difference |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 27/2,712 | 35/7,624 | +4.93 | +24.92 |
| 2015-03-02 | 28/3,442 | 49/7,874 | +0.68 | +18.91 |
| 2015-03-31 | 35/4,370 | 68/9,450 | +0.23 | +24.05 |
| 2018-05-20 | 12/4,641 | 27/9,950 | −0.45 | +10.42 |
| 2019-08-29 | 40/5,100 | 62/10,515 | +1.03 | +33.90 |
| 2021-08-03 | 20/3,017 | 35/4,292 | −3.02 | +3.81 |
| All counts and equal-date differences | 162/23,282 | 276/49,705 | **+0.57** | **+19.33** |

The middle 95% of all 46,656 whole-date resamples ran from **−1.24
to +2.60** for A and **+11.05 to +26.91** for B. These ranges show
how much the six dates matter. Four dates favored A's warning. Leaving
out April 2014 gave −0.30. Leaving out Norway, the largest matched
sample, gave +0.47. Rotating A's warnings within groups matched or
beat the observed difference in 218 of 999 draws (add-one tail .219).
With B on time alone the difference was +0.50 (4.50 vs 4.00).
B's own comparison included 454/20,678 late and 179/52,367 on time.

**Two misses in one group.** On 119b, after A's late click B clicked
again in 0.493 s. Four B clicks later A's selected click was on time
and the next B gap lasted 10.481 s. B was on time at both decisions.
The checker prints the corresponding source keys and a pair of
counterexamples on each of the other dates.

## Attempts to disprove the result

- Rejecting three matching delays instead of four removed 15,859
  decisions and left +0.51. Moving the second tag clock −2 s gave
  −0.28. Moving it +2 s gave **+0.97 on average, positive on all six
  dates**. The first shift lost 24,878 decisions and added 25,028.
  The second lost 24,827 and added 25,132. A's flag switched in
  25,321 and 25,047 retained decisions respectively.
- [After seeing those scores](../../experiments/whose-warning/clock.md)
  we split each clock check by direction. Moving the second clock
  changes the cutoff in opposite ways. Combining directions with the
  same cutoff on the original clock gave +0.14 at zero seconds
  (−0.65 to +1.03) and +0.54 at four seconds (−0.63 to +1.84).
  At each cutoff only one date favored the cue in both directions.
  The shifted time bins and copy screens still differ.
- [A second check after scoring](../../experiments/whose-warning/common.md)
  kept only groups with all four combinations. In 35,774 forecasts
  across 1,812 groups, B's next gap reached three seconds **3.88**
  times per 1,000 when neither click was late, **3.08** with only A
  late, **17.64** with only B late and **20.81** with both late.
  B alone exceeded A alone on every date. In the same order, a long
  interval already occurred among B's ten gaps ending by A's mark
  in 37.17, 29.35, 29.83 and 29.79 per 1,000. All histories were
  available. Prior activity still differs. The earlier measure spans
  ten intervals and shares some of the eligibility screen.

## Coverage and limits

Of 640,116 B marks, 263,072 lacked regular B history, 191,951 then
failed A timing or history, 17,614 failed depth, 6,978 suggested
copies and 58,393 fell outside the two pace bands. One on-time pair
on 119 lacked follow-up. This left 102,107 forecasts (91,130 distinct
A marks) with 942 long intervals. Matching dropped 29,120 for A and
29,062 for B. The [replay](../../experiments/whose-warning/check.py)
rebuilds the decision from a stream before the next B mark arrives.
It agreed on all locators, flags, outcomes and matches. Counting each
late versus on-time pair separately reproduced both differences.

The [12 views](../../experiments/whose-warning/plan.md#common-clock-and-split)
come from six previously examined encounters. The scorer prints
each local span and count. We fit nothing and keep both directions,
overlapping annotations and overnight extensions together. Individuals
can recur. Norway includes possible common exposure to sonar.

Different depth tracks support separate devices.
[Copies can survive depth checks](separate-depths.md).
The table gives elapsed times and sampled depths. It lacks audio to
verify the emitter, direct path, echoes, masking, sample precision,
filter delay or arrival at B. The [clock matches](next-click.md)
do not bound drift or travel time here. A two-second allowance cannot
settle order. We cannot confirm attachment throughout or distinguish
a pause from missed detections. Smaller effects remain possible.

Next test the two warnings on new pairs with synchronized sound,
verified emitters, measured arrival times and continuous coverage
of B before and after each arrival. Count missed detections separately.
