# Does one exchanged pair of training labels perturb held-day answers?

Exploratory catalogue stress after #2144 found repeated pulse cuts.
That study excluded collision clips. #2146 separated fitting and
gallery expansion on chronological queries. #2193 substituted a
single pulse in a query. Here leave every feature and query unchanged
and exchange two entire labels in a single training component.
An exchange is an intervention. No real label error is assumed.

## Frozen support

Use #2144 block_base, all 15 single exclusions, unchanged #1754
features, #2141 weighting and folds. The PCM blocks used in fitting
come from #2141 edges (172 components). Check the stricter #2144
clock table too (173). The only disagreement is 66/77/84, a triple
in the fit and a pair plus a singleton on the stricter clocks.
Require a two-row component in both definitions before exclusion,
with distinct positive catalogue IDs and both rows still enrolled.
Never promote a partial triple. Metadata alone yields 37 such pairs,
302 fold and pair combinations, 10,592 perturbed query trials. No
block crosses days. Verify all 583 original decisions before comparison.

## Perturbation and endpoints

For each eligible block separately swap its names in the gallery
while keeping the original scaler and logistic fit. Also recompute
all fitting steps under the same exchanged training labels and use
that fit with the exchanged gallery. Check unchanged per-date and
per-component name counts and the held-day and omitted-ID exclusions.
Never exchange test labels. Retain the strict unique top and .80 gate.
No threshold search.

Report both changes from original and changes from gallery-only to
full refit. Count refusals, name switches, new and prevented missing
issues, enrolled wrong names, hits lost and gained, affected query
clips, and training blocks with any effect. Average uniformly over
available swaps within each original query and mask before summing
over the 190 missing and 393 enrolled opportunities. Also report
#2144-style equal query component rates separately by status. Give
per-date results, delete each test date, and record each exchanged
block separately including its support. Call refitting consistently
more disruptive only if its weighted decision-change rate relative
to original is higher overall and after each held-date deletion.
Decision stability does not imply correctness. These dependent
masks reuse known dates, including future gallery recordings.
