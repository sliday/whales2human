# Stereo profile matching survives a change of clicks on one day

On March 2, 2015, the profile selected the paired channel more often than received level even when the query and both alternatives used different clicks. **91.62% versus 84.78%** is the equal-episode mean in a two-choice task. The difference stays positive after dropping any one episode (minimum +5.71 percentage points). It varies across episodes. Six favor profile, one favors level and the one-pair episode ties.

|Comparison|Pairs|Clips|Same clicks profile / level|Odd versus even profile / level|
|---|---:|---:|---:|---:|
|All qualifying|459|144|99.63 / 94.85%|91.62 / 84.78%|
|No reused crop components|53|106|98.96 / 91.19%|90.39 / 82.52%|
|Exclude NOISE bins|448|133|99.62 / 94.72%|91.55 / 84.76%|
|Both restrictions|49|98|98.96 / 90.67%|90.20 / 82.33%|

## Scope

From 172 paired recordings, one failed the center spacing guard. Among 2,113 within-episode candidate pairs, 2,077 had disjoint conservative crop components. Matching supplied rhythm and click count left 791, matching detected count left 771, and the 10% duration limit left 459 across eight episodes. Counts reuse alternatives. In the 53-pair check every crop component enters at most once. Even then the same recorder, date and acoustic environment recur. The unweighted unit is an episode after averaging both channel directions and both query clips within each pair. The split also averages odd-to-even and even-to-odd.

The frozen detector used both channels to choose aligned centers. This tests repeatability conditional on that alignment. Distinct cuts prevent shared waveform samples between halves, but reflections, noise, level and recording geometry can persist within a crop. A higher score than a level-only rule cannot establish independence from level. The next useful check is to compare competitors matched on received level as well. No animal identity or independent-device inference follows.

## Local replay

[Plan and pre-score note](id-audiopairs-plan.md) · [Code](id_audiopairs.py) · [Support](id-audiopairs-support.csv) · [Pair scores](id-audiopairs-pairs.csv) · [Episode results and omissions](id-audiopairs-summary.csv). The digest-checked inventory and membership tables come from audiochannel 1c8781c79. Membership contains S19A line locators only for timing. The script reads durations from local S19A. No raw onset or end times are exported.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopairs.py ../inputs experiments/id-audiochannel-inventory.csv experiments/id-audiopauses-members.csv
```
