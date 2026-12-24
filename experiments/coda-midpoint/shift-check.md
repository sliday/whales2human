# Why check the shifts if the forecast failed?

2026-12-22 · T-1704 · Post hoc on the primary cases only

[Scoring version](https://github.com/Dmitlaw/whales2human/commit/846dac769287e52d280a83aaad157e21d55ba91f)
gave 2.993598 points of error with A against 2.910973 repeating P and
2.592791 smoothing toward Q. The [rule](plan.md) failed. Yet only
83 of 1,999 shifts matched or improved on the true ordering. We also
saw the pre-A subset score (73 cases), all date totals, case examples
and the later results. No fresh test is left in these panels.

To interpret this control, compute the exact average loss over shifts
within each run. Each A occurs equally often at each position. Keep the
same date weights. Report mean shifted loss minus observed loss on
each primary date and after dropping each. Repeat on the subset where
**both** Q and P reached five strictly before A began. Rebuild rotation
blocks on that subset. Compare the usual quarter step predicting X from
P with the identical step predicting **P from Q** using the same A.
Neither P's nor Q's five marks can be a response to this later A on the
recorder clock. Use full-precision shares. A positive shift advantage
even backwards would show that this diagnostic can reward a relationship
that need not be a forward response. A smaller or negative backward
advantage cannot establish one. Also recompute the optimistic weight
bound independently as a weighted median. No new threshold, selection
for the main result or follow-up claim.
