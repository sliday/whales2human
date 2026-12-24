# Disjoint height selection recovers zero complete ordered pairs

The [planned](id-audioguardassign-plan.md) recovery test fails.
The interval guard selects 48/130 marks in their assigned series
against 36/130 under independent selection. Both yield **0/13**
complete ordered pairs. Allowing a whole-series swap recovers one
pair, 277/283, with the guard. Other equally optimal partitions
lose that recovery.

## Selection before mark matching

[Pair outcomes](id-audioguardassign-pairs.csv) · [Day and tie counts](id-audioguardassign-summary.csv)

All methods returned two sets on all 13 pairs. Entries before and
after the slash use the original assignment and the better of the
two whole-series permutations respectively. The last column ignores
series and matches distinct selected centers one-to-one to all targets.

| Rule | Marks of 130 | Full series of 26 | Both of 13 | Distinct matches |
|---|---|---|---|---|
| Independent |33 / 33|0 / 0|0 / 0|32|
| Joint |38 / 46|0 / 0|0 / 0|69|
| Independent with guard |36 / 36|1 / 1|0 / 0|35|
| Joint with guard |48 / 68|3 / 5|0 / 1|72|

The independent baseline repeats five centers twice by construction.
It can credit the same center against both labels. The disjoint
selection always uses ten centers. The guard's joint matches by
February date were 23 / 23 on the 1st, 7 / 7 on the 2nd,
16 / 21 on the 3rd and 2 / 17 on the 7th. The four pairs involving
clips 237–240 recovered 0, 1, 1 and 1 marks in their assigned series.
These pairs were selected because the two independent searches
had already duplicated the full input.

## The selected centers are stable under ties, their grouping varies

Every joint optimum for a given pair and method uses the same ten
centers. All 13 unguarded pairs and 12 guarded pairs have multiple
optimal assignments. Even ignoring series order, 13 and 10 respectively
have different optimal partitions. Under the guard, total assigned
matches range from 16 to 72 over tie choices. Either assignment
allows 59 to 72. Complete pairs range from zero to two in both
readings. These extremes use known marks and are sensitivity bounds.

The earlier audioguarddual oracle could recover 174/185, 276/282
and 277/283. At minimum guarded rank cost, 174/185 has all ten
centers but groups them incorrectly under the frozen time tie rule.
276/282 has only nine matching centers. For 277/283 the rule gives
zero assigned matches while swapping gives ten. A future test would
need a partition criterion fixed separately from center selection.
These counts cannot establish physical sources or catalogue accuracy.

## Replay

[Code](id_audioguardassign.py) checks raw alignment, candidate counts
and each feasible pair count against audioguarddual fc5950989.
Independent rank enumeration verifies the complete set of optima
from bit-mask search. Use the included tables from audioguardduplicate f278ebda7
and audiopeakcut e169736df. Credit to the Dominica Sperm Whale Project
via Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and Sharma
et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardassign.py ../inputs
```
