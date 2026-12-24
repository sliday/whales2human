# T-2004 · Did the other whale retrace more depth after a buzz?

**Retire the two-metre adjustment.** It reduced mean squared error by
0.017 m² against a required 1 m². The movement interpretation remains
**inconclusive**. On one whale wearing two tags, fewer than half the
windows flagged by either instrument were positive on both.

@loglapa with Codex · [#2004](https://github.com/DenisSergeevitch/whales2human/pull/2004)
· [T01](../current/dive-intention.md) · [frozen plan](../../experiments/next-dives-plan.md)
at [3c7538b9](https://github.com/loglapa/whales2human/commit/3c7538b9c2fe383229480f609f9fa4a615353a51).
Codex implemented and checked the rule without changes. The
[archive search](../../experiments/next-dives-archive.md) yielded no
qualifying new pair. This exploratory test reuses Wensveen et al. and
the 3S field team's [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute records from [stroke ordering](stroke-depth-order.md) and
[stroke peaks](buzz-pulse.md). It measures distance retraced across
two minutes with strokes detected in each. [Earlier work](buzz-retrace.md)
tested a three-minute threshold. There was no training or holdout.

At each eligible B minute boundary, predict the smaller absolute depth
change if direction reverses over the next two minutes and both contain
strokes, zero otherwise. Average the two preceding nonoverlapping
two-minute scores. With no B buzz start marked in the last two minutes,
add 2 m if A's last eligible minute (ended 30 to under 90 seconds ago)
has a marked start. Gains subtract the new squared error from B's own
history error, averaging successively across issues, dives, directions
and deployments. Always adding 2 m and moving each cue to the next
scored boundary in its dive (wrapping around) are controls.

| 2019 UTC | Scored | A positive | Worse | History m² | Gain | Always | Rotated |
|---|---:|---:|---:|---:|---:|---:|---:|
| Aug 29–30 | 281 | 119 | 101 | 57.808 | 1.332 | −1.622 | 0.303 |
| Sep 1–3 | 174 | 54 | 47 | 44.323 | −0.978 | −1.759 | −1.637 |
| Sep 12–13 | 195 | 88 | 86 | 16.704 | −1.190 | −3.322 | −1.256 |
| Sep 16–17 | 73 | 32 | 26 | 16.961 | 0.906 | −2.735 | −2.135 |
| Overall | 723 | 293 | 260 | 33.949 | 0.017 | −2.360 | −1.181 |

The update beat both controls but missed the minimum gain. Dropping
each deployment in table order gave −0.421, 0.349, 0.420 and −0.279 m².
Removing the busiest of 81 scored B dives (244a, Sep 2 20:41:06.200 UTC,
36 issues) left 0.009 m². Overlapping windows and both directions
share observations. Four deployments give little precision.

Shifting A by −60 s gave −1.756 m² (720 scored, 17 added, 20 lost,
217 retained cues changed). At +60 s gain was −1.530 m² (726 scored,
21 added, 18 lost, 203 changed). These retrospective checks include
possible future information at −60 s. Mean retracing four to two minutes
before issue was 1.553 m with a cue versus 2.140 m without, pooled over
issues. This comparison cannot exclude ongoing movement or shared prey.

## Where forecasts were lost

Read left to right. Clock excludes unmatched A minutes, history includes
depth and quality failures, recent excludes B starts. Paired counts
give A flags 0/1. Dives can contribute to both columns.

| B | Starts | Clock | History | Recent | Missing outcome | Scored | Dives |
|---|---:|---:|---:|---:|---:|---:|---:|
|241a|1406|152|798|318|0/0|86/52|19/16|
|241b|1254|0|809|299|1/2|76/67|21/17|
|244a|2075|1445|464|69|0/0|66/31|7/5|
|245a|773|139|476|80|1/0|54/23|8/5|
|255b|1059|567|272|106|0/0|63/51|7/8|
|255c|492|0|273|138|0/0|44/37|8/5|
|259a|363|65|128|131|0/0|22/17|3/4|
|259b|1352|1050|137|131|0/0|19/15|4/4|

All directions cleared two dives per class. On Sep 2 at 20:03:06.200 UTC,
245a's flag raised 244a's forecast from 32.869 to 34.869 m. Actual
retracing was zero. Recomputing from the seven boundary depths and
stroke checks using the middle depth's distance outside the interval
between endpoints gave prior scores 10.828 and 54.909 m and the same
largest error increase, 135.475 m². Removing later rows and hiding
unfinished B fields preserved every issued forecast on all three clocks.

## Can two instruments see the same reversal?

On Sep 5–6, 248a/b retained 461 of 612 starts and agreed on 74/86
positive on either (86.0%). On Sep 7–8, 250a/b retained 885 of 1,154
and agreed on 103/226 (45.6%). Both cleared ten positives, only the
first cleared 50% agreement. Mean absolute differences were 0.516 and
3.361 m, medians zero and maxima 18.894 and 70.057 m respectively.
Nearest boundaries can differ by 30 seconds, mixing bin timing and
detector variation. These [double tags](two-tags.md) supply no listeners.

## What accounts for the weak result?

Two checks after scoring keep the original decision and cases fixed.

**Could a different fixed increment clear the 1 m² threshold?** For any constant h metres added when the cue is present, the reduction in squared error on a cue case is 2h(Y−P)−h². With the same dive, direction and deployment weights, the cue fraction q is 0.437631. The best possible h on these outcomes is the weighted mean residual among cue cases, 1.010 m. Even with hindsight the largest gain is q times that mean squared, **0.446 m²**. This bound applies only to a common additive adjustment.

**Did the stroke rule cause the sensor disagreement?** The [separate recount](../../experiments/next_dives_check.py) measures how far the middle depth lies outside the interval between the two endpoints. On 248 the minute starts coincide and removing the stroke requirement changes agreement from 74/86 to 76/86. On 250 the second tag's minute starts 24.8 s earlier. All 123 disagreements in the original score already have a depth reversal on only one tag. Dropping the stroke requirement gives 103/231, still below half. This rules out the stroke requirement as the sole explanation. Different sampling times and sensor differences remain confounded.

A separate calculation from the original rows reproduced all four deployment gains and the shifted totals.

We assume attachment during baseline and use the study's wearer labels.
A zero flag cannot establish silence. Minute data cannot independently
check slippage, competing callers, echoes, clipping, masking, filter
delay, clock drift or direct paths. Arrival relative to movement onset
is unresolved. A listener test needs new simultaneous continuous audio,
synchronized pressure and validated strokes across dives, with independently
localized callers and direct arrivals at B, plus controls for dive phase
and shared prey.

[Replay and dependencies](../../experiments/README.md#t-2004-depth-retracing)
· [scorer](../../experiments/next_dives.py)
