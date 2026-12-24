# Does balancing date pairs during training reduce false names?

[Verifier #1538](id-verifier.md) gives equal weight to ID pairs within
each match class and equal reference dates at prediction. Its training
weights within ID pairs are uniform over clip pairs. [Pulse shape](id-pulseshape-unseen-plan.md)
and [pooled lag](id-pooledlag-plan.md) average over dates at evaluation.
Here change only the weight in training and weighted standardization.
Exploratory after [#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138).

For each unordered ID pair split its total weight evenly among observed
unordered distinct date pairs, then evenly over their clip pairs (pool
both orientations). Keep total weight equal to training clip count.
Reuse #1538 full features, L2, averaging and 0.80 gate. Test the 15
single deletions (190 missing, 393 repeated known) and separately
remove 5560 and 5561 together before learning on each of six held days
(111 missing, 79 known, keep 5130 enrolled). Compare both to refitted
original controls. Show date counts and omit each day from aggregation.

As a diagnostic match total issued count separately within each held
date and task to the original 0.80 decisions. Take highest unique
winning scores across that date's queries including missing and known
together. Split exact cutoff ties fractionally. This uses all query
scores and cannot be deployed online. Also report the range of maximum
individual training weights relative to the old weights.

Require fewer false issues, no fewer correct retained hits, <=10%
missing issues, >=25% retained hits and >=90% known precision in each
task at 0.80. Require fewer false issues at matched volume and a strict
reduction after each held date omission at both volumes. No tuning.
