# What prevented a complete recovery?

24 December 2026 · @Serouce with OpenAI Codex. **After** the first
scores at `e0d9feeb2`, **before** the breakdown below.
Both programs gave the same decision digest
`9278e3fa760788aeac77fec66eb923a158fbbf894d21792af96049e0ae09f7ab`.
[The plan](plan.md) retires the prediction. H recovered 65/99 vs
61/99 by level in May and 77/124 vs 67/124 on Remote. The required
ten-point gain failed twice. Both targets were on the lists for
75 and 104 cases respectively. H also issued 38/124 extra answers
on Remote controls at the May threshold. Keep all of these results.

## Where are pairs lost?

Use the same first channel, cases, lists and H scores. For grading
only, pass the search the **unordered** set of two omitted positions
by removing candidates farther than 2 ms from **both**. Do not add,
move or rescore any peak. The 6 ms spacing leaves at most one peak
per target per list. Keep the original separation rule and require
one peak for each target. Break down all cases as follows.

1. Correct pair unavailable even before scoring. Count how often one
   or both lists lack the corresponding target and how often the
   problem is joint spacing. Separately count pairs with any marked
   first gap outside the 25–600 ms window. The latter uses marks,
   not nearby peaks.
2. Correct pair available. Split by whether the swapped answer was
   also permitted. If only one answer is possible, success after
   pruning is automatic. Where both orders compete, compare H,
   level and simply following the second marks. Treat a tie as a
   loss. Tabulate how often removing distractors rescues a failure
   and how often H still loses to the swap. A full H success must
   remain a success.

Also count order reversals between the first and second marks and
which H order decisions fix or introduce an error relative to following
the second marks. Check whether the channels in CETI22-027 are
sample-identical. No additional trials.

## Was the control failure just a misplaced cutoff?

For H and B find the highest possible number of complete Remote
recoveries if allowed to see the Remote controls and choose **any**
single strict cutoff with at most 10% extras. This is the score of
the 13th highest control as a cutoff. Lowering it admits at least
13/124 extras, raising it cannot add recoveries. Verify by counting
at every distinct control and hidden score, also allowing all or none.
Report the ceiling against 62/124. This uses the evaluation answers
and gives no new transfer result. No change to the search or verdict.
