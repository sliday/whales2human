# Does one-to-one assignment recover paired AMAR pulses?

#2216 independent top-one gave 26.79% on transfer and 20.38% on
interior. #2223's exploratory two-pair contrast selected 73.31%
and 72.15% against a swap. [Mutual](id-mutual-plan.md) tested track
summaries. The new question concerns joint assignment of all matched
peaks and the cost of enforcing uniqueness when a partner disappears.
This reuses both panels. The timing matches are candidate references,
not known emissions, animal labels or evidence of species.

Use #2216's exact aligned competitive sets and centered 12-band
channel 2 spectra. Keep 793 A queries in 77 blocks on six transfer
dates and 2,711 in 233 blocks on four separate interior dates.
Original block sizes 2–27, with only three size-two blocks, all
interior. No candidate timestamps, ordering or labels in scoring.
Use squared Euclidean cost throughout, consistent with the earlier
swap comparison. Sort each side separately by its spectral vector
before assignment. Report ties, check invariance to input reversal.

- Intact, compare independent nearest B (reuse allowed) to minimum
  total cost assignment covering every A and B. Track collisions,
  gains and losses. Compare with uniform 1/n. Record reciprocal
  nearest pairs (each first choice agrees) without ratio threshold.
- Remove each B once, keep every A and recompute. Full budget is
  n−1. Joint assignment leaves exactly one A unmatched. Independent
  nearest retains n−1 smallest row costs. This gives both methods
  the correct missing count but no missing identity. Report how often
  the correct A is rejected (uniform 1/n), false calls on the missing
  A, and correct calls among the n−1 represented A queries.
- For both intact and masked cases also compare at exactly k calls,
  the recomputed reciprocal count per instance. Keep the k cheapest
  independent top-one calls, and solve the minimum cost partial
  assignment of exactly k real pairs with zero-cost dummy edges.
  Do not simply truncate the full assignment. Count missing calls
  and lost or gained correct calls at the same budget.

Within a block average the n masked trials equally. Count original
and masked decisions and report per-instance precision, fraction
correct among represented queries and false calls on missing queries,
then average equally by block, file and date. Show date omissions
and a sensitivity excluding n=2. Require at least two percentage
points higher intact full-budget accuracy than independent top-one
and a positive gain on each date omission. For practical rejection
require at reciprocal budget at least as much represented recovery
as both alternatives with fewer missing calls than either after every
date omission. Apply criteria separately without pooling or tuning.
