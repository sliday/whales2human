# W01 · How many missing final marks could erase the advance-warning gap?

## Question

At the arrival ending the first gap of at least 100 ms at click nine
or later, W01 issues one alarm for a rapid opening. [#223](../theories/failed/advance-warning.md)
scored advance notice if the annotated caller had exactly one or two
clicks remaining. The annotation rates, with dates equally weighted,
were 49.45% in Dominica and 19.58% in the main Pacific sample. Could
omission of one final same-source mark per affected call account for
that cross-archive difference? Compare the unedited annotation gap with
the gap after hypothetical restoration, holding the cohort, alarm and
counting window fixed. The horizon is the remainder of the annotated
train, not a fixed duration. An animal near the unverified caller is a
possible recipient, but neither source assignments, hearing, echo
rejection, propagation time nor listener behavior are established here.

## Frozen comparison

One repair appends one mark strictly after a call's existing endpoint.
The key transitions are zero remaining to one (advance added) and two
remaining to three (advance removed). One remaining stays within the
window. Too-early alarms and abstentions contribute no change;
by design this tests only errors after unchanged eligible prefixes and
alarm opportunities. An unmarked continuation is unknown in the data.
No pre-alarm mark, trigger selection or comparator is refit.

Each eligible coda on date d has weight 1/(number of dates × eligible
codas on d). Measure the Dominica minus Pacific weighted proportion of
advances. Lower this difference by repairing Dominica two-left and
Pacific zero-left alarms. For each fixed allocation of two-left alarms
to dates, the largest possible reduction at a given budget comes from
the highest available weights. Report the smallest integer repairs
needed to reach zero for each archive alone and pooled, plus the
archive-specific tradeoff. An archive alone fails to account for the
gap if even its maximum reduction leaves it positive. Use the lowest
and highest feasible two-left weight allocations to report attainable
extremes over the absent date-level counts. The data impose 17
two-left alarms in Dominica and seven in the Pacific, each date's
advance count providing its capacity.

Contrast targeted repairs with spontaneous errors independent of the
annotated outcome and date within an archive. If each row is repaired
with probability p, the expected shift is p times the difference in
weighted zero-left and two-left rates. Solve for a zero expected gap
with separate probabilities and with a common probability, subject
to 0 ≤ p ≤ 1, over the same feasible allocations. This is an
expectation calculation, without a probability claim about a realized
dataset or an estimate of p. Repeat after deleting the largest
eligible date of each archive separately and together, keeping the
published whole-archive two-left constraints. Also report the range
across single-date deletions. Allow omitted dates to absorb missing
allocation mass at zero analysis weight. Dates can share animals and
practices. These are finite-table sensitivity bounds without a
sampling confidence interval.

## Spent data and stopping rule

Use the committed [#223 date table](runs/2026-12-20-w01-advance-warning/by-date.csv)
at base 8559312d0a02492f1733a0d3c259676b7ffd4aa3, LF-normalized SHA-256
2195762af14744c7a9d9e2e1dfb867bcbc4dc877145c5e6fe56bec6db8c28e6f.
Keep S01 (Sharma et al., DSWP and Project CETI) on the seven published
development dates, five contributing eligible calls, and S02
(Hersh et al. and Pacific field teams) on the 56 dates with any
eligible calls. All 61 represented date rows are reused. S03 and
later Dominica dates are outside the test. Preserve the #223
published eligibility, exclusions and view choices. Uncertain or
duplicate encounters cannot be reconstructed from the derived table.

Use the published whole-archive one-/two-left marginals from
[F03](../theories/failed/one-click-left.md). Baseline counts and
archive rates were already known. Reconcile both sources before
scoring. Compared with #223 this tests the sensitivity of its gap
to endpoint omissions. [#786](../theories/failed/w01-missed-tenth.md)
deletes an interior mark and may change the alarm. [#1165](ending-interval-audit.md)
and [#107](../theories/current/moved-boundary.md) evaluate multirow
joins. The planned comparison changes the score only after the
original alarm. If all compatible allocations and repair schemes
leave a positive gap, this one-mark mechanism fails. If a crossing
depends on allocation or concentration, report that condition and
the lower and upper repairs needed, including infeasible cases.
Any attainable crossing is an annotation sensitivity result.
Determining whether such repairs occurred requires independently
marked continuous audio and verified source assignments.

## Replay

From the root run `python -I experiments/w01_tail_omission.py`.
Verify input versions and public totals, enumerate the exact
date-weighted bounds and budgets, and report all dates with support
for a changing outcome. Independently check the extrema and minimum
budgets by combining date-level integer count states. The inputs are
existing derived summaries. No underlying source rows are acquired
or redistributed.
