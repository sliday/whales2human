# The initial window retains the stereo match

On the 459 matched pairs, the first 220 samples gave **91.98%** correct retrieval and the next 220 gave **84.87%**. The late profile barely exceeded late level (84.47%). Dropping each episode in turn moved this advantage from −0.79 to +2.85 percentage points, negative in five of eight omissions. The [planned](id-audiotail-plan.md) robustness criterion fails.

| Panel | Pairs | Directions | Initial profile / level | Late profile / level | Union profile / level | Late share |
|---|---:|---:|---:|---:|---:|---:|
| All |459|3672|91.98 / 84.06|84.87 / 84.47|90.82 / 84.78|41.29%|
| Level restricted |180|1132|88.25 / 73.51|80.04 / 74.00|90.56 / 74.04|39.88%|
| No component reuse |53|424|90.80 / 82.51|82.75 / 84.09|90.29 / 82.52|40.01%|
| Both restrictions |27|184|89.01 / 72.50|74.58 / 76.12|88.85 / 73.36|31.43%|

Entries give percentages for the same two choices. The query and alternatives use different clicks and opposite channels. Each of eight local episodes counts equally after averaging directions within pairs and pairs within episodes. The level control keeps directions whose alternatives differ by at most 3 dB in each half and their union. It retains a late advantage on the repeated panel, which disappears on the smaller disjoint subset.

## What the share means

The original 441-sample 2–5 ms profile reproduced 91.62% retrieval. A 220-sample half cannot measure lag 220. Using common lags 89–176 (about 2–4 ms) gives 90.83% for the original cut and 90.82% after dropping the final sample to form two equal halves. The table allocates only this latter gain above 50%.

Adding the late window alone gives +34.87 points over chance. Adding it to the initial window gives **−1.16 points**. Averaging the two orders assigns +16.86 of the union's +40.82 points to late samples, or 41.29% (39.72–43.10% across omissions). The initial window gets +23.97 points. The large negative interaction (−36.03 points) reflects overlapping predictive value, bounded accuracy and recomputation of correlations across the cut boundary. The split is a convention, with no identifiable physical fraction. Resampling can mix neighboring samples. Arrival paths, noise, and the shared alignment on a single sw061b recording day remain unresolved. An independent deployment with externally marked arrivals would help test a propagation explanation.

## Local verification

[Code](id_audiotail.py) · [Pair results](id-audiotail-pairs.csv) · [Panel summaries and omissions](id-audiotail-summary.csv). Inputs from audiochannel 1c8781c79 and audiopairs eff5c0781 are digest checked. The script verifies original profile and level scores for every pair.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiotail.py ../inputs experiments experiments/id-audiopairs-pairs.csv
```
