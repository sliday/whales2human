# Does a height gap after pick seven predict a complete set?

Exploratory by @alitsvin with Codex, reusing known worksheet outcomes
from [#2247](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer.md).
[#2248](https://github.com/DenisSergeevitch/whales2human/pull/2248)
traced rank and suppression failures, #2252 reordered surviving peaks,
and #2253 tested minimum contrast on issued proposals including unmarked
intervals. #2196 added a later supplied observation. Here use the next
survivor in decreasing height order to assess the unchanged seven,
including windows without a proposal. A large gap may instead reflect
interference, reverberation, device or duration. No inference about
animal identity, hearing, response or unmarked intervals.

## Fixed inputs

Use all 391 Remote and 146 S04 annotated windows of #2247 and no
translated controls. At context end predict all seven worksheet
times recovered within 2 ms inclusive, one to one, regardless of split
or issuance. Preserve clipping. Verify original seven and completion.
Native channel one, first and last target rounded outward to a 50 ms
grid, expand by 45 ms inclusive. Fourth-order Butterworth bandpass
3–20 kHz, SciPy SOS forward and backward. Use default find_peaks of
absolute filtered amplitude, excluding first and last 20 ms. Greedy
descending height, earlier ties, strict separation >10 ms. Stop at
eight. Baseline feature is seventh height divided by median absolute
filtered amplitude of entire context including filter margins, zero
for zero median. Add natural log of seventh divided by eighth height.
Set this gap to zero when eighth unavailable or nonpositive and count.
Supplied time bounds and number of targets are privileged.

## Transfer

Train on all windows of the other corpus with equal weights, never
the test panel. For each of baseline and augmented model use training
population means and SDs (one if constant), logistic regression
minimizing summed binary log loss plus half the squared coefficient
norm with unpenalized intercept. No tuning. Compare mean squared error
of predicted completeness (Brier score) against each other and the
training prevalence. Require a positive fitted gap coefficient and
lower augmented error than both controls on each panel and after
dropping each test date group with >=20 windows left, no refit.
Show every group and omission, flag small groups and Remote filename
proxies, plus equal-file means. Only two S04 dates, five windows on
May 23. Treat dependent windows and shared histories descriptively.

## Secondary question

Among #2247 search issues only (237 Remote, 57 S04) keep half the
issued weight per test date group by highest frozen grouping score,
by that score times baseline completeness, and by that score times
augmented completeness. Split cutoff ties fractionally. Compare uniform
retention. Report exact worksheet groupings, incomplete sets and other
wrong splits, including by date and after omissions. Require more
exact hits than both score alone and baseline product in each panel
for added selection value. The products are batch ranking heuristics.
No grouping scores, identity or worksheet features enter model fitting.
Verify picks and model scores by a separate calculation.
