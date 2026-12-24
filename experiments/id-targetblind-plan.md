# Can four separate verifiers jointly choose an enrolled name?

Exploratory after [#2210](https://github.com/DenisSergeevitch/whales2human/pull/2210)
tested one deletion at a time, scoring all names with the same model.
[#1754](id-pooledlag.md) excluded both candidates and both dates for
a different one-day gallery task. Here apply four candidate-specific
scores simultaneously on the #2144 single omissions. Prior outcomes
known. The identity of the query is never needed to select the model.

## Protocol

Verify all 583 original #2144 block_base decisions, 190 missing and
393 repeated known. Keep six held dates, 15 exclusion folds, later
training dates allowed. For each of four remaining names remove every
pair containing it before fitting, with unchanged total weight, equal
classes, equal cells within class, standardized component-weighted
distances and gallery as in #2210. Compute the query's similarity to
that name using only its own excluded-name fit. No query outcomes
in fitting or ranking. Preserve original date averaging.

Compare these four assembled scores to the four scores from the intact
shared model. Issue the unique top if >=.80. Report how many candidates
cross .80 and a diagnostic withholding all multiple passes. Also match
the intact issue count per date and omission over all statuses using
highest unique top scores, smaller clip ID on boundary ties. Report
shortages and ties. This quota is retrospective. Report correct, wrong,
withheld, missing issues and changes in original hits per date, candidate
and date omission. Require fewer missing issues and at least as many
known hits with no extra enrolled errors under both policies, overall
and after each date omission.

## Comparability and dependence

Separately for diagnosis only, feed identical query and reference
comparisons to all four fits. For each trial and candidate summarize
the range across models of the resulting candidate score, threshold
disagreement and per-model mean over this common probe set. Report
per-candidate rates of exceeding .80 on nonmatching queries. These
are scale and fit sensitivity diagnostics, without identifying a pure
calibration effect. No other candidate's scores enter decisions.

Repeat after excluding all mixed-label PCM components from both gallery
and queries before fitting, preserving original folds and recomputing
quotas. [Support](id-targetblind-support.txt) retains four candidates
and both training classes for all models on 113 missing and 208 known
trials. Require the same aggregate direction there. Repeated masks and
shared recordings limit generalization. No independent caller truth.
