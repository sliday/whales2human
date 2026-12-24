# Does the cost of excluding one assigned pair predict useful matches?

#2228 improved full-budget matching on both AMAR panels. Its partial
matching solved directly at reciprocal budget k. Here keep its full
assignment fixed and rank those edges by confidence. [ADEON
attribution](adeon-attribution-plan.md) used optimal assignments
for evaluation. [Mutual](id-mutual-plan.md) used local reciprocal
track agreement. Neither compares the cost of losing each chosen
pulse edge after full reoptimization. This is a follow-up on spent
data using timing-defined references, no independent identity truth.

Use #2228 aligned spectra and exactly its intact and one-B-missing
trials. Full joint assignment uses squared Euclidean costs, covering
every B and no A twice. Exclude original n=2 throughout the main
analysis because a masked A then has no second B for a row margin.
The joint re-fit itself can still exchange the one B between two A
queries, so report n=2 support separately without a local margin.
Transfer has no such blocks. Interior has three. The common panel
has 77 and 230 blocks respectively, 793 and 2,705 masks. In 9 and
11 masked trials the reciprocal count already fills the budget.

For each selected edge forbid just that edge, retain the original
cardinality and recompute the minimum total cost including possible
changes in the unmatched A. Rank larger increases first. Compare
smaller assigned cost, larger row margin (best other cost minus
assigned cost, possibly negative) on the same edges, direct partial
joint assignment from #2228, and reciprocal nearest pairs. Keep
exactly k decisions per trial, where k is the recomputed reciprocal
count. For equal scores rounded to eight decimals at the boundary
use expected credit under uniform tie breaking. Report boundary ties
and gains among originally represented queries. Do not rank using
timestamps or whether a particular query has its partner.

Report raw totals and #2228 balanced precision and represented
recovery. In masked trials also count assignments to the unmatched
reference query. Average over masks per block then blocks within file,
files within date and dates equally. Show dates and omissions on
each panel. This artificial deletion gives the solver a known count
imbalance, unavailable as a reliable missing count in natural streams.

Require at least two percentage points higher balanced intact precision
than both local rules and a positive gain on every date omission over
all comparators for a ranking claim. Separately require represented
recovery no lower and missing-query calls strictly lower than every
comparator on each omission in masked trials for a rejection claim.
Apply separately without pooling, threshold search or retuning.
