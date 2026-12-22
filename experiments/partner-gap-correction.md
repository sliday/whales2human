# PR #24 correction protocol

This is an exploratory correction after the original results and the
[review example](https://github.com/DenisSergeevitch/whales2human/pull/24#pullrequestreview-6430916781)
were known. Keep the [original plan](partner-gap-plan.md) and publish both
versions. Keep its S01 subset, call order, local roles, landmarks, 16 s
history, 5 s target window, comparisons, date weights and failure rule.

Change one assumption. At A's second click t, evaluate each prior call
(earlier A and B) on the marks through t. Require the second click
strictly before the immediate successor starts, with no mark from the
prior call in [successor start, t]. This detects visible overlap without
requiring a final end time. Keep ties at or before t ineligible. Compute
all three predictions before looking for a target. Freeze the supplied
call boundaries, starts and roles. This is a prefix replay on annotations.

Check that removing or adding later clicks or starts preserves issuance
and predictions, including data rows 108-111. Compare cue and target IDs,
exclusions, per-date errors, equal-date averages and date deletions against
the retrospective full-duration filter. Keep all results regardless of sign.
