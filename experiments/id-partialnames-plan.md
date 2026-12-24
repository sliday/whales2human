# Can one unresolved pair preserve useful single names?

Exploratory after [#1802](id-tailgate.md) and
[#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111).
Unlike [#1441](id-candidates.md), which used variable lists, preserve
the same adjusted #1802 decisions but report 5560 or 5561 only as an
unordered pair. This grouping was chosen after seeing their confusion.
[#1538](id-verifier.md) removed individual names. Remove the whole
target group to measure whether missing-source rejection survives.

Use #1802 profile costs on its all panel for S01/S07. Enroll Jan 23
2005 only. Use all 137 known and 16 outsider clips later in 2005 and
13 absences on Feb 15 2007 per channel (repeated views). At clip end,
take the unique lowest median cost. Require the candidate's stored
augmented member rank >.10. Its (1 + number of calibration costs <=
query cost)/(1 + number of calibration costs) must be <=.10 divided
by remaining names. Calibration costs are Jan 23 clips of every
other retained name to that candidate. Rebuild them upon deletion.
No retry. Apply grouping only to the output, no new model.

Evaluate all six possible pair choices at identical full-roster
issues on exactly the same clips. Count correct and wrong exact
singletons separately from correct and wrong pair suggestions. Count
review edges (one or two per issue). Average exact coverage, group
coverage and masked issues by true name equally, and report pooled
counts. For each query remove its true group (two names when paired,
one otherwise). To isolate the mechanical effect of removing a second
name, also compare paired targets only against the mean masked issue
rate when removing the true name plus either *other* partner, same
target and remaining roster size. Average equally over the two targets.

Require >=90% singleton precision and >=25% exact singleton hits per
all known clips, >=90% pair precision, <=10% pooled masked issues,
<=1/16 natural outsider issues and <=1/13 on each later channel.
Require lower paired-target masked rate than the two-partner control,
including after deleting each 2005 test date from evaluation while
both target labels remain. Show date and name counts, omissions, every
alternative grouping and the no-group baseline. No model selection or
inference about independent caller localization or listener behavior.

## 2026-12-23 after observing one masked issue

With only two labels left, the .05 cutoff may be below the smallest
attainable negative rank. Print minimum ranks and acceptance counts
per winner after removing 5560 and 5561 together. Recount paired
targets and the two same-size deletion controls with the same member
gate and (a) rank no greater than the larger of the original cutoff
and the minimum attainable for the winner, (b) unadjusted .10, and
(c) no negative gate. For each rule report known 5703/5727 retained
performance in the exact same reduced gallery. Also count full-roster
exact errors and natural absence calls by proposed name. No changes
to the primary analysis. No threshold selection.
