# Does a second independently scored reference day help?

Exploratory after [#2143](https://github.com/DenisSergeevitch/whales2human/pull/2143).
[#1538](id-verifier-plan.md) averaged over dates. [#2142](https://github.com/DenisSergeevitch/whales2human/pull/2142)
used date counts. Keep the original full winner and .80 mean threshold
but additionally require two distinct gallery dates on each of which
that winner's mean pair score is >=.80. No alternative winner. These
are correlated scores sharing a fitted verifier.

Primary: the latest updated gallery of #2143, all earlier days only,
deliberately removing each target label in turn before fitting. Test
the same 115 missing and 157 repeated known trials on six 2005 dates.
Keep the four newly enrolled 5130 controls separate. Also show the
previous adjacent gallery and changes on identical queries. Preserve
every known denominator including labels with only one reference date.
Report support for true and winning labels, vetoes due to date count
versus score, and effects by date and label.

Match volume within each date and omission separately. Pool known and
missing, keep the same number of highest baseline scores as day-confirmed
answers, splitting cutoff ties fractionally. Exclude new arrivals from
this batch comparison. Report how many folds actually differ. Require
lower missing issues versus matched volume overall and omitting each
test date, no fewer known hits at matched volume, <=10% missing issues,
>=90% known precision and >=25% known hits under day confirmation.
If no useful contrasts remain say so. No threshold selection.

Secondary diagnostics only: repeat on #1538 single and
[#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138)
double deletions with other dates including future recordings.
