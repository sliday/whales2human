# No two-clip substitution causes a broad error, but 17 slots remain unresolved

All **3,223 pairs of alternative center sets on distinct clips** preserve zero broad errors after recalibration. Hits range from 458 to 640 against the original 615. This search includes changes outside the active panel, which have no effect. It cannot certify zero errors for arbitrary joint assignments.

The [planned outer bounds](id-audioguardfinebound-plan.md) leave only two query clips with any unexcluded errors. On February 3 query 216 could receive an outsider offer against 172 paired with 185 or 196. On February 7 query 283 accounts for the remaining 15 unresolved slots, three wrong member names and twelve outsider issues. No broad error is mandatory.

| Panel | Slots | Guaranteed hits | Hits not excluded | Guaranteed errors | Errors not excluded | Guaranteed holds |
|---|---:|---:|---:|---:|---:|---:|
| Broad |1753|379|691|0|17|1048|
| Feb 3 |1683|364|663|0|2|1018|
| Feb 7 |70|15|28|0|15|30|
| Only 283 |35|12|19|0|15|4|
| Unmixed |34|13|13|3|7|14|

All twelve original additional fractional hits on 283 are guaranteed. They pair clips 18, 19 or 24 with 28–31. This guarantees the fractional result on those slots, without asserting a gain over every integer alternative. The three mandatory unmixed errors use the same reference pair 201 / 204 for queries 241, 243 and 244.

## Why these are outer bounds

For each historical triple enumerate all lag combinations from audioguardfineties abdae3c5f. The median is monotone in each input. Passing lower and upper nearest distances separately through the within-day and across-day medians brackets the true cutoff. At each evaluation lag combination the nearest name stays fixed as the allowed distance increases. Checking both endpoints therefore covers every outcome. The same historical clip can require incompatible choices across triples. Upper counts need not be attainable individually or together. Columns cannot be summed.

Replay verifies the baseline against audioguardfine e3b75bcae, every single substitution against audioguardfineties and containment of all trial distances, cutoffs and decisions. For pairs it uses the same alternative throughout each clip's roles. Equivalent scenarios outside active roles share calculations. The [error log](id-audioguardfinebound-errors.csv) records actual errors for distinct active substitutions, all unmixed. No paired search was run on unmixed. No biological identity claim follows.

[Code](id_audioguardfinebound.py) · [Totals](id-audioguardfinebound-bounds.csv) · [Broad slots](id-audioguardfinebound-duration-slots.csv) · [Unmixed slots](id-audioguardfinebound-unmixed-slots.csv) · [Consistent scenarios](id-audioguardfinebound-scenarios.csv). Zero in the options column denotes refusal. Other local inputs are audiopeakcut e169736df, audiolink 10b8baa60, audioscreen d85428cce and audioindependence metadata.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardfinebound.py ../inputs
```
