# Skipping four-peak overlaps reduced repetition but lost complete series

On the **15 additional clips**, diversity left all covered clips unchanged. Both guarded lists reached five of five possible series. The first suggestion already exhausted this ceiling. Unrestricted height had room to improve but stayed at seven of eight. Thus only one extra clip could test a positive gain on the two dates across both rules.

| Date in 2005 | Pool | Complete / possible, both lists | Offers, first → diverse | Incomplete | Repeated mark subsets |
|---|---|---:|---:|---:|---:|
| Jan 26, seven clips | Guard |5/5|35 → 34|30 → 29|5 → 2|
| Feb 17, eight clips | Guard |0/0|38 → 37|38 → 37|13 → 5|
| Jan 26 | Height |6/7|35 → 35|29 → 29|11 → 3|
| Feb 17 | Height |1/1|40 → 40|39 → 39|19 → 10|

The guard excludes three complete opportunities before review. Skipping 105 candidates leaves four of 75 slots unused versus two originally. Repeated positions drop from 234 to 203, repeated annotation subsets from 18 to seven, including three versus two empty repeats. The 15 clips represent 14 PCM components. The dates contributed to some later historical bounds on the original panel.

## Original 43 clips

| Pool | Complete / possible | Offers | Incomplete | Repeated mark subsets | Repeated positions |
|---|---:|---:|---:|---:|---:|
| Guard |12/16 → 10/16|214 → 206|202 → 196|87 → 61|691 → 599|
| Height |6/16 → 5/16|215 → 215|209 → 210|106 → 76|755 → 699|

The guarded list gained clips 183 and 282 on February 1 and 7. All four losses occurred on February 2. In [the ordered offers](id-audiorhythmunique-offers.csv), clips 201, 202, 204 and 207 had full solutions at ranks 5, 4, 3 and 4. Earlier retained ranks 3, 1, 1 and 1 already matched four of the five marks respectively. Each blocked the one-position correction. Removing that day descriptively leaves nine versus seven complete series favoring diversity. The direction depends on the date.

## Method and replay

[Plan](id-audiorhythmunique-plan.md) · [Code](id_audiorhythmunique.py) · [Clips](id-audiorhythmunique-clips.csv) · [Daily totals](id-audiorhythmunique-summary.csv). Each rule scans the same height-rank order of five-subsets from fifteen separated peaks, with or without historical duration and four interval limits. The diverse rule skips any tuple sharing four exact positions with any earlier retained tuple. Both stop at five offers or exhaustion. Only evaluation uses annotations within 88 samples. A repeat matches exactly the same annotation subset as an earlier offer in the clip. Review counts assume perfect retrospective recognition. Human performance and caller identity remain unknown.

Use local S01 and S07 with audiorhythmtransfer 5a6339e82, audiorhythmguard 120984b4a and audiorhythmlist 2ba22660a. Replay verifies historical pool sizes, ceilings and first match counts, original first positions and baseline list counts.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmunique.py ../inputs
```
