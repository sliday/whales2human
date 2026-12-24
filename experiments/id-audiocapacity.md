# Matching issue counts removes most of the apparent hidden-name advantage

The [planned](id-audiocapacity-plan.md) consistency check fails. In rolling raw full, the original median probability gate issued 74 false hidden names. Matching its selection volume within each date and mask to distance by taking the highest probabilities reduces this to 41, versus 40 for distance. Of seven extra hits with distance, six offset wrong enrolled names. Purging shared components gives one **more** hidden error with distance. Excluding mask 5560 gives three more in raw full. Dropping February 7 or 18 individually makes the latter raw full comparison a tie on hidden errors.

All rows count hits / wrong known / false hidden. Uniform entries are exact expectations rounded to one decimal. The last column gives the change in precision in percentage points versus probability with issuing dates weighted equally.

|Bank|History|Inputs|Quota|Distance|Top probability|Uniform|Daily change|
|---|---|---|---:|---|---|---|---:|
|Rolling|Raw|Full|137|88 / 9 / 40|81 / 15 / 41|79.5 / 14.5 / 43.0|+8.5|
|Rolling|Purge|Full|124|78 / 10 / 36|74 / 15 / 35|70.3 / 15.5 / 38.2|+3.6|
|Rolling|Raw|Profile|132|71 / 7 / 54|65 / 9 / 58|64.6 / 10.9 / 56.5|+6.3|
|Rolling|Purge|Profile|141|74 / 11 / 56|67 / 13 / 61|66.9 / 15.1 / 59.0|+9.4|
|January|Raw|Full|117|67 / 13 / 37|65 / 12 / 40|63.3 / 13.1 / 40.7|+4.9|
|January|Purge|Full|116|63 / 13 / 40|63 / 11 / 42|61.1 / 12.8 / 42.1|+3.9|
|January|Raw|Profile|135|62 / 14 / 59|63 / 12 / 60|60.4 / 13.9 / 60.7|+0.9|
|January|Purge|Profile|136|62 / 13 / 61|62 / 9 / 65|60.3 / 12.8 / 62.9|+11.9|

The January bank has 1–4 extra known mistakes in every comparison with top probability. Equal date weighting can favor distance even when the pooled hit count falls. Dates contribute different issue totals. Of 271 slots in each variant, 18 lack January 26 calibration. Four dates and 103 clips provide 253 slots in nine supported batches. All nine allow a nontrivial choice except for January purge profile, where February 17 mask 5561 has zero quota (237 informative slots remain). Distance replaces 40–55 choices per variant. No cutoff required splitting ties.

The quota uses the realized batch, so it cannot set a prospective threshold. Reused clips, overlapping audio, simulated masks and four dates limit inference. The next independent test would compare errors among enrolled names at fixed workload on new dates with a separate calibration panel.

## Local replay

[Code](id_audiocapacity.py) · [Slot weights](id-audiocapacity-slots.csv) · [Totals, batches and omissions](id-audiocapacity-summary.csv). Inputs from audioprior a9edfdd74 and audioprovenance 7266cc7b9 are digest checked. Deltas subtract the comparator from distance. Fractions use exact arithmetic before export.

```sh
python3 -IB experiments/id_audiocapacity.py experiments/id-audioprior-slots.csv experiments/id-audioprovenance-slots.csv
```
