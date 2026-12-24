# Can an earlier matched-date classifier improve the actual top two?

Exploratory after [#2218](https://github.com/DenisSergeevitch/whales2human/pull/2218).
[#1414](id-pair.md) balanced two chosen pairs, including future dates.
[#1754](id-pooledlag.md) transferred a verifier from other names.
#1057 constructed rivals for deployment summaries. Here let the original
historical ranking alone choose the two labels, including cases with
neither correct. Train a direct classifier of those two names on earlier
dates with both represented.

## Support already seen

Use all 144 natural queries. Of 73 original hits five lack a shared
training day. All 44 recoverable misses have support, but only five have
two or more shared earlier dates. The recoverable cases all involve
5560/5561. There are also 15 enrolled misses outside the list and 12 new
arrivals. One shared day is admissible for a descriptive transfer test.
No claim of a general effect from multiple independent pairs.

## Fixed reranking

Keep the #2218 top two, sorted by numeric code to fit. Use #2198's
40 timing and acoustic features. Rebuild #2141 components and require
no component crossing dates. For each name give each common prior date
equal mass, then each PCM component within name and date, then each
clip within that cell. Both names have equal total mass. Rescale to
the training clip count. Fit weighted population standardization and
L2 logistic regression with intercept, lbfgs, C=1, tol 1e-9, max_iter
2000, no extra balancing. Choose the larger probability, keeping the
original winner for a tie or no common day. No threshold adjustment.
Compare a second reranker on every prior day available to each name,
using the same weighting hierarchy. Compare on shared support and on
all queries. Keep the .80 baseline call mask frozen as a separate view.

## Checks

Count preserved and lost first hits, recovered second places and
remaining misses. Count switches when neither name is correct separately
for enrolled and new names. Show date, pair, shared-day count, fallback
and omission of each test date from totals. Repeat with total query
mass one per PCM component. Report sensitivity dropping mixed-label
components from training before determining shared support. Require
more gains than losses against the original and more hits than the
all-prior alternative on shared support and after every date omission
to consider matched-date training promising. Show dependence on
January 23, recurring labels and repeated audio. This is a retrospective
ordering comparison on catalogue labels. It cannot verify source or
reject an absent name.
