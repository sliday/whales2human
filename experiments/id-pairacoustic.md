# The weaker pulse view did not improve adult separation

[T-2114](https://github.com/DenisSergeevitch/whales2human/pull/2114) · [Plan](id-pairacoustic-plan.md) · [Counts](id-pairacoustic-results.txt) · [Votes](id-pairacoustic-votes.csv)

On 61 later clips, replacing mean similarity by the weaker of
autocorrelation and cepstral similarities gave 36 correct versus 37.
Both scored 16/23 for 5560 and 12/22 for 5561 on February 3. On February
17 both scored 4/4 for 5561, while the minimum scored 4/12 for 5560
against 5/12. The proposed five-point gain failed.

| Reference and test filter | Train / test | Mean | Minimum | Lag plus both |
|---|---:|---:|---:|---:|
| All |41 / 61|66.44%|64.36%|76.14%|
| No shared audio flagged |20 / 27|61.26%|67.32%|75.43%|
| 1+1+3 |17 / 33|87.66%|83.49%|91.83%|
| Both filters |8 / 15|80.00%|75.00%|90.00%|

Accuracy weights names equally within dates, then dates equally.
Removing shared audio reversed the contrast but narrowing to 1+1+3
removed the gain. Only one 5561 clip remained on February 17 with
both filters. The lag comparison is exploratory and the same two
dates recur. Recording conditions and acoustic evidence used in
cataloguing could explain agreement. No unknown callers were tested.

From repository root run the following with Python 3.11 or later.
It uses only the standard library and the [#1754 derived features](id-pooledlag.md#replay)
from Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips).

~~~sh
python3 -IB experiments/id_pairacoustic.py > ../acoustic.txt
cmp ../acoustic.txt experiments/id-pairacoustic-results.txt
git diff --exit-code -- experiments/id-pairacoustic-votes.csv
~~~
