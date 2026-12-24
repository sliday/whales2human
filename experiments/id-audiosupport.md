# Nearest-example distance improves hidden-name ranking with fixed winners

The negative distance to an actual training clip of the predicted class outranks normalized probability for distinguishing known from hidden labels in all four fits and every single-date omission. The smallest gain is 0.93 percentage points. **Neither alternative score passes the planned check across both targets.** Raw logits lose their advantage without January 26 in the original history. Distance loses its advantage on correct versus wrong assignments without February 7 for the purged profile model.

## Same predictions, different order

Scores are the percentage of within-mask comparisons placing a positive above a negative, ties half. First average masks equally within each day, then average the five days. Known versus hidden uses all 11 masks with 159 repeated known trials and 112 hidden. Correct versus wrong includes all false forced predictions, even when the name was available. No threshold or abstention enters either comparison.

| History and features | Known above hidden, normalized | Logit | Distance | Correct above wrong, normalized | Logit | Distance |
|---|---:|---:|---:|---:|---:|---:|
| Original full |42.70|50.14|58.56|44.67|47.98|68.03|
| Original profile |48.03|55.90|58.77|47.23|56.52|67.10|
| Purged full |36.90|49.57|56.37|40.33|47.24|67.80|
| Purged profile |45.09|55.02|57.47|60.56|63.55|63.47|

On January 26 with 5727 omitted the purged profile model has no correct prediction among nine clips. Only that correctness comparison is undefined. Restricting all four correctness comparisons to the ten common masks gives the following percentages.

| History and features | Normalized | Logit | Distance |
|---|---:|---:|---:|
| Original full |46.82|57.26|62.14|
| Original profile |47.95|66.52|59.96|
| Purged full |43.11|53.35|63.50|
| Purged profile |60.56|63.55|63.47|

### Date sensitivity

On January 26, both original models rank all known scores below all hidden scores in both masks using normalized probability. With logits the 5703 mask reverses every comparison and the 5727 mask reverses none. Dropping that day puts logit behind probability by 3.20 points for full features and 2.66 for profile on the known target. The reversal shows a normalization effect on particular comparisons. It does not consistently explain the failure of unknown-label detection.

On February 18, all comparisons use clip 329 as one side of the pair. In the original full model the known ranking for distance is 87.04% that day versus 31.48% normalized. The relative advantage survives omitting the day, yet the purged full distance ranking drops to 48.70% without it. Beating probability can still leave ranking below half. On the correctness target, omitting February 7 puts purged profile distance 2.15 points below normalized. The folds share clips and training histories. Correctness comparisons also vary in which clips a model gets right.

## Replay and scope

Reproduced all 1,084 forced predictions and normalized scores of audioablate 83fa954b6 for full and profile inputs. The logit is the winning raw linear score before sigmoid. Applying sigmoid then dividing by the sum across classes recovers every probability. The maximum stays on the same name. Distance is negated Euclidean distance after training-only standardization, with the search restricted to the same predicted class. It can reflect unequal reference counts. Component purging removes earlier clips sharing PCM components with hidden history. January 23 has no earlier training data.

Unlike #1407's all-other-day ranking and id-distance's two-date cosine gate, this evaluation changes only the ranking score on fixed chronological predictions. No claim follows about emitter identity, a deployable cutoff or independent recordings.

[Plan](id-audiosupport-plan.md) · [Code](id_audiosupport.py) · [Predictions and nearest clips](id-audiosupport-scores.csv) · [Mask counts](id-audiosupport-folds.csv) · [Dates and omissions](id-audiosupport-summary.csv) · [Omission ranges](id-audiosupport.txt)

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiosupport.py ../inputs experiments/id-audioindependence-components.csv experiments/id-audioablate-scores.csv | diff - experiments/id-audiosupport.txt
git diff --exit-code -- 'experiments/id-audiosupport-*.csv'
```
