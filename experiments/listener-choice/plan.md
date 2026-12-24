# Could changing the listener save the depth forecast?

@GusevV1987 · 22 December 2026 · exploratory follow-up to
[@SergeyRolich’s T-1372](../../theories/failed/sonar-clearance.md).

One list of shared clicks keeps its pace as the other breaks it.
Suppose we often picked the wrong whale as the listener. **Can the
same 10 m adjustment save 2 m per forecast over continuing at full
vertical speed if we change only the names? How many must change?**
I expect the best gain allowed by one clock to fall short.

Give the choice of names every advantage, including both answers.
Construct each forecast using only data through its issue time.
This is an upper bound on a correction to a failed rule. Reaching
the target in hindsight would leave the question open.

## One previously examined encounter

Norway, 29–30 August 2019. A and B are sw19_241a and b. Keep both
dates, tags and all views together. No fitting a predictor, split
or replication claim. I know T-1372’s 19.98 → 20.56 m mean absolute
errors at full speed, its 5.15 m gain at half speed and its reversed
roles check. We have examined these clicks, clock fits and possible
outside sources already. No score yet for the bound.

Check the [two hashes](../pressure-time.sha256) before reading
Marques and the field teams’ [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and Wensveen and colleagues’ [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Use [T-505](../../theories/current/pressure-time.md) for alignment and
[T-1338](../../theories/current/click-maker.md) for matching. Reproduce
the [corrected T-1372 selection](../sonar-clearance-plan.md) and
published errors first. Stop and reconcile any discrepancy.

- Expect 50 stretches of at least 12 paired marks, 2,050 pairs.
  Keep the 30 openings where the preceding gap differs from the
  median of the next three by under 0.1 absolute log units on one
  list and over 0.2 on the other. Credit the steady list for
  comparison only. Exclude the other openings throughout.
- Compute both roles. Each candidate recipient uses its own first
  minute reading at least 10 s after the later twelfth mark
  on the printed alignment. Add 4,230 s to B elapsed time and
  use A origin 08:32:45.4 UTC. Require the first 12 links and
  vote on lists cut at issue. Use four consecutive minute readings
  through issue on each tag, the latest other reading under 60 s
  old and the same history requirements for the pretest below.
- As in T-1372 keep the first issue per UTC minute across roles
  for the original choices and again for the reversals. Check for
  collisions also between different stretches under mixed choices.
  Require recipient depth 60 s later. Report all losses. Stop on
  any collision or different retained cases. Expect 26 stretches.
  Assume attachment during the pressure records. Keep all phases.
  Verify the inputs and predictions with later observations removed.

For recipient depth z, change v over the last minute and latest
other depth w, predict depth 60 s later as max(0, z + v). Compare
with max(0, z + v + 10 sign(z − w)). Positive depth points down.
A tie adds zero. Count the directions and whether v already points
away before opening the new target errors. Average absolute error saved in metres equally over
stretches. The 2 m threshold carries T-1372’s original margin over
to a stronger baseline. Apply it before rounding.

## Price a change of names

Calculate the original, reversed, best and worst possible assignments
and the fewest reversals to reach the target. First allow any A or B
choice on each stretch. Then impose one clock for all 26. Report
when the target is impossible. A switch can improve the sum by at
most 20 m. Check that simple bound too.

For the clock test suppose one wearer made the twelfth click, the
near tag marked its direct pulse and the far mark belongs to that
click. Allow 20 m from source to tag at emission, tag speed up to
15 m/s, sound speed at least 1,400 m/s and 1 ms error per stamp.
The near path is at most R = 20 / (1 − 15/1400) m. The other tag
cannot receive earlier by more than R/1400 seconds. These allowances
are assumptions. A late echo at the near tag could defeat the test.

Let d = b + 4230 − a for the twelfth pair in raw elapsed seconds.
Add q(b) to B for this screen only. Allow any offset and even
variable drift up to 50 parts per million. With h = R/1400 + 0.002 s,
caller A requires q(b) ≥ −d − h and B requires q(b) ≤ −d + h. A lower
bound exceeding an upper bound by more than the permitted drift
between their b times forbids those joint choices. Count conflicts
before scoring. Supply a checkable optimum for this relaxation.
It permits impossible paths. The extra clock freedom never moves
an issue, changes a measurement or licenses a claim of live access
to the other tag. All forecasts use the published table convention.

**Decision.** If even the clock maximum falls below 2 m, changing
names alone cannot reach that margin on these retained cases under
the assumptions. A higher maximum cannot establish caller identity
or prediction. A third whale defeats both proposed caller labels.
Separately allow abstaining on any cases for zero saving there
(continue full speed, keep denominator 26), with no clock constraint
from abstentions. Also allow one free A/B choice outside the clock.

## Try to break the answer

- Delete each stretch and each block in turn. Start a block after
  a gap over 600 s between successive twelfth A marks. Report the
  range and influential omissions. There is no between-pair precision.
- Repeat with 1, 10 and 20 ms error per stamp crossed with 0, 50
  and 100 ppm. Separately move both click origins by ±1 s. Try false matches
  shifting B by ±60 s and replacing each twelfth B mark by its
  adjacent detection on either side, checking the original four
  gaps starting at the twelfth where available.
- As a sensitivity allow ±5 m error per raw click depth. For absolute
  depth difference D the far delay minus the near delay is at least
  max(0, D − 10 − R)/1600 − R/1400 seconds before stamp errors,
  allowing different path speeds of 1,400–1,600 m/s. Check negative
  depths, impossible cases and conflicts. Declare depths below −5 m incompatible. No clipping.
- Bound gains also if one common nonnegative step replaces 10 m.
  Check zero, floor and target crossings and the final tail.
- Compare half speed, 10 m along the recipient’s own motion,
  and using its last complete pre-opening minute change in place
  of v. Repeat the full-speed test on the minute ending at the last
  recipient reading strictly before the first mark on either list.
  Optimize that comparison under the same clock restrictions.
- For each possible recipient also find a comparison minute ending
  3–60 minutes before the first mark. Use the same history, signs
  of v and z − w, and baseline flag at issue on each tag. Minimize
  |Δz|/100 + |Δv|/20 + |Δw|/200 in metres relative to the real
  issue, latest wins ties. Allow reuse. Report missing matches.
  Compare the original roles and reassign both real and comparison
  cases under the clock on stretches matched in both directions.
  Never assume those minutes silent. A response already in v,
  shared dive phase, prey and sonar remain possible.

Test synthetic reversals, drift boundaries, outside sources, floors,
missing follow-up and changes to later data before field scores.
A second analyst will have the plan and pinned inputs without the
first program or scores. Preserve failures. Timing alone cannot
establish hearing, a response or meaning.
