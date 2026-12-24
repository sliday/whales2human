# A single misplaced pulse in an otherwise fixed catalogue query

Exploratory stress test on previously seen S01/S07 days. [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
excluded clips with shared windows. The markmask experiment dropped exact
repeats from both training and test. [#2190](https://github.com/DenisSergeevitch/whales2human/pull/2190)
perturbed anonymous grouping. Here only the test pulse measurement at
one position changes. Does a wrong-row pulse steer the verifier to the
donor label beyond the effect of losing the original measurement?
No estimate of real annotation errors, emitter identity or behaviour.
The acoustic catalogue labels themselves can depend on pulse spacing.

## Support and intervention

Use the #2144 clock table for 231 labelled clips over nine dates.
Both recipient and donor marks must have a nonconstant globally unique
441-sample window [−88,353) and no intersection with any other annotated
window on that clock (minimum 441 samples between centres). Take every
ordered pair in one component across distinct rows, ignoring labels.
Timing-only/metadata audit gives 3,900 replacements on 104 clips, 46
components, seven days before eligibility. Of these 3,046 cross labels.
Many are concentrated on two dates. Show all dates including empty ones.
A connected clock need not mean that both marks occur in both crops.
This is a measurement intervention, not an audio edit.

Rebuild [#1754](id-pooledlag.md) pulse features by averaging the
normalized absolute autocorrelation curves at lags 89–220, then taking
bin maxima and earliest peak lag. Verify baseline against all stored
features to 1e-12. For each pair compare unchanged, delete the recipient
mark, and replace only its curve by the donor's. Keep timing x0–8 and
all other marks unchanged. Never change training, gallery or cutoff.

## Evaluation

Primary is #2144 block_base with #2141 weighting, .80 strict unique
winner, the same six held dates and 15 single-name exclusions.
Reproduce original decisions before comparison. Also show the original
equal-clip fit and separately the 5560+5561 exclusion. For dates missed
by these folds show [#1538](id-verifier-transfer.md) chronological
equal-clip decisions on every supported day from February 1 with all
past names, no artificial exclusions. Never pool these protocols.

Show transitions from correct, wrong and abstain for enrolled queries
and false issue or abstain for absent queries. Report raw counts and
rates averaging eligible mark pairs within query clip and mask, then
masks within clip, clips within date, dates equally. Repeat for distinct
labels only. Primary contrast is newly issuing the donor's label when
it differs from the recipient, is enrolled and was not already issued,
replacement minus deletion, on single exclusions across both query
statuses. Give denominators and exclude each date in turn. Only call
the direction consistent if positive overall and after every supported
date deletion across at least three dates. Show ordinary error changes
even if few donor assignments occur. Reused marks, masks and days are
dependent. No trial-level significance or threshold search.
