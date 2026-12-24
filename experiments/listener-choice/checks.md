# T-1573 calculations and attempts to break the result

[Question and results](../../theories/failed/listener-choice.md)
· [Plan](plan.md) · [Replay](../README.md#t-1573-listener-choice)
· [PR #1573](https://github.com/DenisSergeevitch/whales2human/pull/1573)

Use the same 26 cases on one Norwegian deployment. A and B always
refer to the same tags. Compare absolute errors
within each named assignment. A better difference can coexist with
a worse error. All thresholds apply before rounding.

## Why one click matters

Assume one of the two wearers emitted each twelfth click, its own
tag marked the direct pulse and the other mark belongs to that click.
Let d be the listed B minus A arrival difference after adding 4,230 s
to B elapsed time. Allow a further correction q to B, with any
starting offset. Only use q to screen names. Never move an issue
or assume live access to the other tag.

At emission allow 20 m to the wearer’s tag, tag speed up to 15 m/s
and sound speed at least 1,400 m/s. The near travel time is at most
20/(1,400 − 15) s. Add 1 ms per mark to get h ≈ 16.44 ms. Caller A
requires q ≥ −d − h. Caller B requires q ≤ −d + h. On 33, B therefore
requires q ≤ 0.381774 s. An independent clock measurement with its
whole uncertainty interval above that value would also rule out B
under these assumptions.

Allow q to change at up to 50 parts per million (ppm), even varying
its rate. A lower bound cannot exceed an upper bound by more than
that drift over the intervening B time. These pairwise tests suffice
for this clock model. Extend each lower bound L at time t by
L − 0.000050 |time − t| and take the largest at every instant.
It obeys the drift limit and all the upper bounds. With no lower
bounds a low constant works. Some allowed lists may still imply
impossible paths.

There are 136 conflicting A/B choices and 2,372 complete lists left.
Only 53 reach 2 m. These counts describe opportunities to choose
with hindsight. They supply no probability that a list is right.

A short check on the maximum uses the best separate choices, worth
115.57 m in total. Three disjoint conflicts suffice. A on 31 and B on
23 cost at least 7.59 m to reconcile, A on 37 and B on 26 cost
4.49 m, and A on 39 and B on 19 cost 16.12 m. Subtract those
costs and divide by 26. The enumerated
best list attains the bound.

Keep A on 33 and the clock also forces A on 23, 32 and 35.
These four choices cost 60 m together. Replace the first pair’s
cost by 60 m, leaving the other two disjoint costs. This gives
the tighter bound above, also attained.

## One bad match

**After scoring.** Keep A on 33. Let one other twelfth pair lose
all its timing restrictions but keep whichever role saves more.
Of 25 possible exceptions, only 35 lets the gain reach 2 m,
21.22 → 19.11 m (+2.11). Next is 39, 21.39 → 19.43 m (+1.96).
Without reliable timing on 33 itself, just knowing A called there
allows 20.98 → 18.39 m (+2.59). An independent check needs to
assess the pulse match as well as the caller.

For the [table of checks](../../theories/failed/listener-choice.md#which-clicks-would-be-worth-checking),
fix the named callers and choose the remaining names to maximize
savings. With 20 ms and 100 ppm every original name occurs in some
list reaching 2 m. Two can suffice to prevent that. If one time
pair may fail too, **every pair of original names** survives in
some successful list with the timing exception elsewhere. To check
this, remove each case’s clock constraints in turn and mark every
pair of other votes that a successful list keeps. The three-name
bound allows the timing failure anywhere, even at a verified caller.
With no clock, fixing any three can cost at most 60 m of the free
115.57 m, still above the 52 m target. All these results assume the
same two candidate callers and keep 26 adjustments.

## Two receivers in motion

**After scoring.** [T-507](../../theories/failed/shared-span.md)
and [T-1349](../../theories/failed/range-and-step.md) studied changes
in separation over the recording. What movement over one minute
would a successful choice of names require? We have no independent
clock anchors. This check uses only the same 26 twelfth pairs.
See [travel.py](travel.py).

Now require **both** paths direct. Allow the effective speed on each
path to vary independently from 1,400 to 1,600 m/s. Let η = 20/1,385 s.
Write D for the distance between the two positions at their respective
receptions. Let x = s(d + q), with s = +1 for A and −1 for B. Then

```text
1,400 (x − 2e) − 200η  ≤  D  ≤  1,600 (x + 2e + η) + 1,400η .
```

Here e is the error allowed on one stamp, in seconds on the
corrected axis. Near means the caller's own tag. The true far-minus-near
delay is within 2e of x. For the lower bound subtract the longest
near distance from the shortest far distance at the given travel
times. The speeds differ by at most 200 m/s and the near time is at
most η. For the upper bound add both distances. The near receiver can
move at 15 m/s during the near trip, so the near path is at most
20 + 15η = 1,400η metres. No particular bearing is required.

All 53 lists reaching the target have B on 30. Bound D on 30 from
below and D on 31 from above. To minimize the difference replace
q on 30 by q on 31 plus the permitted drift between them. The
resulting coefficient on q at 31 is −3,000 if A called on 31,
+200 if B called. For each list propagate all its earlier and later
upper and lower limits to 31. Use the highest permitted q there for
the first group, the lowest for the second.

| Caller on 31 | Lists | Extreme q on 31 (s) | Minimum fall bound (m) | Speed bound (m/s) |
| --- | ---: | ---: | ---: | ---: |
| A | 12 | +0.302280 | 606.04 | 4.890 |
| B | 41 | −0.862173 | 542.74 | 4.380 |

For either case, D can fall by at most the sum of the tags’ two
straight displacements. Divide by the sum of their elapsed times
to bound the faster of the two displacement rates from below.
Those spans are 61.664475 s on A and 62.251333 s on B, plus at most
4e in stamp errors and 50 ppm of B’s interval in drift, giving
123.922921 s in all. These are tag movements over about a minute.
There is no assumed bound on average swimming speed.

For the opening names, B then A, this pair of stretches gives no
positive bound. Switching callers could explain the jump in delay.
It could also come from marking a late echo at the far tag on 30.
That would break the lower bound on D there. Removing timing at 30
or 31 removes this comparison entirely. The movement replay tests
two other omissions, 26 and 35. Removing timing at either one and
reselecting lists reduces the common lower bound to 0.82 m/s.
These other marks limit the clock at 31.

The bound from this pair of stretches drops to 3.91 or 3.05 m/s
with 10 or 20 ms per mark. At 100 ppm and 1 ms it drops to 1.56.
At 100 ppm and 20 ms this argument gives no positive lower bound.
It also fails if either pulse was mispaired or came from a third
source. No movement constraint enters the original clock decision.

## Can timing assumptions change the answer?

The [plan review](https://github.com/DenisSergeevitch/whales2human/pull/1573#pullrequestreview-6465511287)
asked how to handle disagreement. First scoring began at 17:22 UTC,
before the review at 17:53. Here is the clarification after scoring.
The [first revision](https://github.com/GusevV1987/whales2human/blob/ab61f0d5eac0c01c51340d9f53cb681a4d09b9cf/experiments/listener-choice/plan.md)
uses **1 ms and 50 ppm** for the decision. If only a looser setting
reached 2 m, exclusion would apply only at the planned setting.
Here the planned maximum already leaves the question open.

Each cell shows full-speed error → adjusted error (saving) in metres
for a best list. Values are rounded independently.

| Error per mark | 0 ppm | 50 ppm | 100 ppm |
| --- | --- | --- | --- |
| 1 ms | 21.16 → 19.34 (+1.82) | 19.78 → 16.42 (+3.36) | 19.74 → 16.38 (+3.36) |
| 10 ms | 21.16 → 19.34 (+1.82) | 19.78 → 16.42 (+3.36) | 19.74 → 16.38 (+3.36) |
| 20 ms | 21.16 → 19.34 (+1.82) | 19.78 → 16.42 (+3.36) | 20.88 → 17.23 (+3.65) |

Only at 20 ms **and** 100 ppm do any winning lists keep A on 33.
Four of the 854 do, best 20.88 → 18.76 (+2.11). Freeing one case
from the planned clock can also matter. Freeing 39 allows 21.16 →
17.18 (+3.98). Letting the analyst decline any adjustments after
seeing the outcomes, retaining all 26 and scoring zero saving on
skips, gives 22.28 → 16.74 (+5.55) with the clock, or even
19.98 → 16.45 (+3.53) keeping the opening names.

Adding the [planned depth constraint](plan.md#try-to-break-the-answer)
leaves 201 lists with 22 reaching the target, best 19.78 → 16.42
(+3.36). All require at least six changes. All overturn 26, 31,
32, 33 and 35. We allowed ±5 m on each raw twelfth depth. None was
negative. Click and minute depths may share sensors.

After scoring we asked how much drift the successful lists need.
For each list take the largest positive lower-minus-upper excess
divided by the time between those marks, or zero if none.
The smallest required rate limit is 15.681 ppm, or 27.376 ppm
with the depth check. Insisting on one constant rate leaves two
successes among 280 lists. They tie despite requiring opposite
drift directions and giving different absolute errors.

| Allowed slope of q (ppm) | Full speed → adjusted (m) | Saved (m) |
| --- | ---: | ---: |
| −24.97 to −15.68 | 21.71 → 19.50 | +2.21 |
| +25.46 to +26.11 | 19.37 → 17.16 | +2.21 |

With depth and one constant rate, none of 25 reaches the target,
best 21.16 → 19.34 (+1.82). These assumptions lack independent
calibration.

## Would earlier movement do as well?

Use the same clock limits to optimize the names separately in each
comparison. Each cell again gives both mean errors and savings in
metres. The matched comparison uses only the 24 stretches with both
directions available.

| Comparison | Cases | Opening vote | Best with one clock |
| --- | ---: | --- | --- |
| Last minute ending before either first mark | 26 | 26.17 → 29.05 (−2.88) | 29.84 → 29.03 (+0.81) |
| Real issues with matches | 24 | 19.75 → 20.37 (−0.63) | 21.46 → 18.23 (+3.22) |
| Matched minutes ending 3–60 min earlier | 24 | 25.75 → 28.46 (−2.71) | 26.33 → 26.74 (−0.40) |
| Measure 3–60 min to matched issue instead | 24 | 30.19 → 33.95 (−3.76) | 30.72 → 31.54 (−0.82) |
| Use pre-opening speed for the later forecast | 26 | 36.21 → 36.07 (+0.14) | 42.77 → 40.32 (+2.45) |
| Add 10 m along own motion | 26 | 19.98 → 21.92 (−1.93) | 19.98 → 20.15 (−0.17) |
| Continue half speed as in T-1372 | 26 | 42.04 → 36.89 (+5.15) | 42.40 → 36.27 (+6.14) |

The opening names still lose to full speed at the real issues.
Match on signs of motion and depth difference, both baseline flags at issue and
nearby depths and speeds. Two hypothetical A-caller matches and
one B-caller match are missing. With both roles covered, there are
23 distinct earlier minutes per direction and 24 with the original
mixture. Anchoring at issue gives 23, 24 and 24 respectively.
There may be clicks in those earlier minutes too.

The adjustment points up in 22 of 26 cases under the opening names
and four under the reversed names. With the opening names, the
proposed listener already moved away in 15 of 26 pretest minutes
and 20 of 26 minutes through issue. The twelfth mark on the proposed
recipient precedes issue by 11.17–70.03 s across both sets of 26.
In 11 of the 52 views the **whole** speed minute follows that mark.
Shifting both click origins by −1 s leaves 11, and +1 s gives eight.
A prompt response could be inside the baseline.
Continuing motion, common dive phase, prey and sonar remain rivals.

## Recount the openings

**22 December 2026, written out after scoring.** The [first plan](plan.md)
referred to these earlier methods. Here are the details we used.

1. Follow [T-505](../pressure_time.py). For sw19_241a and b sort
   finite `sss`, `z` pairs in `clall.txt` by elapsed seconds. Use
   median depth at duplicate times. Neither tag had any. Add 4,230 s
   to B to put both lists on A’s scale, starting at 08:32:45.4 UTC
   on 29 August 2019. Keep the original UTC grid on each tag for
   finite `depth_first` in `mtab`, sorted by `datetime` where `ind`
   names that tag. For earlier comparisons take `fitBool_baseline`
   at each reading's original row. The forecast uses no flag.
2. As in [T-1338](../click-maker/click_maker.py), compare five
   consecutive marks on A with five on B starting from 3 s before
   A's first mark up to but excluding 3 s after. Require each of
   A's four gaps to exceed 0.2 s and each corresponding gap on B
   to differ by less than 0.002 s. This gives 1,525 windows.
   Requiring B's gaps also to exceed 0.2 s leaves the same windows.
3. Take all five pairs from each window. Sort the 2,441 distinct
   pairs by A time then B minus A. Look through stretches in reverse
   order of creation. Append to the first whose last pair is at most
   60 s earlier by A and differs by less than 0.020 s in B minus A.
   Otherwise start a stretch. Keep stretches with at least 12 pairs, numbering
   stretches in creation order. Truncate at issue by using only
   windows with both fifth marks already present, then repeat the
   grouping and require the same first 12 pairs.
4. Follow the [opening vote](../sonar_clearance.py) on each full
   tag list available at issue. At the first pair divide the preceding
   gap by the median of the next three gaps on that tag. Take the
   absolute natural log. If one value is below 0.1 and the other
   above 0.2, credit the smaller. Otherwise abstain, including any
   missing gap. Use [T-1372's grid](../sonar-clearance-plan.md#grid-detail-before-scores)
   with the [planned history and forecasts](plan.md#one-previously-examined-encounter).
   In an issue tie put the earlier stretch number first.

## Independent reconstruction

Two Grok analyses received the plan and original inputs without the
new scores or program. One searched the two choices per stretch by
branch and bound. The other used mixed integer programming. Both
recovered the 50 stretches, the 26 cases, the opening errors, the
free and clock maxima and the four-change minimum. A separate
enumeration found the same 53 lists above the threshold and the
same requirement on 33. A fourth check searched for any surviving
list under each proposed set of verified names. It reproduced the
one to four confirmations, the four error pairs in the table and
the sole exception on 35. A separate calculation using movement
inequalities for all consecutive receipts recovered the 4.38 m/s
bound. All reuse the same encounter.

There were failed attempts. One reconstruction scored a minute
crossing the first mark. Moving it back one reading recovered
T-1372's half-speed pretest (45.80 → 43.81 m) and the full-speed
result above. Fixing the clock correction to zero wrongly excluded
one case under the optional depth check. Another attempt linked
window starts alone and counted 49 stretches and 2,027 pairs.
Keeping all five links per matching window and scoring the other
whale restored the starting results. Our synthetic check caught a
wrong expected match. A later assertion mixed the fixed and variable
names' step ties. Both checks are corrected in the replay.

## Limits and checks

- Rechoose the names after each omission and divide by the remaining
  stretches. The smallest maximum after deleting one was 18.24 →
  15.15 (+3.09, omit 7, tied). Among 24 blocks split at gaps over
  600 s, dropping 30–32 gave 20.68 → 17.86 (+2.82). Both upper
  extremes include omitting 14, 20.53 → 16.63 (+3.89). These are
  influence checks on one pair.
- Varying the common step as well as the names gives 19.78 →
  16.29 (+3.49) at any step from 10.62 to 11.31 m. With
  the original names, even the best common step only ties full speed
  (19.98 → 19.98).
- All 259,967 listed times lie within 2 ns of a 1/120,000 s grid.
  Resolution cannot establish the 1 ms assumption. Moving both origins
  by ±1 s changed no issues. Shifting B by ±60 s gave no stretches.
  Four gaps starting at mark 12 matched on 15 of 26, versus zero
  using either adjacent B detection. After scoring we removed marks
  with competing partners. Eight on each tag affect stretch 26,
  leaving 2,042 pairs and all 50 opening prefixes unchanged.
- [A third whale](https://github.com/DenisSergeevitch/whales2human/pull/1370)
  could fool both labels. The nearer tag could keep a cleaner rhythm.
  An echo at the caller’s tag could invalidate the travel bound.
  A recorder registering a click establishes neither hearing nor a
  response. Also, a small real change could lose with a fixed 10 m step.
