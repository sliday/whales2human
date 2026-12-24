# Removing cross-label window intersections changes no retained assignment

Five of the 33 strict audioassignment clips contain seven affected click windows. Five coincide exactly with another label's window. Two on clip 237 overlap clip 256 at separations of 286 and 229 samples. The audit checks all 231 labelled clips, including those outside the quartet panel. Of the 17 panel clips in mixed components, 12 have no detected cross-label window intersection.

| Screen | Quartets | Profile correct | Balanced profile | Original disjoint subset surviving |
|---|---:|---:|---:|---:|
| Unchanged |485|482|98.72%|4|
| Drop exact-hit clips |262|259|97.62%|2|
| Remove exact marks |472|469|98.48%|3|
| Drop any intersecting clip |210|207|96.67%|1|
| Remove all intersecting marks |378|375|98.15%|2|
| Exclude every mixed component |0|—|—|0|

Every row with support has identical profile decisions before and after recomputation on its own clips. Level always ties at 50%. Differences between rows arise from coverage. With the broad mask, clips 237 and 238 retain only three marks and are withheld. Of the 378 remaining quartets, 168 actually change inputs, all with February 3 queries. All 168 remain correct. Requiring equal remaining counts reduces this comparison to the 210 untouched quartets. Dropping February 3 or 7 yields 100% or 96.30%. Dropping 5560, 5561 or 5727 yields 100%, 100% or 88.89%. Removing January 23 leaves nothing.

## Attribution remains unresolved

All 210 untouched quartets still contain a competing annotation in a shared recording component. On 25 of them a single substitution of another label's nonintersecting profile from the same component can reverse the assignment, all on February 3. Averaging the per-quartet worst and best credits separately gives **86.83–96.67%**. These limits apply only to the [planned](id-audiotagbias-plan.md) one-slot perturbation. Choices can conflict across reused clips, change the type or duration and violate the original matching criteria. The interval cannot bound biological identification accuracy. Multiple marks or annotations could be wrong together.

The evidence disfavors a mechanical explanation based solely on shared measured windows for the retained cases. It cannot settle how annotators selected a voice, whether unmarked sounds contaminate those windows, or who produced a signal. A future check needs recordings with independent attribution and multiple reference dates.

## Replay

[Code](id_audiotagbias.py) · [Clips and alternatives](id-audiotagbias-clips.csv) · [Matched decisions](id-audiotagbias-decisions.csv) · [Sensitivity](id-audiotagbias-swaps.csv) · [Omissions](id-audiotagbias-summary.csv). Lines refer to the audioassignment 3aefaff64 quartet CSV, including header line 1. The script checks PCM digests, independently rebuilds cross-label intersection pairs against #2144, and verifies all original profile and level decisions using the audioindependence components. Scores average within component quartet, name pair and date pair. The fixed disjoint subset weights quartets equally.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiotagbias.py ../inputs experiments/id-audioassignment-quartets.csv
```
