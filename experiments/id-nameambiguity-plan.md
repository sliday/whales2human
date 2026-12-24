# Which correct assignments force an error under every monotone veto?

Post hoc follow-up to nameblind. #2215 bounded monotone rules on
single-label verifier scores and margins. Here freeze the ten correct
two-group winners and 31 incorrect deletion winners observed in the
nameblind replay. Test what a single shared rule on the three distance
features can retain if every deletion issue must be rejected. Use the
original data and all masks. No new test population or fitted cutoff.

Rebuild all permutations from the two query lags and candidate medians.
Exclude nonunique minima as nameblind did. For unique winners take
summed absolute cost, next-best minus best cost over distinct ordered
assignments, and larger of the two absolute residuals at the minimum.
A deletion error dominates a correct intact case if cost is no larger,
gap no smaller and worst residual no larger, including exact equality.
No mask, label, date or support feature enters the rule. Count forced
errors per correct case, distinct underlying seconds, distinct PCM
components and distinct feature triples. Also record how many are on
the same input second or component as the correct case.

The primary ceiling counts correct intact cases not dominated by any
deletion error. Verify attainability by accepting the union of the
regions at least as favorable as each unblocked correct vector.
Report incidental intact errors there and a stricter ceiling also
forbidding those errors. Give separate constraints for single, double
and combined deletion errors. Recompute overall, by day and removing
each query day. Collapse exact duplicate triples separately in each
class (never remove a cross-class collision), and separately count
unique query-lag plus gallery inputs up to query order. Challenge
dependence by counting blockers from other components only per correct
case, explicitly a diagnostic rather than a common rule. These are
retrospective ceilings. They cannot establish future error control.
