# Does one-reference deletion improve abstention at equal coverage?

Exploratory reuse of [#1754](id-pooledlag.md), [#1802](id-tailgate.md)
and [#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111).
The latter issued 57/137 names after removing the true identity. #1932
balanced enrollment size. Here compare robustness to removing each
single exemplar against simply requiring a larger confidence cushion.

Enroll all 78 S01/S07 clips on 23 January 2005, names 5560, 5561,
5703 and 5727. At clip end compare all 153 later 2005 queries through
2 March and 13 on 15 February 2007 per channel (same recordings).
Use #1754 x39 absolute difference in samples transformed by log(1+x),
plus 1 minus centered cosine twice (x9..38 and c0..29, flat maps to
zero). Each label scores its median distance. Its radius is the
nearest-rank 90th percentile of each member's median cost to the other
members. Issue unique lowest if slack >=0, the lesser of radius minus
best cost and runner-up minus best minus 0.25. No feedback.

Require the same issued name on the intact gallery and every single
reference deletion, recomputing medians and radii. Separately remove
each entire label before running both rules on all queries. For an
offline workload control select the same number of original issues
as passed deletion, per roster, date and channel, taking largest intact
slack and sharing tied boundary credit equally. No outcomes in selection.
Report all intact decisions and counts, including 5130 separately
and each later channel. In each reduced roster count issues on the
omitted name as false and remaining enrolled hits separately. Aggregate
omitted trials once per true name. Other exposures repeat the same clips.

Require at least five fewer masked issues than the equal-count control,
positive savings omitting each 2005 test day, no loss of full-roster
correct issues or rise in its errors and retain at least half the
original full-roster known hits. Repeat excluding #1754 shared-audio
flags on both sides. Show per-day and omitted-name counts. With only
unseen names, equal coverage implies equal false issues. No caller
localization, independent replication or recipient prediction.
