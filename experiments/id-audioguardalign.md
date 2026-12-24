# Aligning marked centers leaves five exact shared peaks and every roster decision unchanged

Among 13 pairs with identical five-window blind searches, the 130 marked positions yield **125 distinct sample centers on the shared clocks**. Aligning each mark to the strongest nearby absolute filtered peak moves 124 positions within ±88 samples and 123 within ±44. Both alignments preserve five exact coincidences and two partial intersections. No pair shares all five marked windows. Separate sample centers cannot establish separate physical emissions.

| Pair | Exact coincidences | Partial intersections | Distinct centers | x39 in samples, ±88 |
|---|---:|---:|---:|---|
|197 / 208|1|0|9|148 / 140|
|237 / 256|0|2|10|150 / 148|
|238 / 257|2|0|8|150 / 148|
|239 / 258|1|0|9|150 / 148|
|240 / 259|1|0|9|150 / 148|
|Eight other pairs combined|0|0|80|See [pair table](id-audioguardalign-pairs.csv)|

Clip 208 changed from lag 139 to 140 only at ±88. Clip 282 changed from 144 to 149 at both widths. The other 24 duplicate-panel lags stayed fixed. All five cuts per clip were measurable, with no within-clip intersections. For 237 / 256 the closest centers moved from 229 samples apart to 153 at ±88 and 233 at ±44. Both intersecting pairs remain unequal. The marked control reuses some exact measurements and shared recordings. Stability under these shifts cannot establish independence.

## Fixed February 1 references and February 3 queries

All 20 earlier references and all six focal queries preserve their native x39 lag after identical processing on each side. Across the same 348 slots, **245 hits, zero errors and 103 refusals** persist at both widths. No issued name changes and no refusal changes. Queries 237–240 retain 62, 62, 62 and 59 hits and confirm 5560 with at least two winning components each. All 52 and 19 slots for 256 and 257 respectively remain refusals. The result is conditional on marked times, a fixed roster and reused clips. It cannot validate caller identity or generalize across dates.

## Replay

[Plan](id-audioguardalign-plan.md) · [Code](id_audioguardalign.py) · [Centers and lags](id-audioguardalign-clips.csv) · [Decisions](id-audioguardalign-decisions.csv) · [Totals](id-audioguardalign-summary.csv). Width zero uses #2144 anchors. Replay verifies baseline counts against #2144, common PCM directly, native lags against pooledlag and original marked offers against audioguardreject 0d75c01c7. A partial intersection requires a center difference of 1–440 samples. The inclusive negative-distance cutoff from audiopeakcut e169736df stays fixed and ties abstain. Duplicate pairs come from audioguardduplicate f278ebda7.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardalign.py ../inputs
```
