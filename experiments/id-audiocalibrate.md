# Two intervening member dates calibrate only 12 query clips

The [planned](id-audiocalibrate-plan.md) practical comparison fails. Maximum similarity accepts fewer outsiders than the gap, but makes nine extra wrong member assignments and loses ten hits on February 7. **All 12 false outsider accepts by the maximum rule involve clip 283**, offered against different pairs. There is no eligible calibration in the unmixed panel.

## Availability before decisions

Collapsing the 7,340 audioabsent comparisons gives 3,627 distinct query and reference-pair slots. Of these, 1,841 have no intervening member date and 1,562 have one. This leaves 224 eligible slots (6.18%) across 40 pairs, 12 query clips and two dates. The other 3,403 are unavailable, including 1,630 member and 1,773 outsider slots. None are counted as refusals. February 1 and 2 have no usable thresholds. In the separate unmixed check, 43 of 69 slots lack an intervening date and 26 have one. All 69 are unavailable and unscored.

Each eligible query gets a single decision per exact pair. The two thresholds are medians over prior member clips from that pair, pooling both represented names and including wrong winners. On February 3 every median uses February 1 and 2. On February 7 every median includes February 2 and 3, with February 1 also present in 38 slots. Historical clips and reference pairs recur. Two query days can be represented simultaneously without reusing reference or query components, but calibration history can overlap.

| Eligible slots | Rule | Correct member | Wrong member | Member refused | Outsider accepted | Outsider refused |
|---|---|---:|---:|---:|---:|---:|
| All 224 | Forced |129|12|0|83|0|
| All 224 | Maximum |105|10|26|12|71|
| All 224 | Gap |79|1|61|70|13|
| Feb 3, 154 | Maximum |93|10|3|0|48|
| Feb 3, 154 | Gap |57|1|48|44|4|
| Feb 7, 70 | Maximum |12|0|23|12|23|
| Feb 7, 70 | Gap |22|0|13|26|9|

Each date row also gives the result after omitting the other evaluation date. February 7 has just two query clips, one in each role. The retrospective audioabsent cohort requires both roles on the test day. Scores and thresholds use no companion query. The test assumes labels become available after each historical date and cannot estimate real outsider prevalence or verify a caller. More independently observed intermediate dates with unmixed members are needed.

## Replay

[Code](id_audiocalibrate.py) · [Slot availability](id-audiocalibrate-availability.csv) · [Support by day](id-audiocalibrate-support.csv) · [One decision per eligible slot](id-audiocalibrate-decisions.csv) · [Counts and omissions](id-audiocalibrate-summary.csv). The replay checks pinned inputs and original audioabsent maximum and gap differences to 1e−12 on the scored panel.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiocalibrate.py experiments/id-audioabsent-comparisons.csv ../inputs/id-audiolink-triples.csv ../inputs/id-audioscreen-clips.csv ../inputs/id-audioindependence-components.csv
```
