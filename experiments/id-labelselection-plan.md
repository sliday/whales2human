# Does visual unit coverage predict whether IDN was assigned?

After [#2131](https://github.com/DenisSergeevitch/whales2human/pull/2131)
on named entries, keep anonymous rows too. [#764](../theories/current/anonymous-rhythm.md)
found clustering by archive order among five-click marks. Test whether
the count of photographed unit members improves a held-date prediction
of annotation beyond unit, year, rhythm and observation volume. No
event attribution. A missing label or photograph cannot establish
absence. Absolute date coverage and earlier results have been seen.

Retrospective prediction after a whole day, reusing historical S01
keys 1..4930. Parse dates as day/month/year. Use rows with nonempty
Unit appearing in the first sheet Social Unit of S1054K. Keep all
counts and rhythms, including noise and repeated entries, as the
target is annotation. Positive integer IDN is one, otherwise zero.
S1663B photos use Year/Month/Day and positive integer IDN excluding
Class M. Require one or more eligible photos that date. Count the
distinct photographed IDNs mapping to the supplied unit via S1054K.
Keep zero matches. Multiple photos of the same whale count once.
Field and catalogue numbers can share evidence. The unit table was
published later, so this is not prospective field identification.

Hold each date out completely. Predict a linear probability clipped
to [0,1] with ridge penalty 1 on slopes. Each train date has weight
one, distributed evenly over its rows. Unpenalized intercept. Standardize
every column by weighted training mean and population SD, omit columns
with zero variance. Use separate one-hot Unit, year, CodaType and
nClicks, plus log(1+x) for number of eligible photo rows, total
distinct photographed IDs, included catalogue rows on date and rows
of that unit on date. Compare adding the linear within-unit count.
Negative control: replace it at scoring only by counts for the same
unit from each other eligible date of that unit and year, averaging
losses over those dates. Never refit on test outcomes. Exclude cells
without alternatives only from this matched comparison.

Average squared errors equally over rows per date then dates. Require
at least ten matched dates across two units, >=5% relative improvement
over base there and lower error than the control. Require positive
gain over base on all dates and after omitting each year from the
all-date score (no refit). Also show dropping 2011–12 from evaluation
because #2131 found no unambiguous positives then. Provide counts by
year and date, plus the same split after excluding ambiguous ID strings
(nonempty nondigits). No independent replication or causal hypothesis.

## 2026-12-23 after observing the main null result

S1054K supplies a static assignment and number of years, without
membership by calendar year. As a sensitivity, hold out 2010 together,
fit on earlier dates only and exclude later years. Compare original
S1054K counts with counts including only photographed IDs that also
have at least one unambiguous S01 entry in the same unit before 2010.
Keep the same training rows for the two fits and all 2010 test rows.
Use the same historical subset of S1054K throughout each fit. This
uses older training labels only and may itself select photo-visible
animals. No claim of independent membership follows. Compare means
over all 2010 test dates without roster swaps. Also count unit-link
disagreements and missing links among the positive rows.

## 2026-12-23 additional diagnostic

The earlier-membership sensitivity gave lower 2010 loss. Apply the
same within-unit-year roster swaps and examine every test date omission
in both whole-year fits. Keep the forecast models fixed. No new
confirmatory test.
