# Does energy at the departing edge warn of a decision change?

Post hoc after [#2203](https://github.com/DenisSergeevitch/whales2human/pull/2203)
found 29 and 24 changes under shifts of −22 and +22 samples, with two
of six dates showing none. This is a descriptive mechanism check on
selected, dependent trials. No new threshold, identity inference or
claim about how often these shifts occur.

Use the 583 trials and both half-millisecond directions separately.
Predict any change of the name or abstention. Verify every outer
decision against #2203. At each unshifted click subtract the original
441-sample mean, sum squared deviations in the first or last 22
samples and divide by energy of the entire cut. Average fractions
equally over marks, then use log(1e-12 + fraction). The right edge
leaves for −22 and the left edge leaves for +22. No shifted or
incoming samples in the predictors.

Base predictors are absolute distance of the unshifted top score
from .80, gap to runner-up and original issue indicator. Compare
base, base plus departing edge and base plus opposite edge with the
same train-only population standardization (scale one for constants)
and ridge logistic regression, C=1, intercept, no class balancing.
Weight each training clip equally by sharing one unit over omissions.
No gallery labels, days, clip index or query status in predictors.

Hold out each entire test date. Recompute the verifier's training
examples for the risk model on the other five dates, removing the outer
test date from every inner gallery in addition to the inner query date
and single omitted label. Preserve the frozen trial list. Verify no
test-date audio or outcomes enter training and report any lost support.
Repeat excluding ambiguous query clips on both sides as in #2203,
keeping the gallery protocol fixed.

Report test Brier scores and average precision by date and pooled.
Give each query clip one total vote across its masks and each date
one vote for mean Brier. Show event-free dates with undefined AP.
Check sensitivity to omitting each date's predictions. Require lower
pooled and date-average Brier than both controls in both directions
and both populations, retaining positive pooled improvement after
each omission, to describe a consistent advantage. No tuning.
