# Does one-pulse deletion stability protect catalogue verification?

Exploratory reuse of six S01/S07 test dates. #2179 challenged a joint
two-name assignment and its gallery after grouping seven marks. Markmask
removed PCM repeats in training and testing. #2145 counted supporting
reference dates. #2193 substituted one query curve and found little
direct switching from correct to wrong but more refusals and some new
donor-label issues when the true label was excluded. Here test whether
a query-only veto helps on **unmodified** single-label verification,
then on the same substitutions, without knowing which pulse to suspect.
No independent emitter or animal presence truth.

## Fixed veto and controls

Use [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
block_base across all 15 single-exclusion folds, 190 missing trials and
393 dependent enrolled trials, including unchanged queries without
donors. Hold out each whole date, allow future gallery dates. Preserve
training, timing, matched marks, pooled bins, strict unique top and
.80 gate. Keep a baseline issue only if every leave-one-mark-out query
still issues the same name. Omit one autocorrelation curve at a time,
recompute mean, peak and bin maxima. Empty remainder vetoes the answer.
No alternative winner. Check all baseline decisions.

Within each held date and exclusion, mix known and missing without using
status. Among baseline issues keep the same number as the veto by
highest original winning score, splitting exact ties fractionally.
This batch comparator cannot be applied online. Show the unrestricted
baseline too. Report how many folds actually differ.

## Endpoints

Primary on unchanged data: compare raw missing issues, enrolled hits and
wrong names at equal volume. Require strictly fewer missing issues and
no fewer hits overall and after leaving each date out. Also show rates
by day and the #2144 component averages (average separately within each
status and block, then equally across blocks), checking <=10% missing
issues, >=25% enrolled correct coverage and >=90% enrolled precision
for the veto. No tuning. A pass requires all these checks.

Secondary: repeat separately after each admissible [#2193](https://github.com/DenisSergeevitch/whales2human/pull/2193)
substitution in block_one. Include all substituted queries, even if the
baseline now abstains. Verify against the frozen swap column. Give each
variant reciprocal weight of the number of options for its query clip.
Match score-only volume using these weights within date and exclusion.
Report date results and totals in clip-equivalent units, raw opportunities
and the subset newly issuing a distinct donor's name relative to the
unperturbed decision. Never use donor identity or position for selection.
A sensitivity analysis on reused measurements cannot estimate natural
misassignment frequency or validate identification on new recordings.
