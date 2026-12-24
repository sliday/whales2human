# Does a closer acoustic neighbor predict losing a track?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory measurement study

[#1152](../../theories/current/adeon-onsets.md) lost 45 of 64 held-out outcomes on these data. The lost outcomes themselves can distinguish two mechanisms. A spatial tracker that confuses neighbors should more often lose B when the selected A lies closer in direction. An unstable B rhythm or busy scene should predict losses even when angles are exchanged within a file. Only detector coverage is at issue. Distance in degrees can be a poor proxy for range or interference.

## Frozen unit

Use [the published decision table](../adeon-onsets/results/decisions.csv) from [SAON](../../SOURCES.md#saon-adeon-onsets) with SHA-256 e3f9e9b61bc4aba29828d6342627af0c37b5afb09e7b914612a91304d1d29b70. All groups were studied. Keep the original training dates 2019-04-10, 2019-04-29, 2020-01-13, 2020-01-26, 2020-07-06 and evaluation dates 2019-03-28, 2019-05-24, 2019-10-28, 2020-03-22, 2020-09-29, 2020-12-11. These are all dates with decision rows. Retain each calibrated row once, across both acceleration and ordinary occasions. Accept no new marks or substitutions. This is a reanalysis of a summary, with [the original acoustic screen](../adeon-onsets/FREEZE.md) already applied.

At published detector time t (seconds after file start), predict whether B will have an unknown endpoint by t+13 s. Define a loss as y equal to the question mark, regardless of reason. Never treat it as silence. Compare the published anterior angle, minimum 15 degrees, against B state and local activity. Use only values already in the decision table at t. Repeated rows need not be independent.

## Two models and a decoy

Fit ridge logistic regression on all training rows, one vote per row. Minimize summed natural-log loss plus half the sum of squared slopes, no intercept penalty. Baseline columns are m, trend, cv, age, since, rate, activity, deep and cue. Standardize each using its training population mean and standard deviation (replace zero deviation by 1). Add exactly one column cos(angle in radians), without standardization. Predict elevated loss at small angles. No tuning. For a decoy retain the fitted enhanced model but cycle its cosine values to the next evaluation row within each file in CSV order, wrapping. The decoy is a diagnostic only.

Compute Brier loss per row, mean by evaluation group then equal mean over groups. Define gain as baseline loss minus enhanced loss. To check whether the direction is only a property of particular B tracks, compare every pair of rows with the same file and B and different loss labels. Give 1 if the unknown has smaller angle, half on a tie, else 0. Use the mean over such pairs within group, then over groups having pairs.

Require 4 evaluation groups containing both labels and 10 cases of each label overall for the primary screen. A useful predictor requires positive cosine coefficient, gain ≥0.01, strictly better loss than decoy and positive gain on omitting each evaluation group. Failure with primary support retires the rule. Success also needs a within-track score above 0.5 over at least three groups and 10 pairs, otherwise the crowding interpretation is inconclusive. Report partial results even if support is missing. No test of animal response or independent replication.

## Audit

Run `python3 -I experiments/bearing-loss/run.py` from the project root and then repeat with `check.py`. Print eligible counts and misses by recording or date, and check the decisive score with a second calculation. Use deletion ranges for leverage, without treating correlated measurements as independent trials. No claim of hearing, intent, source identity or causal response. The purpose is to decide which measurements to trust before a listener test. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) describes the need for independently timed observations.
