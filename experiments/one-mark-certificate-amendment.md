# Amendment · Feasibility of the 5 ms stability comparison

22 December 2026 · @weals-theater with OpenAI Codex · [#1237](https://github.com/DenisSergeevitch/whales2human/pull/1237)

Keep the [original plan](https://github.com/weals-theater/whales2human/blob/bb22acb116efc691c7f0082221449848e25a1ca2/experiments/one-mark-certificate-plan.md)
and original results. We had already computed label agreement locally
before reading the owner's request to revise before scoring. The initial
date averages were 58.57% vs 58.51% for the Pacific and 72.38% vs
72.51% for the Mediterranean, stability versus squared margin. The
initial interpretation that the Pacific test retired the filter was
wrong. This amendment follows those scores. It precedes our additional
boundary and uncertainty calculations.

Submit a **feasibility result** and keep the hypothesis open. The owner
identified the problem by inspecting the selection sets. Stability
keeps 7,007 of 7,398 eligible calls in S02 and 1,357 of 1,441 in S782M.
The squared margin exchanges only 58 and 9 selections. On a date with
k retained and r displaced decisions, even perfect correctness of all
our exclusive selections and zero correctness of all displaced choices
can gain at most r/k. Average this quantity over the 88 and 64 dates
with selections. The owner's limits are about 0.68 and 0.37 percentage
points, below the original one point in each archive. The Mediterranean
also misses the twenty-change floor. No observation of correctness
could clear the original joint target. Do not lower it after seeing
agreement. No prospective test on these rows remains.

Keep all original splits, weights and exclusions. Recompute the
bounds independently of correctness. For each call let w be the
winning mean. For every competing mean c, divide its squared distance
excess over w by twice the Euclidean separation of c and w. Take the
minimum across all competitors. This is the distance to the nearest
decision boundary in milliseconds of gap-vector space. It allows
arbitrary gap changes, while one click moves two adjacent gaps in
opposite directions. Rank by this distance and use the original
equal-volume selection and fractional cutoff ties within date and
length. The owner's preliminary displacement counts are 15 and 8.
Report the counts, limits and descriptive score differences for
this control too. Retain the within-type and copy checks.

Report paired 95% percentile intervals for stability minus each
control on the primary sample. For each archive order the dates with
selections chronologically and draw that many dates with replacement
10,000 times using Python random.Random(1237), reset per archive,
using randrange for each draw. Keep a date's full vector together.
Use sorted draws 250 and 9,750 (one-based) for each difference.
These intervals describe sensitivity to sampling the observed dates
conditional on fixed training and support. Shared years, areas,
annotation conventions and selection of this experiment still limit
interpretation. Compare against a separate calculation of the
boundary scores and structural limits. A future effectiveness test
needs new recordings and a feasible target set before scoring.
