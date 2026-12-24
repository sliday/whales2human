# Does joint choice avoid losing quiet marks to early greedy decisions?

[#1508](id-transfer-suppression.md) reversed a greedy time scan to
favor earlier arrivals. [#1480](id-clutter-echo.md) flagged short
recurrent delays. [#2180](https://github.com/DenisSergeevitch/whales2human/pull/2180)
ranked individual peaks before greedy suppression. Here compare exact
fixed-cardinality interval selection to greedy peak height and ask
whether a preceding stronger peak discounts delayed alternatives.
This is a directional heuristic, with no echo or source labels.

## Known information

Use the [#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175)
67 fixed mono intervals and raw candidates. The seven targets and coarse
endpoints are supplied by construction. A previous local coverage audit
found the requested 14-pick pool can represent 38/67 exact sets including
17/35 doubles. At most 30/67 and 12/35 doubles can be represented by
the first 14 greedy 10 ms survivors. These bounds, prior height results
and #2180 failures are known before this plan. No window selection,
fitting, budget change or parameter search. This is exploratory.

## Frozen objective

Use absolute maxima of #2175 bandpassed audio ranked by height with
earlier ties. Retain up to 14 peaks greedily separated by >88 samples.
Jointly select seven in chronological order separated by >441 samples.
For each candidate height h, let p be the largest absolute bandpassed
sample 89 through 441 samples earlier. Maximize the sum of

    log(h) + log(h / max(h,p))

Floor amplitudes at 1e-12 on unit scale. This preserves weight for a
leading local maximum and penalizes an alternative by the amplitude
ratio when preceded by something stronger within one exclusion width
but outside the mark tolerance. The equal log weights give a single
ratio penalty. This may penalize weak arrivals from separate clicks.

Compare (1) exact sum of log heights on the same pool, (2) replacing
past by future samples in the directional rule, (3) exact sum of log
heights on **all** raw peaks, (4) #2175 height-first greedy. Use exact
dynamic programming, choosing the solution excluding the latest peak
on exact ties. Withhold on infeasibility and keep zero hits in the
denominator. Verify bounded solutions and oracle counts by enumeration.
Recompute 7/10/14/21/35 oracle ceilings for greedy 441, alternatives
88 and raw pools with final >441 spacing, regardless of prediction.

## Outcomes and limits

Use #2175 within-88 matching and frozen #2167 gates. Count all marks,
all seven per window, complete doubles, and quieter/louder row recovery
as in #2175 by median raw demeaned reference RMS on the 35 doubles.
Report dates and omissions. For each frozen model count issues,
correct proposals requiring complete marks and exact two-row partition,
wrong calls and single-row splits. No model changes. Require the
directional rule to gain at least three complete doubles and five
points of quieter-row recall over both greedy and unrestricted exact
height, with positive gains after each date omission and no louder-row
loss over five points. Require more complete doubles than both other
bounded controls, and both gates to issue at least as many correct
proposals as under greedy with <=10% proposal error. No claim about
unknown-count detection, true emitters, or verified false-positive rates.
