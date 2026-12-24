# Fractional lags retain at least 16 of 20 extra hits under single substitutions

No single alternative produced a broad fractional error. The integer rule produced ten outsider errors under one alternative. Of 81 alternative center sets on 64 clips, only 35 on 27 clips occur in broad calibration or evaluation. All 35 change fractional lag, ten change integer lag. These are sensitivity scenarios with different amounts of reuse, so their frequencies do not estimate error probabilities.

| Panel and lag | Hits across substitutions | Errors | Issues | Substitutions with any errors | With newly erroneous slots |
|---|---:|---:|---:|---:|---:|
| Broad native |513–627|0–10|513–637|1/35|1/35|
| Broad refined |535–627|0|535–627|0/35|0/35|
| Unmixed native |11|4–7|15–18|14/14|1/14|
| Unmixed refined |13|3–6|16–19|14/14|1/14|

The denominators include every in-panel substitution. Across all 81, broad errors occur once for native and never for refined. Both unmixed methods have errors in all 81. No member name errors occur. The 14 unmixed substitutions involve 11 clips.

## Matched changes

Refinement yields more hits in 34 of 35 broad substitutions. The exception changes February 1 clip 170. Native gives 627 hits and ten outsider errors on February 3 queries 244 and 245. Refinement gives 620 hits without errors. Both methods have their smallest hit counts after substituting 235 or 236. On the unmixed panel, a change to 235 removes two errors and a change to 243 adds one for both methods. All unmixed slots occur on February 3.

Of the original 20 additional broad hits, 16–20 remain correct in any one scenario and 14–20 still exceed native on the identical slots. The intersection across all tests contains 14 retained hits and nine consistently additional hits. The only substitutions losing any of the twenty change clips 31, 69, 178 or 244. The largest loss is four after changing 178.

All 12 extra hits on February 7 query 283 remain correct throughout. Changing reference 28 lets native catch up on three. Clip 283 itself has only one optimal set. These are repeated comparisons on one crop. Both extra unmixed hits on 216 remain additional under every single substitution.

## Reproduction and limits

[Plan](id-audioguardfineties-plan.md) · [Code](id_audioguardfineties.py) · [Lags](id-audioguardfineties-lags.csv) · [Counts by date and alternative](id-audioguardfineties-single.csv) · [Errors](id-audioguardfineties-errors.csv) · [Original additional slots](id-audioguardfineties-gains.csv).

Each alternative replaces one clip consistently in all historical and current roles. Use the original three-point interpolation and separately recompute historical thresholds under the frozen date and component exclusions. The script verifies every native count against audioguardrecal feb924400 and both baseline decisions against audioguardfine e3b75bcae. Other local inputs are [markambiguity b5058e110](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) (save in `../inputs/`), audiopeakcut e169736df, audiolink 10b8baa60, audioscreen d85428cce and audioindependence metadata. Set rows are one-based excluding the header. Gain columns compare both rules and repeat on the two method rows. This experiment evaluates single substitutions only and cannot bound joint changes or establish source identity.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardfineties.py ../inputs
```
