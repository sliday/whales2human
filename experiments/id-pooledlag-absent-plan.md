# Neither of the two names is present

After seeing 7/13 wrong names with separated medians on the fixed
Jan 23 gallery, test the pooled method on those same 2007 absences.
For each of six pairs among Jan 23's four labels, exclude that pair
and Jan 23 from training. Use all remaining 2005 dates and labels.
Require both classes. Enroll the two candidates on Jan 23 alone.
Use #1535 resampling and original anchors as in #1544, separately
per channel. Reuse the three pooled features and .80 threshold.
Report either, both and exactly one name accepted, with the original
40-feature fit and direct radius gate for context. Require at most
one query with any acceptance per pair per channel. Match the panel
with queries of the same two IDs later in 2005, excluding the query
date and later dates from training as before. Report 25% true-only
coverage check over supported queries per pair. No threshold tuning.
The 13 clips are reused across pairs, including one shared audio pair.
