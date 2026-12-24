# The January gain disappears under alternative lag ties

The [retrospective transfer test](id-audioguardearly-plan.md)
fails its robustness criterion. On the five January 23 pairs,
median lag dispersion recovers **12/50 marks** allowing whole-series
swaps versus ten with the chronological rule and 76/7 (10.86)
under uniform partitioning. Equally good lag partitions can recover
only ten. No pair can recover both full series even from the entire
15-candidate pools.

[Pair audit](id-audioguardearly-pairs.csv) · [Results and omissions](id-audioguardearly-summary.csv)

| Sample | Rule | Swap marks | Assigned marks | Complete pairs with swaps | Assigned complete pairs |
|---|---|---:|---:|---:|---:|
| January 23 | Time |10|6|0|0|
| | Uniform |10.86|7|0|0|
| | Lag |12|7|0|0|
| Later 13 | Time |46|38|0|0|
| | Uniform |47.08|37.14|0.016|0.008|
| | Lag |59|36|2|1|

No timing ranges enter either search. The January check uses only
its own crops and supplied alignment for selection. The rule was
motivated by later results, so the earlier date cannot serve as a
prospective test. The uniform control weights unordered optimal
partitions equally and averages over their feasible orientations
for assigned scores.

## Support and sensitivity

Every pair has one optimal union of ten centers and no refusal.
January's fixed centers can cover only 15 marks even with perfect
grouping. The five chronological scores allowing swaps are 2, 2,
2, 1, 3 in ascending first-clip order. Lag gives 3, 3, 3, 1, 2.
The frozen tie rule stays ahead on every single-pair omission.
Pairs 18/26 and 19/27 still allow six and 21 unordered partitions.
This gives 10–13 swap matches and 3–13 assigned matches over
all remaining ties. Four pairs have orientation or partition ties.
No complete individual series is recovered by the chosen lag rule.

On the familiar later pairs the fixed centers can recover 69 marks
and two full pairs. Three full pairs are possible in the larger
pools. Four pairs retain unordered ties and eleven retain ordered
ties. Lag scores span 59–67 allowing swaps and 16–67 assigned.
February 7 contributes 19 swap matches and zero assigned matches.
The later gain cannot establish transfer to January or identify
the physical sources. A future test would need new dates with
sufficient marked centers among the blind peaks.

## Replay

[Code](id_audioguardearly.py) verifies the archived early pair
screen from audioguardceiling 9250c4b78, later free counts from
audioguarddual fc5950989 and chronological choices from
audioguardassign 92351bd77. Pair membership is supplied. The
code checks direct PCM overlaps, independently enumerates rank
optima and verifies individual lags by dot products. Credit to the
Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardearly.py ../inputs
```
