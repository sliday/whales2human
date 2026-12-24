# Does adding tempo improve relative timing?

**No gain.** For [#2114](https://github.com/DenisSergeevitch/whales2human/pull/2114),
adding average interval duration to relative gaps left balanced accuracy
at 56.25% on 61 later clips. The combined rule recovered 0/23 and
3/12 of label 5560 on 3 and 17 February, alongside 22/22 and 4/4
of 5561. Either date alone gives zero gain. A separate calculation
projecting standardized vectors onto the centroid difference reproduced
all [61 primary votes](id-pairtiming-votes.csv).

| Panel | Train | Test | Gaps | Gaps + tempo | Tempo | Type only |
|---|---:|---:|---:|---:|---:|---:|
| All |41|61|56.25%|56.25%|73.32%|67.91%|
| No shared audio |20|27|56.82%|56.82%|67.80%|70.51%|
| 1+1+3 |17|33|55.77%|55.77%|53.85%|50.00%|
| Both restrictions |8|15|50.00%|50.00%|50.00%|50.00%|

The tempo-only comparator scored 71.64% and 75.00% on the full
dates. Its weaker within-type result is compatible with repertoire
differences. Only one clean 5561 example of 1+1+3 remained on 17
February. The type comparator requires supplied catalogue annotations.

[Plan](id-pairtiming-plan.md) · [Counts by label and day](id-pairtiming.txt).
Fit centroids and pooled population variances on 23 January 2005
separately for each panel. Use equal label then equal day weights.
Unlike [#1414](id-pair.md) and [#1544](id-cepstrum.md), this comparison
holds enrollment fixed and tests absolute tempo with nearest centroids.
Same dates and reused labels, with no independent caller confirmation.

Use [#1754](id-pooledlag.md#replay) profiles and the derived frame counts.
Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), Paradise
et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0. Duration
uses the [crop convention](s07-join-audit/common.py) and may inherit
annotation error. The optional argument rebuilds frame counts from WAVs
1–362. Both runs write votes and the same counts, standard library only.

~~~sh
python3 -IB experiments/id_pairtiming.py | cmp - experiments/id-pairtiming.txt
python3 -IB experiments/id_pairtiming.py ../inputs | cmp - experiments/id-pairtiming.txt
~~~
