# Does a held name need its own positive pairs when the gallery is intact?

Exploratory after [#2207](https://github.com/DenisSergeevitch/whales2human/pull/2207)
and [#1729](id-coloration.md) found dependence on cross-date support
for 5703. [#1754](id-pooledlag.md) excluded two names and both dates
from training, then evaluated independent acceptance against a new
pair. Here each target remains in the gallery and in negative pairs
throughout. Only its positive training pairs are removed. A target
may still influence the model through negative pairs. No unseen-ID
or physical speaker inference.

## Frozen tests

Use [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
block_base, the 15 single omissions with entire query dates held out,
later training allowed. Verify original calls. For every remaining
name with positive support exclude all its same-label cross-date pairs
from fitting. Preserve every negative, the gallery, total training
weight, equal class and within-class cell weighting, recomputing feature
moments. Refit once per exclusion and target. No parameter tuning.

[Support](id-positivehold-support.txt) before scores leaves 60 fits.
Primary targets 5560, 5561 and 5727 have 302 dependent enrolled
trials across 141 clips, with 5703 as a separate previously studied
target. Removing 5130 positives can affect others but no 5130 query
occurs in these folds. Report all targets and no-5703 summaries.
Do not remove 5703 examples from the original protocol.

For a paired specificity comparison, take each of the 302 enrolled
trials and compare its own positive-cell deletion with the average
over all other available non-5703 deletions in the same fold,
including 5130. Report original hits lost and new hits, wrong names
and abstentions. Show target-specific effects on all other enrolled
queries, including the 5703 subset separately. Report missing issues
added, withdrawn and switched per ablated target and assigned target
label. The same absent and known queries recur across masks and
ablations. Count distinct clips and retain trial denominators.

Compare the .80 unique-winner rule and separately a retrospective
matched ranking keeping the same number of issues as the intact
model in each date and omission across statuses. Use top unique
scores, smaller clip ID on boundary ties. Report ties or insufficient
support. Compare by date, target and leaving out each date's results.
For dependence require at least five percentage points lower pooled
own accuracy than paired other removals under both policies, a positive
gap on every date omission and in at least two primary targets.
Report failures. Preserve cases with no baseline hits.
