# Does acoustic ranking survive conditioning on same-day names?

Diagnostic after blindpadding. #1414 fit binary classifiers using
other dates including later ones. #1754 trained on other names.
The earlier verification task grouped S01 timing bundles. Here
freeze all blindpadding main historical fits and condition on
two represented, already known names on the same query date.
No new model or acceptance threshold.

## Support and selection

Only six dates allow a contrast. February 1 has one returning
label plus an absent one. March 2 has one returning label.
February 3 yields three comparisons sharing the same clips.
Use only native single-clip PCM components on the query side
to prevent either name from sharing actual samples with the
other. Keep original training unchanged. If a date or name pair
lacks support, report it before exclusion. Recover full probability
vectors and verify all top decisions against frozen predictions.

## One decision per date and unordered name pair

Use each eligible component once in its true name's date bundle.
For A and B compare mean log P(A) for A clips plus mean log P(B)
for B clips with the swapped sum. Positive difference earns one,
negative zero, absolute difference at most 1e-10 half. This cancels
any class intercept or date-wide label preference. As a sensitivity
integrate over drawing just one uniformly random component from
each bundle. Report only the expectation per date-pair, without
counting possible draws as independent data.

Use all original feature sets. Compare acoustic to duration and
both margins primarily. Also compare with constant frequency,
count plus duration and full geometry. Weight dates equally then
pairs equally within each date. Also weight unordered pairs equally
then their dates equally. Show omissions of each date, pair and
the subset outside 5560/5561. Require both weighting schemes and
all date omissions to favor acoustic over both primary controls
for a consistent direction. No test of unknown-name rejection,
causal source inference or new independent data. Report reused
dates, pairs and singleton bundles.
