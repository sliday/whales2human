# Does one long worksheet row account for the lag-two Brier gain?

Local post hoc accounting for #2277 after seeing the primary gain and
the mirror diagnostic. No additional predictions, lags, exclusions
from fitting or parameter changes. Reuse the primary held-corpus
predictions, not the smaller mirror sample. Attribute additive
contributions to the observed gain. The question is whether removing
all seconds linked by the same row leaves no positive net gain.

Rebuild each first worksheet as in #2262, all Remote numeric cells,
S04 skip header and first four columns. Round to native samples
(96 and 60 kHz). Within file collapse exact timing-row duplicates,
keeping the first sheet row number. Preserve ties in distinct rows.
For each half-open native second collect the set of row numbers
with at least one mark inside it. A row spanning a second without
placing a mark inside does not count. Verify current mark counts and
preceding-second presence against the saved #2277 table.

For each t and t−2 use five exclusive groups: any shared row even
if other rows also contribute, both marked with disjoint row sets,
earlier only, current only, neither. No condition on the intervening
second. Report support, file and day counts, mean Brier and additive
share of gain versus current-only and the original expected
permutation loss for each source-to-target direction. Use the
original squared errors with positive gain favoring the lag. Divide
each group's sum by the complete-panel gain sum. These signed shares
can be negative or exceed 100% because losses cancel gains. Never
recompute the permutation distribution inside a group.

Show residual mean gain excluding shared rows and its sign after
each original test date-group omission. Reject the strong claim
that only shared rows support the gain if both gains outside shared
rows remain positive in both panels. Flag any reversal by omission.
Outcome-defined slices are descriptive, with no causal interpretation.
A worksheet row is not an animal. No annotation is not evidence that
no sound occurred.
