# Five guarded suggestions cover 12 of 43 clips at a cost of 202 incomplete sets

The frozen interval guard beats unrestricted height at all three review budgets. **Extending the guard from one to five suggestions adds five complete series for 166 extra incomplete sets.** Only 12/214 suggestions (5.6%) match all five annotations. The [plan](id-audiorhythmlist-plan.md) evaluates coverage assuming perfect retrospective recognition. Human selection accuracy and review time remain unknown.

| Maximum per clip | Rule | Offered | Complete | Incomplete | Repeated mark subsets | Of which empty |
|---:|---|---:|---:|---:|---:|---:|
|1|Height|43|4|39|0|0|
|1|Guard|43|7|36|0|0|
|3|Height|129|5|124|48|20|
|3|Guard|129|9|120|48|20|
|5|Height|215|6|209|106|43|
|5|Guard|214|12|202|87|37|

Only 16 queries have all five marks within 88 samples of the fifteen candidates. Both pools retain those 16 unique solutions among 129,129 and 1,676 subsets respectively. At five suggestions the guard leaves one slot unused. Three guarded offers and two unrestricted offers lack full pulse windows for downstream features. All five are incomplete and counted in workload.

The 214 guarded tuples are distinct within each clip, yet 87 repeat an earlier annotation subset on that clip. Of 1,070 proposed peak positions, 691 reuse a position already offered on the same query. Annotation overlap is visible only during evaluation and never filters the lists.

| February 2005 | Clips | Possible | Height complete / false at five | Guard complete / false at five |
|---|---:|---:|---:|---:|
|1|9|3|1 / 44|2 / 42|
|2|9|5|2 / 43|5 / 40|
|3|19|2|2 / 93|2 / 93|
|7|5|5|1 / 24|2 / 23|
|18|1|1|0 / 5|1 / 4|

February 2 supplies half the gain. February 3 has only two possible solutions despite 19 clips. Among the 12 unmixed queries the guard covers 3, 4 and 4 of four possible solutions with 9, 32 and 56 incomplete offers. Height covers 2, 3 and 3 with 10, 33 and 57 incomplete offers. Moving from three to five adds 24 incomplete offers and no new complete set in this subset.

## Replay

[Code](id_audiorhythmlist.py) · [Ordered offers](id-audiorhythmlist-offers.csv) · [Clip counts](id-audiorhythmlist-clips.csv) · [Daily and pooled results](id-audiorhythmlist-summary.csv). The replay checks local S07 and sibling outputs from audioblindpulse 55cb16dfe and audiorhythmguard 120984b4a. It reproduces both original first choices, pool sizes, mark ceilings and complete ranks. The same 15 separated peaks are ordered in five-subsets by summed height ranks, breaking ties by chronological sample tuple. The guard keeps only earlier S01 duration and four interval ranges for 1+1+3. Neither list stops on a match. The known rhythm, count and crop restrict applicability. Annotation mismatches cannot establish a false caller.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmlist.py ../inputs ../inputs experiments
```
