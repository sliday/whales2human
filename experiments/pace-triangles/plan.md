# T02 · Does a caller keep a pace across changes of company?

2026-12-22 · @Nafarion with OpenAI Codex. Freeze before new outcomes.
[#1267](../../theories/current/typical-pace.md) and [#1275](../../theories/current/caller-by-type.md)
share the pre-2011 labelled S01 catalogue. [#1708](https://github.com/DenisSergeevitch/whales2human/pull/1708)
shares seven S19A development views with this work. Predict a third edge
on a different date and test changes in the focal series itself across
different intervening labels. This separates transferable ranks and
context dependence from simply repeating the last two-role difference.
All samples exploratory, no new holdout, no claims of audibility or intent.

## 1. Hierarchy first

Use [catalogue reader](../caller-by-type/run.py) old panel only. Parse dates
day/month/year (also hyphens), through 2010. IDN four digits except 0000
and 9999, Unit one alphabetic character, nonempty named CodaType without
NOISE, 3–10 clicks, positive duration and all n−1 ICIs positive. Exclude
both copies of identical gap vectors within date and count across all rows.
Within unit, type and count, pace is median daily mean ICI per ID (longer
is slower). Use rounded 0.1 microsecond units per mean interval for ties.
Compare all pairs of distinct IDs per day. For each A,C pair on day three,
seek earlier days one and two, strictly ordered. Require A faster than B
then B faster than C, or B faster than C then A faster than B. Three IDs
distinct. Pick latest second date then latest first then smallest B, then
smaller predicted fast ID. Forecast A faster on day three before reading
target pace. Score ties half. Compare direct order from those same two
endpoint observations, and independent permutations of daily pace across
IDs within unit/type/count/date (999, sorted keys, Python Random seed 1709,
rebuild chains). First sensitivity requires at least two calls per cell.
Also test same-day triples with at least two calls each by splitting in CSV
order per ID, odd calls for adjacent edges and even for endpoints. Rank
three training medians, skip tied training ranks, test extremes on new
rows. This is within-session persistence only. No assumed time order.

## 2–3. Plasticity and return

S19A development only 106a 114b 119b 061b 078a 085a 090a from
[register](../../tools/encounters.csv). Follow [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637).
Round starts and each ICI to 0.1 microsecond ticks, drop zero intervals,
use first min(nClicks,41) clicks. Restore sw061b00 from S01 sw061b REC
characters 7–9 within 0.1 ms of each start, omit sw061b002_14375,
sw085a001_1109 and sw085a002_9376. Sort by onset then CSV row within REC.
Use only consecutive marks with each adjacent start gap >2 ms and <=8 s.
F is role 1 (wearer), X and Y any labels above 1. F series in a window
must match on nonempty guy_coda_type and effective count. Pace is mean
positive gap. No timing corrections. Role labels may pool callers.

2. X F Y F. At the last onset, conditional on its eventual type, compare
absolute log change from first F after X differs from Y vs X equals Y.
Predict larger changes after a switch. This is a context association.
3. F X F F. Does the last F (no intervening label) come closer to first
F than to middle F in absolute log pace, ties half? Require middle F
to differ from first by a factor >=1.05. Compare with F F F under
the same rule for regression to center. No inference that a whale left.

Cap at first three per REC separately per condition, also cap one.
Sensitivity excludes overlapping calls (all ends strictly before next
onset). Equal day weighting throughout, for contrasts use only days with
both conditions. Report pooled counts and date deletion. Require >=4
informative dates, positive margin on every deletion and >=.10 above
direct/neutral or control (.02 log units for plasticity). For hierarchy
also exceed shuffle 97.5th percentile. About 194 independent Bernoulli
trials needed for .60 vs .50 at 80% power and two-sided .05. Thin support
is inconclusive. Recount independently from decimal CSVs. Print case IDs,
predictions and outcomes. Run run.py DIR > OUT then check.py DIR OUT.

## After hierarchy, before context scoring

The cross-date rule hit 2/11 vs 11/11 same-day extremes. These are
different tasks. On those same within-day triples check full order,
then replace odd/even with first floor(n/2) vs remaining CSV rows per
caller, not assumed chronological. On every pair with >=2 calls each
on two dates, use latest previous qualifying day and compare its full
median rank with odd-row same-day rank against the same even-row target.
Same unit, type, count and IDs. Predictor or target ties half. For
hierarchy check no date gap under 2 days and report single-day deletion.
These are post-score checks, not a forecast of reversal.

## After primary context contrasts

Only six switches, and dropping overlaps left two return cases. Test a
stricter baseline. In each primary definition before capping, require at
least two earlier F of that type and effective count within the same REC
ending strictly before the first F starts. Take their ordinary median pace
(all such prior rows). For FXFF and FFF retain the 5% first-to-middle
condition and require the middle also differs from that baseline by >=1.05.
Score proximity of final to baseline vs middle. For XFYF compare absolute
log deviation of last F from baseline. Cap three per condition as before.
This tests local history and cannot determine whether the partner left.
