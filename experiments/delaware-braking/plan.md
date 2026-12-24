# Delaware braking · 23 December 2026

@loglapa with Codex. Exploratory, frozen before computing this contrast.
If irregular spacing marks a local change to concentrated search, the
other tag may cover less vertical distance even without reversing.
Closest on these very dates, [#1598](../../theories/failed/coda-1598.md)
tested repetition of an interval bend. Here increased interval scatter
must selectively improve a forecast of **absolute net depth change**,
even against general slowing in a shared dive phase. Unlike
[#1774](../../theories/current/vertical-retrace.md) this neither counts
retracing nor compares busy minutes. A smooth ascent can brake.

## Material and clocks

Use only Marques et al. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
f35af43 clall.txt SHA256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Header and hash checked, prior published outcomes including #1598,
[#1627](../../theories/failed/broken-clocks.md) and
[the Atlantic screen](../../theories/failed/buzz-mean.md) known.
No training or fresh confirmation. Keep both directions, all dives,
other annotations and overnight continuations together per July 2003
date. No other dates, partial or uncertain links admitted. Animal reuse unknown.

Copy [#1598](../coda_1598.py) offsets from
[S300C](../../SOURCES.md#s300c-which-tags-overlapped) and
[S300D](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags).
Assume sss starts at deployment, never re-zero at first mark.
16th sw03_197a/b add 4644 s to b, 25th sw03_206a/c add 4423 s to c.
Use entire lists without clipping to rounded durations. Repeat adding
−60, −1, +1, +60 seconds to these offsets separately and +499 on
197 only (stress the Ward discrepancy, not a corrected origin).
No clock fit. Tag-on evidence is deployment level only. No verified
wear interval, synchronization, sample or filter delay, drift, source,
echo exclusion, propagation bound or direct arrival. A denotes marks
on one recorder and B the other depth proxy. Abstain on every listener
and causal order claim. [#1892](https://github.com/DenisSergeevitch/whales2human/pull/1892)
also makes the pressure lookup a concern.

## Decisions

Sort per tag by decimal seconds rounded to nearest microsecond (ties even),
first file row per time. Use binary64 z metres. For each B take t = 30,
40, 50 … seconds on its own elapsed clock through its last mark.
Read each tag at t−30, −20, −10 and t using the latest mark at or before
each boundary, at most 2 s old. Require all eight values finite and both
current depths at least 100 m. In each of (t−20,t−10], (t−10,t]
require at least four distinct marks per tag. Within each bin take
largest minus smallest consecutive gap in integer microseconds, excluding
cross-boundary gaps. Trigger if A's second spread strictly exceeds its first.
All other cases serve as controls. No absence inference. Score only with
a similarly fresh finite B reading at t+10, timestamp strictly after t.
Count missing separately. No future screen on A.

## Forecast and challenge

For each tag let u,v,w be absolute differences between successive boundary
depths, oldest first. Predict B's next absolute difference in metres.
Own forecast H = (vB + 3 wB)/4. Shared forecast S = .9 H + .1 wA
allows a common pace. Reduce S by 20% on triggers only, a modest fixed
braking prediction. Compare mean absolute error over all scored ticks
against H and S, identical braking on B's own spread increase instead,
and braking on every tick (regression to slower motion). Also rotate A
flags one scored tick forward and backward circularly within each directed
pair in time order, keeping S and outcomes fixed. These are diagnostic
decoys only. Report previous slowing wB−vB by flag and repeat nominal
comparison where wB >= vB to challenge braking already underway.
Repeat nominal analysis rounding every z to nearest metre (ties even).

Pool directions within date. Require at least ten scored triggers and ten
controls per date nominally or call inconclusive. Retire if updated MAE
does not strictly beat both H and S on each nominal date. To advance even
as a proxy require beating every comparator on both dates and beating
H and S in each sensitivity with the same minimum support, else unresolved.
Give equal-date means and leave-one-date-out range, no independent-tick
inference. Compare changed decisions on fixed B grids, recount independently
and show individual misses. Seek continuous independently clocked pressure
and confirmed arrivals on new pairs before biological testing.

[Click brake](../../theories/failed/click-brake.md) and
[#1712](https://github.com/DenisSergeevitch/whales2human/pull/1712)
used different dates to test curvature and departures from a projected
course. Here the predicted change has a direction in speed. Acceleration
on the same course can produce a large departure and contradict braking.
For each rotation the last and first tick wrap within direction and date.
All grid comparisons use the same elapsed B time even when eligibility changes.
