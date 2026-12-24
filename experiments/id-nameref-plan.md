# Two isolated marks per label with both candidate names supplied

Local, oracle-assisted diagnostic. #1511 used whole simultaneous
codas and references from other dates including future dates.
Rolecontrol reused six later 5560/5561 pairs against January 23
using entire surviving series. #2173 used seven marks and no name
pair. Namefour identified 21 seconds across 18 components and four
dates before budget constraints, 15 involving 5560/5561. Here
supply both catalogue names and clean groups and measure only the
orientation from two marks per group with strictly prior references.
No detection, attribution or physical identity claim.

## Support and controls

Use the 21 namefour clean_past seconds exactly. Recheck #2144
anchors, global uniqueness of 441-sample cuts, separation >441
samples from every other component anchor including outside the
second, and exactly one contributing clip per label for selected
marks. Take the earliest two surviving times per label. Drop and
count any case mixing contributing clips within a group or missing
past references. Stop before acoustics if fewer than ten components,
two pairs or two dates survive. Report the first group's label
frequency by pair and a retrospective majority ceiling for a fixed
pair-specific order. The prior-frequency baseline assigns the more
frequent earlier name by distinct component count to the earlier
group, half credit on ties.

## Frozen acoustic rule and challenge

Use #1399 mean-subtracted 441 samples [-88,353), absolute
autocorrelation normalized by zero lag at 89..220 samples, first
maximum of the mean curve. Gallery uses all earlier clips per
label except clips with any repeated window. Aggregate clip peaks
by median within component and then median over components. Minimize
total absolute distance to the two name medians across both orders,
half credit for ties. Never train on the query date or later.

Report by day, pair and omitted day with equal seconds and equal
components. Enumerate all binary swaps of query labels per component,
holding gallery and order predictions fixed. Also restrict swaps to
preserve first-name totals within each pair to expose order confounding.
Report upper-tail shares including ties, no independence assumption.
Require a gain over prior frequency and retrospective pair majority,
a positive gain on each date omission and conditional upper tail
<=.05 to motivate further replication. Sparse order reversals or
fewer than 20 distinct admissible swap patterns make the comparison
inconclusive. No tuning or review of additional acoustic rules.
