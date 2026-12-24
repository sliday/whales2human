# Historical scatter leaves one comparable missing call

[Plan 910a1f3e2](id-newscatter-plan.md) · [Code](id_newscatter.py) · [Coverage](id-newscatter-coverage.csv) · [Query scales](id-newscatter-queries.csv) · [Comparisons](id-newscatter-pairs.csv) · [AUC](id-newscatter-summary.csv)

**Post-score correction for #2529.** The [2 ms screen](id-newcaller.md#which-recordings-count)
removes both sides of each match before fitting, including disputed
labels. Of 36 comparable missing calls, only one still has an
enrolled counterpart after requiring a historical scale. It belongs
to 5722 in F 1+1+3 on February 12, 2010. The label already occurred
in another cell. No first appearance has a matched comparison.

| Stage | All queries | Missing template | Of which 5586 |
|---|---:|---:|---:|
| Named S01 |2422|952|329|
| At least two candidates |1752|481|307|
| Previous ratios available |1752|481|307|
| Shape scale available too |584|36|0|
| Both classes in same cell |20|1|0|

Among 481 missing calls with competition the closest template
has one prior date for 275 and two for 170. Of 307 competitive
5586 calls these counts are 220 and 87. In the 36 originally
comparable missing calls, 24 and 11 fail respectively. No tie
or zero shape scale explains those losses. Of 36 scored missing
calls, 19 are on the first date of their label. These 36 and the
36 comparable before scaling overlap in just one call.

## Descriptive comparison on common support

Each scale is the root mean square distance of previous daily
means from the other previous days' mean. At least three dates
are needed under the plan so every refit retains two. Choose the
nearest template before scaling. No pooled substitute is used.

The single missing call is compared to two calls of 5560 and 17
of 5727. Weighting the two ID pairs equally gives AUC .485 for
scatter-normalized shape, .735 for original shape ratio, .397
for original duration ratio and .426 for both raw distances.
These 19 comparisons reuse one missing call. Requiring a separate
duration scale too leaves the same call against only three 5727
calls, with both scaled AUCs at 2/3. Neither panel can test
transfer. Omitting the sole date removes all comparisons.

The [S01](../SOURCES.md#s01-dominica-dialogues) catalogue from Gero
and colleagues supplies labels, unit and type. Coverage depends
on which candidate is closest. These counts cannot measure
recognition of physically unfamiliar animals.

Run `python3 -IB experiments/id_newscatter.py ../inputs`.
