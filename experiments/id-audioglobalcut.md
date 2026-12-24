# Other galleries expand calibration coverage but do not establish transfer across names

The [planned](id-audioglobalcut-plan.md) test fails. Historical thresholds from different pairs cover **1,753 of 3,627 slots**, up from 224 for the identical pair. They represent only 21 query clips in 17 PCM components against 150 pairs. On all common eligible slots the maximum yields more hits and fewer outsider accepts than the gap, but ten more member errors. It loses six hits against the gap on February 7. That day has only two query clips.

| Panel | Rule | Correct | Wrong member | Member withheld | Outsider accepted | Outsider withheld |
|---|---|---:|---:|---:|---:|---:|
| All available | Forced |963|19|0|771|0|
| All available | Maximum |794|10|178|300|471|
| All available | Gap |583|0|399|366|405|
| Feb 3 | Maximum |784|10|153|300|436|
| Feb 3 | Gap |567|0|380|355|381|
| Feb 7 | Maximum |10|0|25|0|35|
| Feb 7 | Gap |16|0|19|11|24|
| Unmixed Feb 3 | Maximum |11|0|2|19|2|
| Unmixed Feb 3 | Gap |6|0|7|11|10|

February 1 and 2 have insufficient history (1,874 unavailable slots). The February 3 and 7 rows also give the respective results after omitting the other evaluation day. All 300 outsider errors of the maximum involve 16 clips on February 3. In the unmixed panel only 34 of 69 slots qualify, six clips on one day. The maximum falsely accepts 19 of 21 outsiders there.

## Reference reuse and name overlap

The primary calibration excludes every evaluation component in every role and takes the median of member medians across at least two prior query dates. No historical trial uses its own query date for enrollment. All contributing triples have rhythm 1+1+3 and five detections. Earlier dates can share history and clips can appear under many rosters.

- Allowing reference components to recur in calibration while still excluding the identical pair introduces overlap in all 1,753 eligible slots. It changes 37 maximum decisions and increases false outsider accepts from 300 to 315. Excluding only identical clip IDs still gives 311.
- Giving each historical pair a single median per date changes 48 maximum decisions and raises false accepts to 323. Reference multiplicity affects the operating point.
- On the 224 slots also eligible in audiocalibrate, the transferred maximum keeps 105 hits and ten wrong members with zero outsider accepts versus 12 previously. This selected subset misses every new outsider error.
- Excluding both roster names from history leaves only 32 eligible slots on one day. The additional diagnostic excluding the true query name leaves 16 member slots and **no outsider**. No unmixed slot survives either exclusion. These data cannot check rejection across wholly new names.

The evaluation cohort was selected retrospectively to include both member and outsider queries. Thresholds require prompt historical annotations. Results do not estimate operational prevalence or verify a caller. A separate gallery with additional disjoint names and dated member history is needed.

## Replay

[Code](id_audioglobalcut.py) · [Slot decisions](id-audioglobalcut-slots.csv) · [Support, errors and omissions](id-audioglobalcut-summary.csv) · [Matched contrasts](id-audioglobalcut-contrasts.csv). Digest checks cover audiocalibrate 009cc29e0, audiolink 10b8baa60, audioscreen d85428cce and audioindependence 6f8401570 inputs. The script verifies previous query scores and checks that no PCM component spans dates.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioglobalcut.py experiments ../inputs/id-audiolink-triples.csv ../inputs/id-audioscreen-clips.csv ../inputs/id-audioindependence-components.csv
```
