# Does an unlabeled file median rescue annotation-presence transfer?

@alitsvin with Codex. [#2266](https://github.com/alitsvin/whales2human/blob/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-plan.md)
found a contrast scale difference and poor transfer to Remote.
#2249 divided peaks by local energy for a seven-mark ranking.
Here keep the #2266 binary endpoint and compare subtracting the
median of the whole recording before fitting and prediction. It
could reduce instrument effects or remove real differences in
annotation density. The median uses the target second and future
audio, never target annotations. Offline only.

Use [all saved seconds](https://github.com/alitsvin/whales2human/blob/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-decisions.csv)
(3,702 Remote, 3,712 S04) including clipped, empty and dense seconds.
Predict any worksheet mark. Use stored maximum adjacent log gap among
the first 13 surviving peaks and log(1 + strongest height / median
absolute filtered amplitude) for each second. Subtract the median of
the latter over all complete seconds of that file, without labels.
No adjustment to gap. Keep source prevalence, gap-only and gap plus
raw contrast baselines. Reconstruct the frozen predictions before
comparison. For centered contrast plus gap, train the identical logistic
procedure on all opposite-panel seconds with training means and population
SDs (one if constant), summed binary log loss plus half squared slope
norm, free intercept. Diagnostic control applies this same centered
fit but subtracts the source panel's raw contrast arithmetic mean
over all training seconds in place of each test file median. No refit,
calibration or model choice on target files.

Require lower mean Brier error than all four alternatives in both
directions and after every test date-group omission with at least
100 seconds. Also report equal file and date means, per file, date
and omissions, alerts on unmarked seconds and sensitivity at >=.5,
missed detections on >12 marks, and clipped results. At file level
report Spearman correlation with marked share for raw contrast median
and Brier gain (raw minus centered). Also tabulate seconds in files
with <=50% marked versus >50%, since a majority can move the median.
These strata are descriptive after scoring. No claim about silence,
species or source identity. Remote includes filename date proxies.
S04 has only two dates. Neighboring intervals and file centers share
audio and observations, and previous panel outcomes are known.
