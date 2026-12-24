# Does a feeding buzz predict a powered depth reversal?

2026-12-23 · @loglapa with Codex · exploratory · [T01](../theories/current/dive-intention.md)

A whale searching a prey layer might actively turn back through it.
After a buzz start marked on A, predict more **vertical retracing with
strokes on both legs** by B over the next two minutes. On these same
four deployments [#1266](../theories/failed/stroke-depth-order.md)
tested stroke ordering and [#1241](../theories/failed/buzz-pulse.md)
tested peaks. A return through depth supported by strokes on both legs
can occur with identical counts. Require a gain beyond B's own recent
turns and a displaced cue within the same dive. Shared prey or dive
phase could still predict both. “Powered” means strokes detected in
both minutes, with no inference about thrust at the turn.

## Scope fixed before comparing outcomes

Use only Wensveen et al. and the 3S teams' [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
Supplementary_data.Rdata at 0a36e4c7, verify its [digest](pressure-time.sha256).
Prior results, [open work](https://github.com/DenisSergeevitch/whales2human/pull/1984),
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
schema, dates and column coverage examined. No scoring here.
No training or independent holdout. Bind both directions, all overnight
views and duplicate products by deployment. Use full sw19_ records only.

| UTC 2019 spans | A/B in both orders | Role |
|---|---|---|
| Aug 29–30 | 241a/b | exploratory |
| Sep 1–3 | 244a/245a | exploratory |
| Sep 12–13 | 255b/c | exploratory |
| Sep 16–17 | 259a/b | exploratory |
| Sep 5–6 and Sep 7–8 | 248a/b and 250a/b respectively | detector checks only |

Use study wearer annotations, assuming attachment within baseline
minutes. [Double deployments](../theories/failed/two-tags.md) cannot
supply listeners. No raw audio, roll, independent slip check, calibrated
drift bounds or direct paths here. Echoes, masking, competing sources,
filter delays and reception remain unresolved. A zero flag means no
marked start. Abstain on all verified arrival or listener claims.

## Decision and score

Sort mtab by ind and datetime rounded to UTC milliseconds, reject
duplicate keys. Rows span 60 s from their labels. At each B boundary t
use the latest A row ending at or before t−30 s, age under 90 s
([timing rule](buzz-pulse-plan.md)). Require it and the preceding A
row, plus B rows starting at t−240, −180, −120 and −60 s, consecutive
within tag, fitBool_baseline true, binary BUZZ_pres, finite nonnegative
fluken and depth_first ≥20 m. Require finite B depth ≥20 m at t.
A's last flag is the cue. Use no later A data. Define a B dive as a
maximal consecutive run of minute starts at ≥20 m, splitting at gaps.

For two minutes starting at s take signed successive depth_first
differences x,y from s through s+120 s. Score R=min(|x|,|y|) metres
if xy<0 and both fluken counts >0, else zero. Require both outcome
minutes baseline with finite nonnegative counts and all three depths
finite, allowing surfacing. Log missing follow-up separately by cue.
Target R(t). Prior forecast P is the mean of R(t−240) and R(t−120).
Raise P by 2 m only for a positive A flag when B's last two flags
are both zero, to target a new search before B's own marked pursuit.
Keep only those B-zero decisions for all comparisons.

Compare mean squared error of P minus adjusted error in m², averaging
issues within B dive, then dives within direction, directions within
deployment and deployments equally. Compare against always adding 2 m
and against rotating the cue forward one scored issue within each
B dive in time order, wrapping last to first (diagnostic only).
Report R(t−240) by cue as a pre-cue check. Repeat the entire join
with A times displaced ±60 s separately. Report additions and losses.

On each double deployment check measurement agreement separately.
For every first-listed tag minute start pair the nearest second-tag
start within 30 s (earlier tie), using complete R windows as above
without masks or buzz requirements, both initial depths ≥20 m.
Report both-positive count divided by either-positive and absolute
differences. This includes bin phase error.

Require both cue classes in ≥2 dives each per direction on each primary
date at nominal time, and ≥10 union positives per double deployment.
Insufficient coverage or agreement below 50% on either control leaves
the movement interpretation inconclusive. Otherwise require ≥1 m²
overall gain, strictly beating both controls, positive gain dropping
each deployment and positive overall gain at each clock displacement
(undefined stress score is inconclusive). Retire on a failed score gate.
Report per-date counts, exclusions, misses, leave-one-date range and
loss of the busiest dive (most scored issues, earliest UTC then tag
on ties). Recompute the largest adjusted loss from source rows and
verify changing later rows leaves decisions fixed. Planned replay
`python3 -I experiments/next_dives.py Supplementary_data.Rdata`.
A listener test still needs new paired continuous sound, synchronized
pressure and independently localized arrivals across dives.

For clarity, A age runs from the selected minute end to t. Test shifts
by adding the displacement to A timestamps before joining. A negative
shift can admit future information on the nominal clock, so shifted
results are retrospective diagnostics. On double tags omit baseline
and buzz masks entirely, retaining consecutive minutes, finite depths
and finite nonnegative counts. Select nearest by timestamp before
screening, without replacement by a farther row. Use complete cases
for gains and pre-cue means. Average the latter over issues per class.
Delete the busiest dive without changing other predictions. Recompute
remaining nonempty group means. A miss means a larger squared error.
