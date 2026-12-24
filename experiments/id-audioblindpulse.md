# Five strong peaks retain some matching performance but seldom recover the annotated train

The [planned](id-audioblindpulse-plan.md) whole-clip search recovers **85 of 215 query marks** within 88 samples, with complete recovery on four of 43 query clips. Of the 130 unmatched picks, 24 coincide with another clip's mark on the shared clock and 106 have no such link. No missing or constant cuts force abstention. The absence of refusals does not imply a valid five-click set.

| Search applied to | Screened lag | Screened profile | Unmixed lag | Unmixed profile |
|---|---:|---:|---:|---:|
| Original marks |92.84%|90.67%|86.33%|99.29%|
| Query only |85.17%|85.54%|100%|98.57%|
| Both earlier examples only |83.39%|82.05%|92.29%|94.96%|
| All three clips |73.36%|76.53%|97.82%|84.96%|

Scores average the frozen 2,656 screened or 109 unmixed comparisons using audiolink weights. Only 12 distinct queries contribute to the unmixed result. They recover 28 of 60 marks with two complete sets. The perfect query-only lag result therefore cannot validate the peak locations. Even on the larger panel only one triple recovers all 15 marks when searching all roles.

## Timing versus selection

Moving only recovered query marks while keeping missing originals yields 93.93% lag and 90.82% profile. Replacing the remaining marks with the actual selections lowers these by 8.76 and 5.28 percentage points. For profile, the timing step loses one and gains five raw credits, then the selection step loses 156 and gains 61. Searching all roles yields timing-only scores of 93.97% and 90.72%. The residual includes interaction with the composition change. Timing for absent marks is unobserved.

Earlier clips recover 165/375 marks with 11/75 complete sets. Across 81 unique files in either role, 27 selected cuts and 16 original cuts contain a saturation value. No cuts were removed. The detector was given the whole pre-cut file, a fixed count of five and later a forced choice between supplied candidates. Timing and label-based matching determined panel eligibility before this audit. Co-occurring clicks, recording conditions and label selection can all preserve apparent discrimination. Unknown peaks may be signals. This cannot identify the physical source.

| February 2005 | Query marks recovered | Query search lag / profile | All roles lag / profile |
|---|---:|---:|---:|
| 1 |22/45|71.54 / 92.96%|69.65 / 82.42%|
| 2 |19/45|96.75 / 76.62%|67.39 / 60.39%|
| 3 |26/95|97.13 / 88.36%|85.44 / 82.08%|
| 7 |14/25|60.42 / 71.02%|55.94 / 57.76%|
| 18 |4/5|100 / 98.73%|88.40 / 100%|

A useful next check would exclude selected peaks linked to other annotated trains while holding coverage fixed. The original catalogue assignments do not independently validate the detector.

## Replay

[Code](id_audioblindpulse.py) · [Clip audit](id-audioblindpulse-clips.csv) · [Coverage](id-audioblindpulse-coverage.csv) · [Trials](id-audioblindpulse-trials.csv) · [Scores, losses and gains](id-audioblindpulse-summary.csv). Inputs from audiolink 10b8baa60, audioscreen d85428cce and audioindependence 6f8401570. The replay verifies PCM digests, original peak samples, all original profile bins to 1e−12 and baseline profile credits. Complete and incomplete rows have separate denominators. An empty subset has no score row.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioblindpulse.py ../inputs experiments/id-audiolink-triples.csv experiments/id-audioscreen-clips.csv ../inputs/id-audioindependence-components.csv
```
