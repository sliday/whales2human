# Does dropping positive pairs alone reproduce losses after removing 161?

Post hoc after [#2207](https://github.com/DenisSergeevitch/whales2human/pull/2207)
found 54 lost hits on removal of 161. Inspection of the main transitions
already showed 53 for 5703, with 44 of 54 losses under omission of 5727.
January 26 supplies a single 5703 example. #2142 used reference-date
counts and #2145 required supporting scores. This diagnostic manipulates
the training pairs directly. No new threshold or correction.

Use the same eleven eligible folds. Reproduce baseline, gallery-only
and full deletion outputs exactly against the main tables. Count 5703
clips, dates and cross-date positive training pairs before and after
deletion. Primary mechanism subset is every fold where 5703 loses
its last positive pairs. Report other folds separately, then pooled.

Keep the full gallery, every negative and the ordinary fit-size
normalization. Exclude only all positive pairs of 5703 from fitting.
Recompute feature moments and distribute the positive mass across
the remaining same-label cells as usual. Also remove just the 5703
positive pairs touching 161 as a specificity control in folds still
having other positive pairs. Compare to baseline and both original
deletions on each query. Report losses, gains, wrong enrolled,
withdrawn and new absent errors, shared lost hits, exact agreement
on the full-deletion losses and extra changes. Include per-fold
breakdowns. An ablation that shares losses does not uniquely attribute
a cause because reweighting and standardization also change. Do not
generalize beyond this selected component.
