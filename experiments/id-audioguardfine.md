# Fractional lags add 20 broad hits but select the same slots at equal volume

With separate historical calibration the parabolic correction retains all 595 native broad hits and adds **20 hits on four additional queries** without errors. At the native quota the two methods select exactly the same 595 slots. The [planned](id-audioguardfine-plan.md) strict improvement across both panels fails.

| Historical calibration | Issued / eligible | Queries issued / eligible | Hits | Wrong member | False outsider | Refusals |
|---|---:|---:|---:|---:|---:|---:|
| Broad native |595/1753|14/21|595|0|0|1158|
| Broad refined |615/1753|18/21|615|0|0|1138|
| Broad reverse |636/1753|17/21|610|5|21|1117|
| Unmixed native |17/34|5/6|11|0|6|17|
| Unmixed refined |18/34|5/6|13|0|5|16|
| Unmixed reverse |19/34|5/6|11|2|6|15|

February 3 supplies eight extra broad hits on clips 210 (one), 244 (five) and 245 (two). On February 7 clip 283 supplies twelve of the twenty gains. Only two queries are available that day. Both fractional variants remove all 28 broad and two unmixed nearest-distance ties. Reverse produces 18 broad errors on February 3 and eight on February 7 across four clips.

| Offline matched volume | Native hits / errors | Refined hits / errors | Reverse hits / errors |
|---|---:|---:|---:|
| Broad Feb 3 |592 / 0|592 / 0|588 / 4|
| Broad Feb 7 |3 / 0|3 / 0|3 / 0|
| Unmixed Feb 3 |11 / 6|12 / 5|11 / 6|

Matching volume within each date and reference pair leaves 14 broad queries and five unmixed queries with issues for every method. No quota needed reduction. Refinement replaces one unmixed outsider error on 244 with one hit on 216. The five remaining errors involve 235 twice and 241, 243 and 244 once each. The quota uses the complete batch. It cannot be used as evidence of prospective rejection performance.

## Method and replay

[Code](id_audioguardfine.py) · [Lags](id-audioguardfine-lags.csv) · [Slot decisions](id-audioguardfine-slots.csv) · [Counts and dates](id-audioguardfine-summary.csv). Compute native peaks from #2144 marked windows, averaging absolute normalized autocorrelations first. Apply the three-point parabolic correction or its negative at the same integer peak. Recompute the nearest-distance cutoff separately as the median of strictly earlier daily medians after excluding both reference components. At least two dates are required. Verify every native lag, available history, cutoff and decision against audiopeakcut e169736df. The duration panel is broad. Slot outcome describes the candidate before rejection. Accept and offline give the two selection weights.

Replay uses local S07, audiolink 10b8baa60, audioscreen d85428cce and audioindependence metadata. This comparison fixes the original marked centers. Reused clips, detector-based timing and dependence on four extra queries limit transfer. No inference about physical source or calibration under alternate marks follows.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardfine.py ../inputs
```
