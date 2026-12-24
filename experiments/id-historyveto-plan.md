# Does withholding short-history names outperform abstention by score alone?

Exploratory after [#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138),
where 5130 drew 38 false issues. [#1395](id-waveform-plan.md) used two
other dates for test eligibility. [#1538](id-verifier-plan.md) kept all
gallery IDs. Here restrict output symmetrically, never query eligibility.
History means distinct enrolled dates after deletion and holding out
the entire test date, including later dates in these retrospective fits.

Run #1538 full features and original 0.80 gate on its 15 single omissions
(190 missing and 393 repeated known) and #2138 double omission of 5560
and 5561 (111 missing and 79 known). Define short as at most two dates
before scoring. This includes 5130 and can include 5703. For each fold:

1. Fit and rank all remaining names, as originally.
2. Keep that fit and ranking. Withhold a short winner without retry.
3. Keep that fit but exclude short names from ranking.
4. Remove short names before fitting and ranking.

Keep every original known query even if its label becomes prohibited.
Report hits by ID, wrong and absent issues, date omissions and gallery
support. Compare veto to original winners at equal volume within each
date and omitted set, pooling all known and missing queries, selecting
the highest original scores up to the veto count (fractional cutoff ties).
This batch diagnostic cannot be used online. Require fewer false issues
than the matched control after each date omission and overall, <=10%
absent issues, >=90% known precision, >=25% retained hits and >=1
correct hit per retained ID at the veto threshold in each primary task.

Separately test all labelled Feb 1 and Feb 2 clips with the whole date
held out and no ID deleted, including 16 known 5130 with one other
gallery date. Report those hits and errors by date and name. These
additional queries test losses to eligibility outside the primary folds.
No tuning or independent localization claim.

Support clarification before scoring. Double deletion on Jan 23, Jan 26
and Feb 18 can leave only 5727 eligible for retraining. Mark such fits
unavailable and separately compare all four methods on identical
retrainable folds. Never count an unavailable fit as correct rejection.
