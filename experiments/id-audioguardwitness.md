# A consistent alignment choice admits a false offer on clip 216

**Zero broad errors is not guaranteed.** On February 3 query 216 has catalogue label 5561. Against February 1 references 172 and 185 the original marked rule abstains. One consistent assignment across all roles permits distance 0.833311798 samples. Reference 172 lies 0.830274742 samples away and wins as 5560. The other distance is 5.284340671. This is a false outsider issue.

| Historical date | Triples | Original daily median | Witness daily median |
|---|---:|---:|---:|
| Feb 1 |141|0.533192|0.548267|
| Feb 2 |442|0.965999|1.118356|
| Across dates |583|0.749596|0.833312|

Use [these one-based center-set rows](id-audioguardwitness-witness.csv) in [markambiguity b5058e110](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) (save in `../inputs/`), excluding the header, and the original choice everywhere else. Ten clips change, including reference 172. Query 216 and reference 185 stay fixed. This example does not minimize the number of changes. Direct scalar replay recomputes [daily medians](id-audioguardwitness-medians.csv) and [the decision](id-audioguardwitness-decision.csv).

## Remaining uncertainty

The [search](id-audioguardwitness-search.csv) expanded 301 nodes of 2,048 allowed. All 15 unresolved slots involving 283 are excluded by consistent historical choices. For each partial assignment, every calibration triple takes its maximum distance over still-free clips. Monotonicity passes these upper bounds through both medians. A branch is impossible when its bound falls strictly below the smallest distance yielding an incorrect winner under any test assignment.

Following the [plan](id-audioguardwitness-plan.md), search stopped at the first witness. One slot remains unresolved, 216 against 172 and 196. [Replaying the same assignment](id-audioguardwitness-replay.csv) gives a limit of 0.826531693 there and correctly abstains. Together with audioguardfinebound 1f8b79605 this leaves at most two broad errors and one demonstrated error. These are sensitivity results for tied choices on reused clips. They establish neither error probabilities nor physical identity.

[Code](id_audioguardwitness.py) uses the frozen fractional lags in audioguardfineties abdae3c5f, audioguardfine e3b75bcae, audiopeakcut e169736df, audiolink 10b8baa60, audioscreen d85428cce and local audioindependence metadata.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardwitness.py ../inputs
```
