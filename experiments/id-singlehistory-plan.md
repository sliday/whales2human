# Does history from singleton calls repair the singleton cutoff?

Local post hoc test. [Weaksingle](id-weaksingle.md) retained 77/327
and 70/501 represented marks with historical multi-link medians from
the original transfer sample. Weakquota tested past multi-link scores
on multi-link calls. Here use the same singleton decisions and one
predefined alternative history source, without waveform changes.

Take all available timing-issued singleton scores from both panels on
strictly earlier UTC dates. Pool per mark, including unlabelled errors,
never correctness, target, acceptance status or same-day scores. Earlier
interior dates are eligible when predicting later transfer and interior
dates. Keep scores at or above the median. No past calls means refusal.
This is chronological streaming history across these recordings, not
held-panel calibration. Compare to the exact previous original multi
history only. Tabulate both cold, singleton-only history and shared
supported prediction dates separately. To distinguish calendar mix
from score differences, also compare medians from just the identical
earlier dates available to both sources, only on shared target support.

Per panel, date and 20 s block, count represented hits, outsiders,
refusals and gains/losses versus the previous rule. Count distinct blocks
with false calls. Remove each calibration date from both histories in
turn without deleting that date's queries, recomputing thresholds and
cold starts. Preserve full and original shared target sets. No other
threshold, ranking, model or date choice.

Require at least 90% precision, 30% represented recall and at most
5% outsider acceptance in each full panel, more hits without more
errors on common dates, and the same direction under all calibration
date omissions for robust improvement. No trade of new errors for
coverage counts as satisfying this criterion. Repeated tracks and files
are dependent, offline automatic labels. This cannot identify animals.
