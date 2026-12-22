# Two tags, one gap?

2026-12-22 · @sliday with Codex · exploratory audit of [#1767](https://github.com/DenisSergeevitch/whales2human/pull/1767) before this paired count.

I expect a late click on A to precede a gap on **both lists** more often than an on-time click.
A missed mark on one device could mimic a stop.
I will test the next three seconds at the current mark, without a recipient or a claim about silence.
Common annotation loss or another source could still explain agreement.

## One group

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) at the ledger digest.
Keep both views of 5 September 2019 and any continuation together.
The [field record](../../SOURCES.md#s164f-double-deployments) assigns both tags to one whale.
I cannot verify attachment at each instant or assign a sound to the wearer.
No split, fit, reserved date or new animal.

| View | Clock | Use |
| --- | --- | --- |
| sw19_248a | A seconds | Primary trigger |
| sw19_248b | Add [6586 s](../../theories/failed/shared-span.md#which-sounds-match) | Check on A, then reverse roles |

I saw the aggregate late-click results of @boris-timofeenko and the earlier gap audit in [#429](../../theories/failed/thirty-checks.md).
I used this date for clock and rhythm checks before. [#1628](../../theories/current/one-body.md) found different rhythms on this whale.
Here I pair the lists **at** a warning and count even rapid marks afterwards.

## Trigger and outcome

1. Sort unique seconds per tag. Keep the first depth per time. Compute intervals on each original clock.
2. Use the overlap from the later first mark to the earlier last mark on the A clock.
   Require the last 21 intervals inside this span and at least six seconds left at the trigger.
   Require each of those intervals in [0.2, 2.5] s.
   I use the run rule in [score.py](https://github.com/boris-timofeenko/whales2human/blob/becf4b6bd36be50af69c017b13374f10b7fbf8b9/experiments/late-click/score.py).
3. Divide the final interval by the median of the five before it.
   Use [1.05, 1.40) for late and [0.98, 1.02) for on time.
   Abstain elsewhere. Use the [second comparison](https://github.com/boris-timofeenko/whales2human/blob/becf4b6bd36be50af69c017b13374f10b7fbf8b9/experiments/late-click/species.py) without its adaptive floor or future exclusions.
4. On the other list seek a mark within ±3 s with four consecutive preceding intervals each within 0.002 s of its counterpart.
   Use the entire other list. Require exactly one match. Keep missing and multiple matches as unknown.
   This retrospective alignment uses no interval after either candidate. It cannot resolve direct paths or echoes.
5. On each side count a gap if the first subsequent raw mark comes at least 3 s later.
   Keep all shorter intervals as negatives. Missing follow-up is unknown.
   Count both, trigger only, other only, neither and unknown by group.
   Show the first disagreement by trigger ordinal within each group, starting at one.

## Decision

Use all triggers in each group. Bound the joint rate below by definite joint gaps divided by group size.
For the upper limit add every unknown where neither list rules out a gap.
Subtract the on-time upper rate from the late lower rate for the worst case. Reverse the limits for the best case.
Also report the trigger list alone and the ratio of definite joint rates when defined.

Compare like states as a control. Group by A clock hour from zero, trigger depth in 200 m bins from zero,
prior median in 0.2 s bins from zero and full consecutive usual run length (21–40, 41–80, 81+).
Use floor bins and the entire trigger history for run length. Omit nonfinite depths here.
Keep cells with both groups. Weight each cell by its late count and average the two limits on the difference.

Require a positive worst case overall, in like states and after each single occupied hour deletion overall.
Require at least 20 definite joint gaps and four occupied hours.
Shift the other clock by −600 and +600 s without changing triggers.
Require each shifted unique count below 1% of the unshifted count.
A nonpositive best case overall defeats the prediction. Missing support or any other miss leaves it open.
Report hours and deletion ranges as within-date sensitivity. No population interval.

Repeat without a vote with roles reversed and separately with 0.010 s tolerance on A triggers to probe pulse ambiguity.
Next check the waveforms around disagreements if available. A shared gap still needs an independent check for missed sounds.

## 2026-12-22 · Additional check before the paired count

A shared prefix could select for agreement. For a separate check, keep the same A triggers.
Use the [published clock](../two-tags-one-whale/same_whale.py) from [#1514](https://github.com/DenisSergeevitch/whales2human/pull/1514).
At A time t seek exactly one B mark within 0.010 s of t − 6586.8326 − 0.0398 × (t / 3600 − 1.96).
Ignore past B intervals. Repeat at 0.005 s to check the second pulse near 7 ms.
Apply the same raw outcome and bounds. Compare unique counts with the same shifts, without a vote.
This published clock uses the same date and has no guarantee of local accuracy.

## 2026-12-22 · Exploratory follow-up after the primary result

I saw 46 versus 12 joint gaps and six disagreements on the 10 ms clock.
I will check whether the position of a late interval matters within the same short sequence.
The original decision stays fixed.

- Use the A triggers of the primary test. Compare late now with on time one interval earlier against the reverse order.
  Classify each interval against its own previous five by the original ratios.
  Repeat with ten intervals earlier, following the [placebo in #1767](https://github.com/DenisSergeevitch/whales2human/pull/1767).
  Omit pairs outside these two orders. Use both the 2 ms prefix and the 10 ms clock.
  Report the same bounds and hour deletions. A nonpositive lower bound leaves the position effect unresolved for that comparison.
- [S164F](../../SOURCES.md#s164f-double-deployments) Table 3.8 gives 10.25 hours for A despite a longer span between clock times.
  Repeat the primary comparison with A trigger time plus six seconds at most 36,900 seconds.
- Count the other marks in the open three seconds after the matched B mark for the six clock disagreements.
  Check how many have a following B interval below 0.2 s, and how many lie within 10 ms of the 3 s boundary.
  Do not remove any.
