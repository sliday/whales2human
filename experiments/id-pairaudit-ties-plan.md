# Post hoc tie sensitivity for #2209

The structural expectation caught more new wrong names and lost hits
than uniform review but left slightly more errors. Every fold had
a boundary tie. Test how often that expected advantage holds for
concrete queues. This is a simulation conditional on known outcomes,
not a new validation or a search for a preferred tie order.

Freeze the #2209 candidate table, weights, folds and budgets. Generate
20,000 priority orders of all 37 block IDs with Python Random(2209),
starting each shuffle in ascending order. Reuse each block's priority
in every fold where it occurs. For structural review sort first by
decreasing exact fractional weight and then by this priority. For a
realized uniform queue sort by priority alone, using the same order
as a paired comparator. Also compare to the exact uniform expectation.
Keep the original uniform exchange assumption within each fold.
Only the review list is realized. Do not sample which error occurs.

Report fractions strictly ahead on each damage measure and both
simultaneously, lower final total errors and all three jointly.
Count ties separately using exact arithmetic. Show means and empirical
5th, 50th and 95th percentiles for both methods and paired differences.
Verify simulated means against the exact fractional results and every
budget. Do not recommend a particular draw or a new score.
