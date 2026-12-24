# Removing conflicting target windows left the waveform contrast intact

Local [plan](id-weakambiguity-plan.md) · [Code](id_weakambiguity.py) · [Targets](id-weakambiguity-targets.csv) · [Collisions](id-weakambiguity-pairs.csv) · [Contrasts and dates](id-weakambiguity-summary.csv)

Of 89 ungrouped transfer queries in [weakarray](id-weakarray.md),
four pairs from different A tracks shared the same nearest channel
2 peak. They mapped to 85 distinct nearest peaks. The broadest
exclusion removed 15 of 89 queries, including overlap with other
types of queries. The mean contrast on the other channels changed
from +0.221 to +0.224 among [weakassign](id-weakassign.md)'s
comparable cases.

## Where the duplication arose

Use B file and integer sample index as an event key. Across
810 transfer queries, 714 had a B track mark in the ±10 ms
window on any track. Their nearest marks represented 687 unique
times, 25 used twice and one three times. For channel 2 peaks,
802 queries had 772 distinct nearest times, 28 used twice and
one three times. All predictions used distinct A samples and
distinct B center positions within file.

| Conflict among transfer queries | Pairs | Different A tracks |
|---|---:|---:|
| Target intervals intersect |47|40|
| Potential waveform cuts intersect |59|50|
| Any common SW mark |29|29|
| Same nearest SW mark |28|28|
| Any common channel 2 peak |33|33|
| Same nearest channel 2 peak |31|31|

Conditions overlap. Remove both endpoints of all conflicts,
109 queries in total, before computing subsets. This includes
all 59 pairs with centers less than 480 frames apart. A missed
track cannot reuse a SW mark within its own gate but can share
waveform samples with a neighboring tracked query.

## Target minus shifted control

| Transfer comparison | Original n | Original | Retained n | Retained | Query-weighted | Drop one date |
|---|---:|---:|---:|---:|---:|---:|
| Positive channel 2 |694|+0.220|612|+0.219|+0.287|+0.198 to +0.244|
| Missing channel 2 |96|+0.195|79|+0.193|+0.158|+0.176 to +0.211|
| Ungrouped channels 1,3,4 |83|+0.221|71|+0.224|+0.182|+0.183 to +0.251|

The [11.02,13) guard left 224, 30 and 27 observations with
contrasts +0.220, +0.171 and +0.210. Five overlapping pairs
in the clock screen involved no repeated nearest marks.
After exclusion the screen contrasts were +0.169, +0.123
and +0.197. Shifted controls were unchanged. Distinct target
cuts can still share context, controls and full-file tracking.
No independent sources or identities are established.

## Replay

Use the [weakarray](id-weakarray.md) inputs including #1622 peak
tables. Run `python3 -IB experiments/id_weakambiguity.py ../inputs`
after weakassign. Optional second and third arguments supply the
weakarray and weakassign directories. An independent ordered
nearest-neighbor scan reproduced every excluded target.
