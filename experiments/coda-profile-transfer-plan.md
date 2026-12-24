# [NEW] Within-coda log-gap slope transfer at fixed count and form

## Question and scope

Does the direction and magnitude of a coda's within-coda timing slope carry
across Pacific recording contexts for the same catalogue form and click count?
This is a test of profile repeatability in existing, already examined S02 v2
rows, not a new-population replication. It does not test a listener response,
continuation hazard, coda-length occupancy, or absolute tempo. The closest
result is [#1460](../theories/current/pacific-form-tempo.md): that test transfers
between-form contrasts in mean tempo; this test predicts the ordered gap
profile within one fixed-count form. [#1298](../theories/current/longer-faster.md)
and [#1554](../theories/current/missed-click-slope.md) instead relate click
count to mean gap across dates or groups. The specific distinction is whether
an exact-form donor forecast predicts a held-out context's within-coda slope
better than a count-only donor prior on the same target cells.

Use [S02](../SOURCES.md#s02-pacific-codas) Pacific v2
`pacific_coda_data.csv`, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Keep rows with a valid ISO calendar date whose year agrees with `year`,
nonempty `loc`, `clan_name`, and `coda_type`, and `nclicks` from 3 through 10.
Require exactly `nclicks - 1` finite positive ICI values in ICI1 onward; ignore
later ICI fields. A coda's form key is the exact `coda_type` string paired with
`nclicks`. Collapse repeated identical ICI vectors within date × location ×
clan × form × count to one vector, retaining the first source row. Report the
collapsed count. Context is calendar date × location × clan; all contexts on
one date remain a single uncertainty group. S02 has no caller identity, so
context transfer is not individual learning or biological replication.

## Frozen outcome, forecast, and controls

For each retained coda, let `x_j = ln(ICI_j)` and `j = 1 ... nclicks-1`.
Its outcome is the ordinary least-squares slope
`b = sum((j-mean(j))*(x_j-mean(x))) / sum((j-mean(j))**2)`.
Negative `b` means successive gaps tend to shorten (acceleration); positive
`b` means they tend to lengthen (deceleration). It is invariant to multiplying
all gaps by one speed factor, and fixed click count holds the number of gaps
constant. The observed target is the median `b` of unique vectors within each
date × location × clan × form × count cell.

For each target cell, exclude every row from its entire target year and every
row from its target clan from all donor calculations. A donor context summary
is the median `b` per date × location × clan × form × count; first average
locations within each donor clan-date, then dates equally within each donor
clan, then donor clans equally. The exact-form forecast applies that procedure
to the target's same form and count and requires support in at least three
other clans and at least two other years. The count-only forecast uses the
same donor rows and averaging order but pools all forms with the target count.
The zero forecast is `b = 0`. Score only cells meeting exact-form support and
all three forecasts on identical targets; there is no fitting on target data.

Primary loss is absolute error in `b`, first averaged within each target date,
then equally across target dates. Report the exact-form loss beside count-only
and zero losses, paired gain, the sign-agreement fraction for each forecast,
and every target miss. Resample whole target years 10,000 times with seed
52052, holding forecasts fixed; intervals are descriptive because folds share
donors. Also omit each target year, target clan, and the largest target date
one at a time. Do not tune rules after viewing scores.

## Decision and limitations

Call within-catalogue profile transfer supported only with at least 50 scored
cells across 10 dates, 5 target years, and 4 target clans; exact-form loss must
be at least 5% below both count-only and zero, the paired 95% year-resampling
interval for each gain must be above zero, and gains must stay positive in
every omission check. At adequate support, an interval upper limit at or below
zero against either baseline is evidence against useful transfer. Other
outcomes are inconclusive; insufficient exact-form support is a concrete data
gap. Report deceleration as well as acceleration, including sign errors.

`coda_type` is an acoustic catalogue label and may itself be assigned from
relative gap timing. Thus a positive exact-form forecast can be circular with
respect to the type label: it establishes only that the label-associated
within-coda profile recurs in held-out contexts. The count-only comparison
tests added form-specific predictive consistency, not independence from the
annotation or a mechanism in whales. Do not infer meaning, intent, reception,
or a communication rule. S02's separate dataset license is unclear; link to
the source and publish only code and permitted aggregate summaries, no rows.

Run after approval, from the repository root, with the pinned source outside
the checkout:

```sh
python3 -I experiments/coda_profile_transfer.py "$D/S02/pacific_coda_data.csv"
python3 -I experiments/coda_profile_transfer_check.py "$D/S02/pacific_coda_data.csv"
```

## Post-score clarification, 2026-12-23

The frozen count-only forecast uses the **median of form-cell median slopes
within each donor date × location × clan context**, then averages locations
within donor clan-date, donor dates equally within clan and donor clans
equally. Its equal-date MAE is `.205440`. Two predictor sensitivities keep the
same target set and outer donor exclusions: averaging the form-cell medians
inside each donor context gives equal-date MAE `.207110`; pooling all unique
raw coda slopes at the target count within each donor context (then using the
same location, date and clan averaging) gives `.212274`. The frozen baseline
is the context median; these alternatives did not change target eligibility.

The first bootstrap implementation averaged the year-specific date-average
gains, giving each year equal weight. Since the primary loss weights dates
equally, the corrected primary interval resamples the 21 target years with
replacement 10,000 times using Python `random.Random(52052)`. For each draw,
concatenate all eligible target dates in every sampled year (including
repeated dates when a year is drawn repeatedly), calculate paired baseline
minus exact-form loss per date, and average those date gains equally. Sort
10,000 gains and use zero-based positions 249 and 9749. The earlier equal-year
bootstrap remains a sensitivity: its count-only gain interval is
`.083837–.113722`, and its zero gain interval is `.085657–.120275`. The
corrected equal-date intervals are `.086382–.108274` and `.065354–.115317`.
This clarification changes neither the frozen forecasts nor target
eligibility. The main scorer's `--audit PATH`
option writes one aggregate line per eligible cell with its target slope,
forecasts and absolute errors. The 3,304-line audit used here is private and
not included in the repository; it contains no source rows.
