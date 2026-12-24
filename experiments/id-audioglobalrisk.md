# The 19 outsider errors survive unchanged on the same slots

The [planned audit](id-audioglobalrisk-plan.md) traces the reversal to which tests remain. All 34 eligible unmixed slots occur in the broad panel on February 3. Replacing the broad calibration with the unmixed calibration changes **zero maximum decisions** on these slots, despite different cutoffs. The gap instead loses three hits and removes three false offers. The remaining 1,719 broad-only slots give maximum 281 versus gap 352 false accepts out of 750 outsiders.

## Why 19 of 21?

The six unique unmixed queries all receive at least one false name when offered as outsiders. Clip 216 (5561) accounts for 7/7 accepts against 5560 and 5727. Clip 235 (5560) accounts for 4/6 against 5130 and 5561. Four more 5560 clips, 241–244, contribute 2/2 each against that same roster. Deleting any one query still leaves maximum with more false offers than gap. Removing either 5560 or 5561 in any evaluation role eliminates every outsider. No other query day remains.

| Panel and rule | Partial quotas / batches | Correct vs uniform | Wrong member vs uniform | False outsider vs uniform |
|---|---:|---:|---:|---:|
| Unmixed maximum |0/13|11 / 11|0 / 0|19 / 19|
| Unmixed gap |3/13|6 / 6.83|0 / 0|11 / 10.17|
| Broad maximum |157/185|794 / 651.87|10 / 10.20|300 / 441.93|
| Broad gap |124/185|583 / 530.40|0 / 4.15|366 / 414.45|

Each rule sets its own quota per query day and exact reference pair. Uniform selection preserves the original winner and accepts each slot with probability k/n. Maximum takes every available query for 11 unmixed batches and none for two. There is no within-batch selection left to compare with chance. Gap makes a genuine selection in only three batches.

## Reweighting the repeated tests

Rates below use separate member and outsider denominators. Each mask is an unordered pair of reference labels. There are five broad masks and two unmixed. The joint row first gives each query clip equal weight and then weights its available masks equally.

| Weight | Broad member hits, max / gap | Broad false accepts, max / gap | Unmixed false accepts, max / gap |
|---|---:|---:|---:|
| Slot |80.9 / 59.4%|38.9 / 47.5%|90.5 / 52.4%|
| Query clip |65.6 / 59.1%|35.9 / 44.3%|94.4 / 44.8%|
| Mask |69.3 / 57.4%|38.5 / 49.1%|92.9 / 60.7%|
| Clip then mask |68.6 / 55.8%|41.0 / 43.9%|94.4 / 44.8%|
| Query name |50.4 / 68.8%|32.8 / 41.6%|92.9 / 60.7%|

In the broad panel, 5560 contributes 813 of 982 member slots and 743 versus 456 hits. Giving query names equal weight reverses the hit advantage. Removing 5560 in every evaluation role leaves 47 versus 126 hits. For outsiders, clip 218 (5561) alone contributes 0 versus 57 false accepts across 65 trials. Removing this clip shrinks the 66-offer advantage to nine. Excluding 5727 across roles reverses it to 194 versus 187 errors. Dropping February 3 leaves only two clips with 10 versus 16 hits and 0 versus 11 false offers. Dropping February 7 leaves 784 versus 567 hits and 300 versus 355 false offers. The consistency criterion fails.

These are frozen decision comparisons. Omissions leave historical calibration intact. Slots recur across clips, masks and overlapping audio. A new recording day with several unmixed query labels per roster is needed to evaluate within-batch discrimination.

## Replay

[Code](id_audioglobalrisk.py) · [Counts, clip and label breakdown and omissions](id-audioglobalrisk-counts.csv) · [Weighted rates and quota expectations](id-audioglobalrisk-rates.csv) · [Common-slot changes](id-audioglobalrisk-switches.csv). Inputs are digest checked against audioglobalcut 8f42b7cce and audioindependence 6f8401570. No new threshold was calculated.

```sh
python3 -IB experiments/id_audioglobalrisk.py experiments/id-audioglobalcut-slots.csv ../inputs/id-audioindependence-components.csv
```
