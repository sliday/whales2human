# Can earlier pseudo-absences set a safer verification threshold?

Exploratory after [#2195](https://github.com/DenisSergeevitch/whales2human/pull/2195)
used a matched batch ranking. [#2143](https://github.com/DenisSergeevitch/whales2human/pull/2143)
varied the earlier gallery and [#2142](https://github.com/DenisSergeevitch/whales2human/pull/2142)
used name history. Here calibrate only on earlier verification failures
that could have been simulated at the time. Reused data and known prior
results. [Coverage](id-priorcut-support.txt) measured before any scores.

## Dates and exclusions

Use [#1538](id-verifier.md) full S01/S07 2005 features, with component
weights and strict unique maximum as in #2141 and #2144. For every day
with a trainable earlier gallery query every labelled clip. Keep the
natural gallery separate. Also hide each returning test name in turn.
Remove all past components containing that name from the outer training
set and every inner step, including calibration queries. Query labels
only define stress folds and evaluation. No same-day updates.

For each earlier calibration day and name returning then, delete
the entire name and all components touching it from strictly earlier
training. Require at least two candidates and both cross-date pair
classes. Refit and record maximum scores on that day's examples of
the deleted name. Skip clips of names never previously seen. Count
a tied maximum as zero because it cannot issue. Give each calibration
component unit mass split across its pseudo-absence queries. Do not
reuse scores from a different outer exclusion.

Require at least ten such blocks across at least two dates and two
pseudo-absent names. Otherwise flag no calibration and leave .80
unchanged. For supported folds take the smallest threshold at least
.80 achieving <=10% weighted false issues historically. Use inclusive
acceptance, moving just above a tied score via nextafter when needed.
Compare to .80 with the identical gallery and ranking. No refit or
threshold choice based on the outer query batch.

## Evaluation

Primary is supported hidden-name folds. Report also the complete
schedule with fallback and the separate natural chronology. All twelve
natural absences occur before calibration is possible. Only artificial
absences can test a change in false issues. Report deliberately hidden
and incidental natural absences separately, known hits, wrong, abstentions,
precision, correct coverage, net names lost, per date and omitted name.
Repeat pooled metrics giving each distinct test PCM component equal
weight within status across repetitions. Drop each test date from
evaluation without refitting. Require fewer false issues on hidden
queries overall and after every omission, <=10% false issues, >=90%
known precision, >=25% correct coverage, and <=5 percentage points
of known coverage lost, by clips and by component overall. Report
lack of support explicitly. No inference of actual caller identity.
