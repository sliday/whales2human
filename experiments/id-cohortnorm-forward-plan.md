# Does shared-model margin ranking carry over to past-only galleries?

Post hoc after the original held dates gave 142 correct and 16 missing
issues by shared margin versus 139 and 18 by top score. Without January
23 the apparent advantage disappeared. #2198 calibrated the top score
using earlier pseudo-absences. Here use its original .80 counts and
never change its training or tune a margin threshold.

Reproduce every 2005 chronological fold of
[#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198),
including its purge of past components touching an excluded label.
Verify raw winners where issued and all stored maxima. Preserve
unsuitable-for-calibration folds too. For each date and omission rank
all queries across statuses by largest score or largest minus second
largest, keeping the original .80 issue count. Require unique winners,
smaller clip index on boundary ties. Report quota ties or shortages.
Use the same name for each decision if issued by both methods.

Report the full masked schedule and its originally calibration-supported
subset separately from the natural chronology. Keep incidental natural
absences separate from artificial omissions. Show hits, wrong, withheld,
lost and gained hits, false issues by status, by date, after date
omissions without refitting and for each omission fold. The outside
2007 panel has only missing queries, so an equal budget fixes all
counts by construction. No retest there. This is retrospective
ordering within a batch. No online decision rule is evaluated.
