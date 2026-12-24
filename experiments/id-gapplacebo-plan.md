# Does completeness prediction depend on the exact selection boundary?

@alitsvin with Codex. The [#2255 controls](https://github.com/alitsvin/whales2human/blob/e27c5ebb8f8d894d0cd27815c696104ea2f4a4f7/experiments/id-eighthpeak-controls-plan.md)
checked duration, gap alone and other worksheet entries. #2257 checked
transfer of frozen scores to familiar mono recordings. Here compare
the two adjacent ranks without changing the target. A general decline
in sorted height or local contrast could favor nearby gaps as well.
Reuse known outcomes, including the #2255 gap-only gains. No fitting
to S07, naming test, caller or behavioral claim. The supplied count
is fixed at seven throughout. This cannot test guessing that count.

## No change to the selected set or sampling

Freeze [#2255 methods](https://github.com/alitsvin/whales2human/blob/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak-plan.md).
All 391 Remote and 146 S04 contexts of #2247. Minimum surviving
pool sizes in #2252 are 16 and 13, so require nine positive peaks
in every window. Recompute channel one absolute filtered maxima
(3–20 kHz Butterworth SOS fourth order forward and backward).
First and last target times rounded outward to a 50 ms grid, 45 ms
expanded on both sides inclusive. SciPy find_peaks defaults, exclude
first and last 20 ms. Descending height, earlier ties, greedy >10 ms
separation. Extend through rank nine. Verify the original first eight,
seventh contrast and 7/8 gap. Predict whether the first seven match
all seven worksheet times uniquely within ±2 ms. Include clipping.

## Fixed comparisons

Primary models use a single scalar each, either log(h6/h7), log(h7/h8),
log(h8/h9) or h7 divided by median absolute filtered amplitude over
the full context (zero if median zero). Also run all three two-variable
models adding each single gap separately to that contrast. Use source
prevalence as constant. Fit on all windows of the other corpus with
source population standardization (scale one for constants), summed
logistic loss plus half squared slope norm and free intercept. No
choice of neighboring rank, no model tuning or blending.

Compare Brier scores for each test corpus, by file, by day group,
with equal file or date weight, and after each group omission without
refitting. Require lower 7/8-only error than both neighboring gap
models, contrast and constant in both transfers and after every
date-group omission leaving >=20 windows. Separately require the
contrast plus 7/8 model to beat both contrast plus neighbor models
and contrast alone by the same criterion for incremental specificity.
Report sparse omissions. Remote uses filename proxies where needed,
S04 has only two dates and overlapping intervals may share peaks.
