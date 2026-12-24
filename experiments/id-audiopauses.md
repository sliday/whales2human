# Stereo winner changes span several episodes on one recording day

The #2535 forced winner changes survive removal of any single overlapping crop group or local episode. **The .90 gate changes do not.** Each model has just one gate change, in different episodes. This is a within-recording channel sensitivity check on sw061b, March 2, 2015. It cannot say which channel gives the correct name.

All 172 scored crops matched the S19A sequence and S01 coda number checks. All 35 possible crop pairs had a unique displacement matching the entire overlapping stereo PCM. Seven nominal feature-window pairs intersect across five crop pairs. No two marked clicks across aligned crops landed at exactly the same reconstructed sample. Different marked indices can still describe the same physical pulse. The narrow window check ignores resampling tails. Whole-crop groups cover that additional dependence.

| Weighting | Groups | Full winner change | Drop one group | Profile winner change | Drop one group |
|---|---:|---:|---:|---:|---:|
| Each clip |172|2.91%| |9.88%| |
| Nominal feature overlap |167|2.99%|2.41–3.01%|10.18%|9.64–10.24%|
| Whole crop, confirmed or conservative |138|3.26%|2.55–3.28%|8.70%|8.03–8.76%|
| Local episode |11|5.48%|2.69–6.02%|15.52%|7.08–17.08%|

All five full and 17 profile changes occur in separate crop groups within model. The fixed ten-second gap rule groups all 218 timed annotations, including unscored bridges. Episodes containing scored clips range from one to 35 clips. Five episodes carry full changes and eight carry profile changes. Giving each episode equal influence magnifies small groups. Excluding the single clip 1358 episode lowers profile disagreement to 7.08%. Excluding the three-clip episode keyed by 1354 lowers full disagreement to 2.69%. Episode-weighted five-name order changes reach 24.44% and 37.09%. Gate changes average only 0.35% and 0.29% and each vanishes upon removing its own episode.

The sequence join is reconstructed. The unmatched crop 1390 has no bridge assignment. Group counts do not estimate independent encounters. Another deployment with genuinely distinct paired channels is needed to test transfer.

## Local verification

[Plan](id-audiopauses-plan.md) · [Code](id_audiopauses.py) · [Pair alignments](id-audiopauses-pairs.csv) · [Source lines and membership](id-audiopauses-members.csv) · [Omissions](id-audiopauses-groups.csv) · [Rates](id-audiopauses-summary.csv). The replay uses S01 and S07 as in [the main replay](id-audiochannel.md), [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant ([01abf1b](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/01abf1bbd6724ede58e8ae8c6710c88385349aa2/dataset/dswp-2014-2016-retagged-maor-2025.csv)) saved as `../inputs/S19A/retagged.csv` plus frozen #2535 scores and positions from audiochannel 7f606a1a0. All digests are checked.

```sh
python3 -IB experiments/id_audiopauses.py ../inputs experiments
```
