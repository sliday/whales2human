# The first excluded peak helps predict a complete seven

[Plan fd9939e68](id-eighthpeak-plan.md) · [Decisions](id-eighthpeak-decisions.csv) ·
[Date groups and omissions](id-eighthpeak-summary.csv) · [Coefficients](id-eighthpeak-results.txt).

**The prediction passed the planned transfer test.** On each corpus
a logistic model trained on the other predicted whether the unchanged
[#2247 search](https://github.com/DenisSergeevitch/whales2human/pull/2247)
recovered all seven worksheet marks within 2 ms. Adding log height
ratio of seventh to eighth survivor to seventh height divided by median
absolute amplitude reduced Brier error. The heights are in descending
order after exclusion within 10 ms. Every interval had an eighth peak
and a positive median. No grouping features enter this prediction.

| Test corpus | Complete | Training fraction baseline Brier | Seventh contrast | Add height gap |
|---|---:|---:|---:|---:|
| Remote |138/391|0.2691|0.2408|0.1716|
| S04 |81/146|0.2877|0.2181|0.1415|

Standardized coefficients on gap were +1.868 trained on S04 and +1.651
trained on Remote. Equal file weighting gives 0.2755, 0.2115, 0.1614
on Remote and 0.2762, 0.2630, 0.1585 on S04. Leaving out each of 23
Remote date groups reduces Brier error versus contrast by 0.0470 to
0.0847 and versus prevalence by at least 0.0906. Some groups are
filename proxies. S04 May 20 alone gives 0.2914, 0.2123, 0.1425.
May 23 alone gives 0.1834, 0.3817, 0.1121 but has only five windows,
below the planned 20. Both sides reuse prior test sets. The result
does not establish generalization across independent encounters.

## Secondary selection, half of issued weight by date

Retain the highest grouping scores or products of those scores and
predicted completeness. Split cutoff ties fractionally. Products are
ranking heuristics without probability calibration.

| Test | Original exact / issued | Uniform | Grouping score | Contrast product | Gap and contrast product |
|---|---:|---:|---:|---:|---:|
| Remote |84/237|42/118.5|53/118.5 (44.7%)|52/118.5 (43.9%)|60.5/118.5 (51.1%)|
| S04 |21/57|10.5/28.5|17/28.5 (59.6%)|15/28.5 (52.6%)|18/28.5 (63.2%)|

The secondary count criterion passed on both panels. On Remote the
augmented product retained 4.5–8.5 more exact groups than the score
after each date omission. It still kept 53 incomplete proposals and
five wrong splits on complete sets, versus 62.5 and three by score.
S04 kept 10.5 incomplete versus 11.5, with no wrong complete sets.
Its single extra hit depends entirely on May 20. Grouping and completeness
both concern worksheet recovery under supplied count and approximate
boundaries. There is no caller identity, listener or behavioral inference.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Save the pinned audio and
[#2247 decisions](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv)
under ../inputs. Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile
0.13.1. The check independently reproduces all eight positions by
iterative masking, solves both models by Newton steps within 1e-7
of fitted test probabilities and checks the daily quotas. Small
floating-point differences can depend on numerical libraries.

```sh
set -eo pipefail
python3 -IB experiments/id_eighthpeak.py ../inputs ../inputs/id-detecttransfer-decisions.csv | cmp - experiments/id-eighthpeak-results.txt
python3 -IB experiments/id_eighthpeak_check.py ../inputs
git diff --exit-code -- 'experiments/id-eighthpeak-*.csv'
```

See [post hoc controls](id-eighthpeak-controls.md) for gap alone, duration and extra worksheet marks.
