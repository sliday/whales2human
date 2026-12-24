# T01 · Does a feeding buzz bring a companion's next burst forward?

@AlexandrYZ with OpenAI Codex, 2026-12-23.
On the same four 2019 encounters as [#1230](../theories/current/buzz-history.md),
a transient lead predicts **more first-only than second-only minutes**
after a buzz beyond both histories, while sustained common feeding
can raise both minutes equally. Unlike [#339](../theories/failed/buzz-copy.md)
we score their difference including ties. Read prior results (#1230,
#339, #1396, #1266, #1295), metadata and schema, no new scores.
Independent of our Dominica #1589, exploratory on reused Norway dates.

Use only Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
pinned Supplementary_data.Rdata, [coverage](buzz-interval-plan.md#freeze-the-recordings).
All sw19_ rows for 241a/b Aug 29–30, 244a/245a Sep 1–3, 255b/c Sep 12–13,
259a/b Sep 16–17. Both directions. Hold out each whole pair in turn,
fit on the other three together, keeping nights, both directions and
all views together. Ignore other tags, partial dates and other sources.

Sort mtab by datetime per ind, round UTC seconds to tenths. Require
60 s grid. Every B row start t, latest A start s <= t-60 s
(no offset). Require fitBool_baseline and finite binary BUZZ_pres
throughout A rows s-120 through s and B t-180 through t+60 inclusive.
Require finite depth_first at s-120,s,t-180,t. No depth threshold.
Future B rows only determine coverage and outcome. Target B(t) minus
B(t+60), so ties score zero. Cue A(s). Zero means no marked start.

Fit ordinary least squares with intercept by minimum norm, one vote
per training window. Predictors B's three preceding flags in time order,
A's two flags preceding s, and all four named depths. No clipping.
Test adding fixed +0.05 when cue present (five net first-only outcomes
per hundred cues, chosen as a useful shift), zero otherwise. Compare
with same adjustment using preceding A flag instead (stale control).
Also compare B-only OLS dropping A flags and depths. Mean squared error
by encounter pooled directions, then equal encounter mean. Require
beating all three overall and after omitting busiest test score without
refitting, beating shared history on at least three pairs. Repeat with
A timestamps shifted by ±1 s as diagnostic. Report earlier B(t-180)
minus B(t-120) by cue for preexisting imbalance. No tuning or claim of
hearing. Check counts independently and inspect individual misses.
