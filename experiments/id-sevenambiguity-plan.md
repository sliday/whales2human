# Does an assigned pair survive perturbing both its marks and gallery?

Exploratory after #2173 saw 10/46 and 7/32 false accepted single
removals after grouping. [#1519](id-joint.md) used pulse distances.
#2130 dropped training dates for a single-clip classifier, #2136
merged confusable names, #2142 gated on history length and #2145
asked for votes from two reference days. Here challenge the same
ordered assignment by removing one of its seven acoustic observations
and by deleting a reference day. Neither the omitted name nor the
test label enters the decision.

## Frozen comparison

Keep all #2173 all-mark cases, including all negatives, both frozen
#2172 gates separately and the oracle diagnostic. Verify original
#2173 decisions before analysis. Primary is the held-date gallery
(including future dates), descriptive forward uses strictly past
days, keeping unsupported cases. On the original fixed groups only,
accept a named pair if it would still be issued, in the same order,
after every single gallery-date removal and every single query-mark
removal, one change at a time. Recompute affected label medians or
mean autocorrelation peaks. Require the original unique minimum and
4.41-sample gate on each rerun. Losing an assigned label or emptying
a group fails stability. No change to partition, thresholds or labels.
Report each veto separately and a support control requiring both
assigned labels on >=2 reference days and >=2 query marks per group.

Show natural and masked results separately as #2173. Single and double
omissions reuse positive queries. A volume match within hidden trials
alone is vacuous since every assignment is false there. For comparison
at identical gallery and volume, extend each single deletion to all
other components on that date as well, including negatives. Use each
enrolled label in turn, even if absent on the test date. Rank original
issues by largest margin to runner-up summed distance or smallest
best summed distance. Match stable issue count within date and deletion
with fractional boundary ties. Report informative strata, exact hits,
hidden and other false issues, and omit each date. Also compare at
equal global count within that extended challenge to expose sparse
strata. These are batch controls on dependent queries, never online
thresholds. No control gets truth or hidden status as features.

Require >=5 natural assignments, >=80% precision, >=20% recall and
<=10% conditional single-mask false acceptance on positives reaching
naming in both held-date models. Require fewer false hidden assignments
than both within-stratum matched controls without losing exact hits,
also after each date omission. Report failures including ties and
vacuous abstention. Labels are catalogue annotations only.
