# Lag consistency recovers four more marks if series can swap

On 13 pairs, minimizing within-series absolute deviations from
the median pulse lag recovers **72/130 marks** allowing whole-series
swaps. Chronological tie-breaking recovers 68 and the exact uniform
expectation is 65.5. With series assigned to their original clips,
both deterministic rules recover **48/130**. The gain concerns
grouping. The two orientations remain tied on 11 pairs.

[Plan](id-audioguardpartition-plan.md) · [Pairs](id-audioguardpartition-pairs.csv) · [Days and omissions](id-audioguardpartition-summary.csv)

| Rule | Marks allowing swaps | Complete series | Complete pairs | Marks assigned | Assigned series | Assigned pairs |
|---|---:|---:|---:|---:|---:|---:|
| Chronological |68|5|1|48|3|0|
| Uniform partition |65.5|4.5|0.75|44|3|0.375|
| Median lag deviation |72|8|2|48|5|1|

The exact expectation weights each distinct unordered optimal
partition equally per pair and each available orientation equally
within partition. On the ten pairs with multiple partitions the
scores allowing swaps are 49, 46.5 and 53 respectively. All inputs
were available. The lag rule selects a unique unordered partition
for every pair. It changes five assignments. Resolving residual
orientation ties differently gives 18–72 assigned marks and zero
to two complete pairs. These choices leave swap scores unchanged.

| February 2005 | Pairs | Time | Uniform | Lag | Lag assigned |
|---|---:|---:|---:|---:|---:|
| 1 |3|23|22|25|25|
| 2 |1|7|7|7|7|
| 3 |7|21|20.5|21|16|
| 7 |2|17|16|19|0|

Only 174/185 and 276/282 improve on chronological selection,
each by two marks. The first is now complete. The second matches
nine of ten. Both February 7 pairs require reversing series to
recover any assigned marks. The four duplicate pairs involving
237–240 still recover only eight marks in total allowing swaps.

The planned swap criterion holds after each date omission, with
two to four more marks than time, 3.5 to 6 more than uniform and
no loss of complete pairs. A post-score check finds that every
lag grouping reaches the one-to-one matching ceiling ignoring
partitions for its fixed ten centers. The centers were already
chosen by the interval and rank rule. Other centers can cover
up to 78 marks in audioguarddual. This selected sample and the
known prior outcomes preclude independent validation. A further
check needs pairs selected without conditioning on identical
blind windows. There is no physical caller attribution here.

## Replay

[Code](id_audioguardpartition.py) reproduces audioguardassign
92351bd77 with two searches for optimal partitions and verifies
single-pulse lags independently by direct dot products. Use the included tables from audioguarddual fc5950989, audioguardduplicate f278ebda7
and audiopeakcut e169736df. Credit to the Dominica Sperm Whale
Project via Paradise et al. [S07](../SOURCES.md#s07-wham-clips)
and Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardpartition.py ../inputs
```
