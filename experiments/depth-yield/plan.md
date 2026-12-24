# Does a whale give way when another heads toward its depth?

23 December 2026 · @levdikpavel with OpenAI Codex · exploratory

Closest is [T-1789](../../theories/current/depth-refresh.md) on the same
2020 ADEON encounters. If a neighbour's movement toward B's depth
predicts B giving way, updating only on approach should beat following
that neighbour equally on approach and retreat, **even for the difference
between the two tracks' future speeds**, which removes common vertical drift.

[Shared depth](../../discoveries/shared-depth.md) and
[T-1692](../../theories/failed/depth-disagreement.md) tested movement
toward other whales or a previous layer. [T-1954](https://github.com/DenisSergeevitch/whales2human/pull/1954)
and [T-1999](https://github.com/DenisSergeevitch/whales2human/pull/1999)
test lateral spacing on overlapping recordings. Here the acoustic cue
is which way the neighbour is swimming relative to B's depth, inferred
from its ordinary clicks. Shared prey, independent changes in diving
speed or range errors could mimic a response. Depth alone cannot show
proximity, a catch or who heard whom.

## Inputs and split

Use @abarsegov's published [strict forecasts](../adeon/vertical-forecasts.csv)
(SHA-256 `2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003`)
and [file manifest](../adeon/test-files.csv)
(`ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e`)
from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Require a unique basename and matching station and file-start UTC date.
One file has four 16 kHz channels, one clock. Use written precision,
no clock correction. These are derived track estimates. No audio read.

All dates are spent. Fit nothing. Inherit the 2018–19 coefficients
below. No fresh holdout or reservation. Use only 2020 rows in the
629-row export, keeping all views on a date together, including
overlap with #1060 and SAON. No transfer to 2017–18, whose depth
forecast table lacks local track IDs, time and neighbour rate.
After reading the parent results, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
I counted reciprocal inputs with next_rate removed. I found 90 pairs
at grid times on 12 dates. No new scores viewed.

| Station and recorder | 2020 dates of recording start | Use |
|---|---|---|
| BLE AMAR705 | Apr 15, May 3, Jun 7, 8, 9, 12, 15, 21, 26, Jul 3, 4, 6 | reciprocal test |
| BLE AMAR705 | Mar 17, Apr 5 | parent rows only |
| CHB AMAR706, SAV AMAR679 | Aug 8 and Aug 17 respectively | parent rows only |

## From clicks to two tracks

Use the [export](../adeon/depth_checks.py) as the starting data.
Its [train and copy screens](../adeon/neighbours.py) require ≥60
clicks, median interval >0.4 s, >40% within 0.12 absolute log ratio
(strictly below) of a running seven-gap median. [Separation](../adeon/heading.py)
needs ≥20 s overlap, median angle ≥5° at 25 evenly spaced points and
<25% fixed-lag copy share both ways. The copy check takes the largest
share in adjacent 4 ms bins within ±2.6 s, stepping 60 s from the
later start with ≥20 clicks per track and 3 s padding on the comparison
track. Retrospective assignment, echoes and masking remain concerns.

At issue t seconds from file start (120, 180, … with 120 s left), d
and v are B's fitted midpoint depth in metres and downward rate in m/s
in [t−66,t−6). u is the rate in [t−126,t−66). Predict y = next_rate
in [t+6,t+120). The six-second guards limit smoothing across t.
The [parent fits](../adeon/vertical.py) use direct and surface paths
at 1,500 m/s, ≥12 paired clicks spanning ≥60% of the window, range
≤3,500 m, absolute slope <2.5 m/s and ≥10 remaining points in each
of three clipping rounds. Range fits use ≥30 clicks before t−6 and
hold range fixed after t. See the [full range and clipping rules](../depth-disagreement/README.md#reading-the-clocks).
Track membership and follow-up are screened offline. No verified
arrival at B, physical clock bounds, attachment or individual IDs.

- Take every unique (recording, second, whale) as B. Within that file
  and second seek another ID A whose (depth_m, last_rate) equals B's
  (neighbours_depth_m, neighbours_rate) exactly and vice versa.
  Require a unique reciprocal match on both sides. A rounded group
  mean might coincide with one track. Never follow an ID across files.
- Keep one unordered pair per match. Reject equal depths, or missing
  d, v or u on either side. Require both outcomes for scoring only.
  Ignore earlier_depth_m. Use both directions once. The sample
  conditions on both tracks having appeared in the export.

## Fixed forecasts

For B let a and w be A's depth and last rate. Let x=d/500, z=min(d,300)/300.
Use the [T-1257 coefficients](../adeon/vertical.py) without clipping.

- Own H = 0.29 + 0.332v + 0.189u − 0.125x − 0.087z − 0.066x².
- Context C = 0.215 + 0.323v + 0.187u − 0.035x − 0.069z − 0.083x²
  + 0.01w + 0.128(a−d)/500.
- A heads toward B's fixed depth when (d−a)w > 0. B could be moving
  too. On approach alone F adds 0.25w to C, thus away from A.
  This quarter is a test of partial following, chosen before scoring.
- Rival U adds 0.125w on every row, the average of applying the
  quarter on approach and applying it on the complementary rows.
  Mirror M adds 0.25w on the complement only. U lets shared vertical
  movement help without distinguishing the two directions.

Score squared errors averaged across both directions, then pairs at
grid times within date, then dates equally. For a second score apply
the same loss to **half the deeper minus shallower rate**, ordered by
past d, for both forecasts and outcomes. This removes any identical
future speed added to the two whales. Also report half-sum loss.
Together they must recover total loss. A miss means F has larger
squared error than C. Report ties, examples and date contributions.

## Decision and stress tests

Require ≥60 pair-times on ≥8 dates and ≥25 ordered rows of each
approach class. Otherwise inconclusive. Retire if F saves less than
.001 (m/s)² against C in total, fails to beat H or U in total, or
fails to beat C and U separately on the half-difference. The .001
floor represents a 0.032 m/s RMS error component. A candidate also
needs positive lower 95% date bootstrap limits on all five savings
(Python Random(1332), 20,000 draws via choices of sorted dates, ranks
500 and 19,500 from one) and positive savings after each date deletion.
Otherwise inconclusive.

Break the directional link by exchanging F and M for all rows of any
subset of dates. Report the exact fraction with total loss ≤ observed
including ties (1e−12 tolerance). Require ≤.05 for a candidate. This
preserves the recorded speeds and activity and assumes day symmetry.

Report without changing the decision rule:

- Recompute the approach gate only with d−a replaced by
  d−a + s(v−w), s = −30, +30 and +36 seconds from the midpoint
  (minute edges and issue). Count changed gates. These are projections.
- Check rows where B was not already moving away, (d−a)v ≤ 0,
  separately for u and v. Average ordered errors within date then
  equally over nonempty dates for these subsets.
- Keep the earliest time in each file then the next ≥120 s later
  greedily, retaining all pairs at each kept time. Also weight files
  equally within date and group consecutive UTC dates into blocks
  (average date means within blocks then weight blocks equally).
- Bound total saving against C for any multiplier in [0,1] replacing
  0.25 in F. Verify cases and scores independently. Change future
  rates and check that forecasts do not change.

Run `python3 -I experiments/depth-yield/score.py --rows FILE` for the
date table and every direction, including misses. Use an external
CSV. A second calculation will check it against the pinned inputs.
