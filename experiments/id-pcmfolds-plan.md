# Does one vote per connected recording change missing-name errors?

Exploratory S01/S07 catalog identification at crop end. No recipient
or behavior is inferred. [#1538](id-verifier.md) scored by clip,
[#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138)
removed two names, [#1754](id-pooledlag.md) excluded shared audio,
[#1535](id-outsiders.md) balanced 2007 outsider components and
[#joint](id-joint-plan.md) checked alignments. Test whether dependence
in 2005 affects both fitting and evaluation. Large connected groups
could dominate the verifier. Shared background alone can join distinct
events, so treat mixed-label blocks as dependence flags, never relabel.

Use the 231 #1754 clips. Join two if they share an exact nonconstant
1102-sample PCM window aligned to multiples of 1102 in at least one.
Take transitive closure. Stop if a component crosses dates or the
105 non-singleton members disagree with #1754. Count mixed-label
components, direct mixed edges, dates, support and component sizes.

Hold out each entire day. Eligible test names occur on at least two
other dates and a day needs at least two eligible names. Replicate
#1538 (remove each eligible name present, 15 folds, 190 missing and
393 dependent known trials), and #2138 (six pairs among 5560, 5561,
5703 and 5727 on each day). Keep 5130. Use the same 40 x columns and
[fixed method](id-verifier-plan.md). For absolute differences on
cross-date pairs, split weight equally by same/different class then
unordered name cell, summing to gallery clip count. Weighted mean
and population SD scaling (constant SD set to one), L2 logistic with
free intercept, C=1, lbfgs tol 1e-9, maximum 2000 iterations. Average
pair probabilities by candidate within date then equally across dates.
Issue unique top if >=.80. No adjustment of this threshold.

Compare equal clip pairs and equal clips inside candidate dates with
a refit allocating equal weight to each distinct component pair within
each name cell, then equally to its clip pairs. For mixed components
key each endpoint by (component, name). Pool equally across components
inside candidate dates, clips equally inside each. Keep global component
IDs fixed as a conservative dependence partition, no hidden features
or labels in training. Additionally purge any training component
containing a withheld name before the weighted refit. This last control
uses hidden training labels diagnostically. Stop a fit if a remaining
candidate vanishes, either class is absent or fitting fails.

Report clip counts and average within component first, then equally
across components, separately for missing and known trials per design,
including repeated masks inside the component. Precision is weighted
hits divided by weighted issues. Compare #1538 original vs refit on
the same blocks. Require refit false issue <=10%, correct coverage
>=25%, precision >=90% and strictly fewer weighted false issues
overall and on each held-day deletion. Empty precision fails.
Report dates, actual names, mixed versus single-label, and 5560+5561
separately. Two-name masks and purge are sensitivity tests only.
These are reused dates with uncertain attribution, no independent
replications from multiple masks or connected clips.
