# Shuffling lag locations changes grouping scores on six of 13 pairs

The guarded lag partition recovers **72/130 marks** allowing
whole-series swaps, against 66.16 expected under within-pair lag
permutations. With original crop assignments it recovers **48/130**
against 48.96. This exploratory result concerns grouping on
previously inspected clips. It gives no reliable way to assign
the two groups to the original recordings.

[Plan](id-audioguardnull-plan.md) · [Exact weights](id-audioguardnull-weights.csv) · [Scores and omissions](id-audioguardnull-summary.csv)

| Score | Observed | Time | Uniform partition | Lag permutation | Inclusive upper tail |
|---|---:|---:|---:|---:|---:|
| Marks allowing swap |72|68|65.5|66.161|0.00809|
| Full series allowing swap |8|5|4.5|4.399|0.01792|
| Both allowing swap |2|1|0.75|0.603|0.06318|
| Assigned marks |48|48|44|48.955|0.65231|
| Assigned full series |5|3|3|3.135|0.11672|
| Both assigned |1|0|0.375|0.135|0.13492|

Every pair keeps the ten selected centers and the original
minimum-rank assignment constraints. We enumerate all 3,628,800
indexed lag permutations per pair, including repeated values.
Reversing the orientation preserves cost, so the first ordered
representative of each unordered partition suffices. Chronological
tie resolution makes partition weights uneven. For 174/185 the
two partitions tie on 73% of permutations. The partition giving
ten matches wins only 17/126 of permutations, compared with 1/2
under uniform selection. The former uniform baseline also averaged
orientations whereas this replay preserves chronological orientation.

## Sensitivity

| February date | Pairs | Swap marks / null mean | Assigned marks / null mean | Swap tail omitting date |
|---|---:|---:|---:|---:|
| 1 |3|25 / 22.36|25 / 21.50|0.12187|
| 2 |1|7 / 7|7 / 7|0.00809|
| 3 |7|21 / 20.79|16 / 16.21|0.01020|
| 7 |2|19 / 16.01|0 / 4.25|0.05271|

Ten pairs allow multiple unordered partitions. Only six change
swap marks under the null. The observed score reaches the maximum
on every pair. The advantage over both expectations survives each
date omission. The tail changes substantially without February 1
or 7. February 3 contributes one informative pair, 237/256.

Exact convolution assumes independent randomization across pairs.
Peak strength, temporal position, propagation and shared recording
conditions can structure the lags. Swapping them breaks that
structure. The dates and errors were already examined and these
pairs were selected for duplicated signal. Tail areas describe
this specific perturbation, without calibrated biological inference.
New dates with independently selected pairs would be needed to
test transfer.

## Reproduce

[Code](id_audioguardnull.py) verifies every prior pair result and
cross-checks the primary tail by multiplying the masses at the
individual maxima. Use the included tables from audioguardpartition b80deac60,
audioguardassign 92351bd77, audioguarddual fc5950989,
audioguardduplicate f278ebda7 and audiopeakcut e169736df.
Credit to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardnull.py ../inputs
```
