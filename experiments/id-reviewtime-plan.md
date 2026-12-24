# Does disjoint review help when reused peaks are free?

Exploratory cost sensitivity on the original alert tables. [#2199](https://github.com/DenisSergeevitch/whales2human/pull/2199)
found 52 Remote episodes versus 36 at matched alert count.
[#2201](https://github.com/DenisSergeevitch/whales2human/pull/2201)
found 26 versus 25 with March segment quotas. An overlapping alert
can reuse three already inspected peaks. Cost in distinct filtered
peak indices is a hypothetical review model. It measures neither
human time nor effort spent on checking pair relationships.

## Frozen panels and costs

Remote primary, March S07 forward 10 ms transfer separate. Do not mix
peak indices from different searches. Reproduce the full alert count,
disjoint, local and global score selections from the tables. For each
show reviewed alerts, unique peaks and primary episodes, with no free
extra alerts in this original count comparison. Count a peak once by
file (merged March segment) and filtered index. Ignore absolute time
and possible shared conditions between files.

## Equal peak caps

Fix the two original score orders, all alerts and the greedy disjoint
subsequence, ties by file then earlier start. Let D be the number of
disjoint alerts. For each k from 1 through D, cap review at 4k peaks.
For the local comparison use the same per-file peak allowances as
the first k disjoint alerts (four times their per-file counts).
For global comparison use the one pooled cap. Process each order
greedily, skipping alerts that would exceed the cap, accepting later
ones that fit. Only unseen peaks cost anything. At the end credit
**every** original alert whose four peaks are already covered, even
if it was skipped or excluded from the disjoint list. No additional
peaks and no labels for selection. Report actual spend, free alerts,
hits and episodes across the complete curves. Also give means over
all k and the original equal-alert endpoints. Local cap allocation
uses no target information but inherits the disjoint ordering.

Require higher primary episode recovery at k=D against both controls
and higher mean coverage across caps for an advantage to survive.
Recompute the endpoint after omitting each recording group with
surviving disjoint counts and global reranking, requiring both strict
gains under each deletion. Repeat on March separately. Preserve the
original gap-three target, no changes to detections or alignment.
These reused annotations are not independent animal identities.
