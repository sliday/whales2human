# Hidden-name histories overlap even when test dates are disjoint

No exact mono PCM component crosses a test date. **All four January masks and 14 of 15 logistic folds retain audio connected to a hidden historical name.** Removing those components from history and separating the calibration comparisons produces very different results across rules. In #1802 the apparent improvement is fully explained at the decision level by unavailable rank resolution.

## Audio and timing evidence

Rechecked each of 116 frozen pcmshort matches against raw S07 samples and rebuilt components through all 362 mono clips. Of 231 labelled clips, 103 belong to 45 mixed-label components among 172 components total. The 78 January 23 references occupy 55 components, 14 mixed (37 clips). Four of the 19 exact shared #2144 pulse-window pairs occur in this reference day. These demonstrate common input without proving that the labelled calls came from the same source. The earlier pcmgain check found no additional long constant-gain links.

All 244 distinct test or reference clips including 13 stereo events have complete S01 fingerprints with at least four clicks. No two entire ordered gap vectors agree at four decimals. Two pairs pass the 2 ms screen, both across labels and separate mono components. Clips 171/190 are on February 1. Clips 189/235 cross February 1 and 3. Neither pair touches January enrollment. The 96 kHz stereo channels are repeated views and raw PCM was not compared across sample rates. Timing resemblance alone does not establish a copy.

## Masked tests with fixed queries

The first two studies use 137 hidden queries and 411 known controls, rerunning each later enrolled clip with each of four names omitted. The logistic comparison uses 190 hidden and 393 known trials. A name on a hidden trial is always false. A refusal on such a trial is appropriate. Counts below are decisions on dependent masks.

| Rule | Hidden false | Known right | Known wrong | Known withheld |
|---|---:|---:|---:|---:|
| #1802 adjusted |66|256|22|133|
| Separate winner negatives only |32|155|17|239|
| Remove hidden components only |20|123|13|275|
| Both |1|41|9|361|
| #2128 original |57|295|38|78|
| Remove hidden components |42|300|36|75|
| #2128 stable |31|258|26|127|
| Remove hidden components and block calibration |32|253|27|131|
| #2130 original |39|124|2|267|
| Remove hidden components |43|101|2|290|
| #2130 stable |10|17|0|376|
| Remove hidden components |7|14|0|379|

**#1802.** When hiding 5560, 5561, 5703 or 5727 respectively, 11, 19, 9 or 6 retained January rows share a component with that hidden class. Other enrolled names double as calibration negatives for the winner. Removing negatives connected to that winner separates this comparison only. Calibration is still part of the pooled gallery. At .10/3 a winner needs at least 29 negatives even if its query beats every one. Of 12 mask/winner cells, 12 can pass originally, seven after either single intervention and two after both. Post hoc, suppressing the original outputs in the ten impossible cells alone reproduces **every** jointly filtered decision, including 65 lost hidden errors and 228 withdrawn known offers. The remaining false offer is 5703 on clip 209, a shared-mark query labelled 5727.

In the separate two-name outsider experiment, every reference/calibration split shares 4–14 components. Dropping only intersecting calibration rows leaves 19–36 negatives. For 5560/5561 the 16/16 errors on 5130 persist. For 5703/5727 they fall from 15 to 13, with 12/13 errors per 2007 channel unchanged. For 5560/5703 known hits rise from 24 to 33 while calibration-name return errors rise from zero to six.

**#2128.** Radius calibration reuses the same class through leave-one-out scoring. On January 23 there are 11 connected calibration rows within 5703, two within 5727 and none within either 5560 or 5561. Leaving out the full component for each radius score and deleting entire components in the stability loop changes no masked totals before or after hidden-component removal. Purging history alone withdraws 25 and adds ten original false offers. The stable rule adds one false 5561-mask offer and removes none. Its 32 errors span 31 components and five dates.

**#2130.** No separate calibration pool exists. Logistic training includes later dates. Purging shared historical components costs up to 41 retained rows per fold without losing a class on any date deletion. Six stable errors on hidden 5560 vanish and three on hidden 5561 appear. Seven remain on seven components across three dates. In a [secondary check](id-audioindependence-gap-plan.md), dropping clip 189's component for February 3 keeps 235 withheld under every mask. It adds a stable error on 213 in the original history and leaves the purged stable count unchanged.

## Dependencies and limits

Of 137 hidden clips in the January tests, 53 belong to mixed components and 22 have exact shared pulse windows. They account respectively for 29 and 14 of 66 original adjusted errors, and 16 and eight of 31 stable #2128 errors. For #2130, 77 of 190 are mixed and 22 share marks, accounting for six and one of ten stable errors. Categories overlap. Historical removals change sample sizes and label balance. Full role independence would require separate recording components for calibration and enrollment, adequate rank resolution and independently identified test callers.

Earlier work removed all overlaps (#1802, #2128, #2130), reweighted #2141 components or removed collision endpoints in #2221 (pcmpurge). This audit instead traces role-specific exclusions and keeps test observations fixed. It does not evaluate timing votes. S01/S07 attribution and release limitations remain as in [tailgate](id-tailgate.md), [rejectpair](id-rejectpair.md) and [blockreject](id-blockreject.md).

[Matching calibration sizes](id-audiorank.md) explains every withdrawal in the negative-only split. There are 32 false names and 155 correct names versus 32.244 and 154.843 expected after random removal of the same number of negatives. Composition matters only for newly issued names.

[Strictly earlier training](id-audiopast.md) leaves four test dates with every deletion supported in #2130. The stable rule gives one false name on 103 hidden trials and three hits on 150 known controls. At equal workload the original score matches both counts.

[Feature comparison](id-audioablate.md) on five chronological dates ranks known over hidden calls in 42.70% of comparisons with all features versus 48.03% with profiles alone. Removing February 18 reverses the order.

[Nearest-example check](id-audiosupport.md) ranks known above hidden clips 58.56% of the time by day versus 42.70% for normalized probability in the full model. The relative gain persists under each single date omission. It does not consistently distinguish correct assignments from all errors across models.

[Equalizing reference counts](id-audiosize.md) preserves the overall ranking gain, but the profile model ranks known above hidden in only 39.88% of comparisons within the same predicted name.

[Two simultaneous omissions](id-audiojointmask.md) leave a known comparison on only one date. The full model gives 0.695 nearest versus 0.700 probability there.

[Prior-day calibration](id-audioprior.md) cuts hidden accepts from 74 to 40 for full features. The gain in correct decisions reverses after purging shared audio.

[Frozen January enrollment](id-audioprovenance.md) costs the distance gate 9–25 hits versus median probability across the four variants. All 116 shared audio edges are within dates, so constructing components solely on earlier days leaves every prior fit unchanged.

[Equal selection volume](id-audiocapacity.md) explains most of the apparent reduction in hidden errors. Distance gives 40 versus 41 for the highest probabilities in the rolling full model, and 36 versus 35 after purging.

[Omitting individual pulse contributions](id-audiopulse.md) gains three correct decisions over the top-two gap at equal volume with purged full features. Dropping February 3 removes that gain.

## Local verification

[Plan](id-audioindependence-plan.md) · [Code](id_audioindependence.py) · [PCM components](id-audioindependence-components.csv) · [Fingerprints](id-audioindependence-fingerprints.csv) · [Two-name splits](id-audioindependence-pairs.csv) · [January roles](id-audioindependence-roles.csv) · [Logistic folds](id-audioindependence-training.csv) · [Trials](id-audioindependence-decisions.csv) · [Counts by day and mask](id-audioindependence-summary.csv) · [Checks](id-audioindependence.txt)

Baseline decisions checked against repository tables. From the repository root use Python 3.11, NumPy 2.4.6 and scikit-learn 1.7.2. Provide `../inputs/S01/DominicaCodas.csv` from Sharma et al. and DSWP [S01](../SOURCES.md#s01-dominica-dialogues) and numbered mono WAV files 1–362 from Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) in `../inputs/S07/`. Save the pinned [PCM runs](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv) and [shared marks](https://github.com/alitsvin/whales2human/blob/2d8a79419b34b7d70a5e73af81bf245856e270d6/experiments/id-sharedmarks-pairs.csv) under `../inputs/` with their original filenames.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioindependence.py ../inputs ../inputs/id-pcmshort-all.csv ../inputs/id-sharedmarks-pairs.csv | diff - experiments/id-audioindependence.txt
git diff --exit-code -- 'experiments/id-audioindependence-*.csv'
```
