# What part of the joining excess arrives too early to read the rhythm?

23 December 2026 · @astandrik with OpenAI Codex · local plan before the new contrasts.
Exploratory because the releases have been studied repeatedly. No new reservation.

## Closest work and possible refutation

[T-737](../../theories/current/wearer-join.md) and [May](../../theories/current/may-wearer-join.md)
find an excess of wearer-labelled starts within a second of other-labelled starts.
[The synthesis](../../theories/current/joining-summary.md) warns that common activity,
timing and attribution remain unresolved. This study is a capacity and measurement
audit of that reported signal. It does not test a new latency cutoff as proof of hearing.
It shares all of those days and adds no biological replication. If an arbitrarily flexible
model changing only the alternatives with three **already observed** clicks can account
for the empirical two-cell counts on the given baseline, the proposed obstruction fails.
Testing only the count of all joins could miss it.

[Earlier state](../../theories/failed/earlier-state.md), [acceleration](../../theories/failed/click-edge.md),
[stereo attribution](../../theories/current/stereo-caller-label.md) and the
[time of detector output](../../theories/current/warning-deadlines.md) motivate the check.
We already knew 229/860 last-second joins and 62 three-click-ready events without added
delay in our own local analysis, and 53 of 248 first-click matches in May from #737.
We knew the published lag and stereo tables, the older point estimates and the May
file inventories. We have not computed the joint frontier, the conditional contrasts
or waveform checks below. A matched second source can challenge duplication, never
establish hearing. No minimum biological reaction time assumed.

## Observation and timing

* Rebuild [#1810's original selection and baseline](../before-joining/plan.md) and
  [#1820](../click-edge/plan.md) without changing either. All tags of an event share
  a test date. S19A/S01 by Assayag et al. and Sharma et al., DSWP.
  Scored dates in 2014 Apr 16,24,29; in 2015 Mar 2,19,26,31 and Apr 1,7,10;
  in 2016 Apr 12,24 and May 13. May 12 has no qualifying interval.
  Use [these inputs](../wearer-join.sha256), [S06 v2](../../SOURCES.md#s06-depth-and-posture)
  and [the sensor hashes](../translator/sensors.sha256), [wear estimates](../behaviour-labels/deployments.csv).
  Use #1810's 860 sets, 98,058 candidate places. Each set compares every other
  still-open pause of the same tag at the observed elapsed time, including self.
  Winner = actual marked start. Same clock throughout a set. H+O and nine movement
  variables 1.5 s back, #1820's two acceleration terms at .3 s and two indicators
  (down or up at >0.4 m/s over 15 s ending .3 s before the candidate, latest native
  samples strictly before both boundaries). This is the local rhythm-phase baseline,
  **without** the last second of outside starts. Ridge conditional choice as in #1810,
  summed log score minus half squared slopes, fit on all other dates. Also calculate
  a uniform baseline within each set. Treat possible movement on the body,
  gaps in annotation and estimates of clock and wear as unresolved.
* Independently rebuild #737's May sets using the [plan](../may-wearer-join-plan.md)
  and its original 27 [S04](../../SOURCES.md#s04-may-recordings) first sheets.
  Verify 258 intervals and 248 starts grouped by tag (20 May 2018 sw140a/b,
  23 May sw143a). Original publication [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z).
  Use exact stored binary fractions for the worksheets. Same formula as #737's four
  non-onset covariates (past outside end within 2 s, log1p earlier ends 2–60,
  log1p outside starts 1–60, log1p own ends 0–60), ridge as above fitted on the
  other date. Also uniform. Use published end labels as retrospective covariates.
  Different field dates and labelling, two nearby days, unknown shared animals.
  Test the three extra 140b worksheets 19,21,26 for cross-tag duplicate flags
  only ([hashes](../join-opening-match.sha256)), never as more outcomes.
  Drop clips 140b 27 and 143a 8 as an assignment sensitivity, after duplicate screening.
* In either cohort a candidate time t has a cue C if any annotated other (Focal=0)
  start a is in [t−1,t). Reconcile #737's (t−1,t] convention separately, including ties.
  Test all overlapping starts in the same tag (same worksheet in May). G is the subset
  with kth click plus lag **strictly** before t, k=3 for rhythm. If several, any
  qualifies. E = C minus G. A missing kth mark is not available. Only positive gaps
  and a prefix of k clicks are required. Use starts even if a complete coda could only
  be labelled later. This is deliberately generous to recognition. Keep every candidate
  and all events for the mass calculations. No outcome substitution. Recalculate G with
  k=2 for first gap, k=1 with .1 s minimum lead and k=3 at .1 and .3 s added lag.
  In the generous timing check allow the kth recorded click up to 20 ms *after* the
  deadline while leaving first-mark membership fixed. No claim this bounds all errors.

## Primary calculation

Let baseline choice probabilities on a risk set assign g to G, e to E, o to the rest.
Allow an outcome-aware auditor to choose a separate nonnegative multiplier on every
member of G, normalizing over the whole set. All alternatives without a usable signal
keep their relative odds. Even complete inhibition cannot give E more than e/(1−g)
(set to zero for g=1). Sum across risk sets. Count deficits as counts minus model
expectations, never as an identified count of causal responses.
Report the exact attainable interval of E at the observed total C in the closure
with multipliers in [0,∞), and with [1,3]. State if a target requires a limiting
infinite multiplier or is outside. Check extrema by a separate linear program.
Also report the smallest multiplicative odds tilt on the unavailable E versus outside,
within G's complement, that equates their conditional observed and expected totals.

**Prediction.** At zero processing delay at least half the original positive C excess
over baseline remains above even the maximum expected mass of E, separately in S19A
and May. Require both adjusted and uniform comparisons. For the directional score,
fix a doubling of E odds among non-G alternatives, preserving the total non-G
probability. Keep the entire distribution inside G unchanged. Score all winners,
including zero increments inside G. Benefit is the mean log gain in nats. Require
positive pooled gain in both cohorts and after excluding 2 March 2015 or sw140b
respectively, also exceeding the same comparison displaced 8 s back in each full
cohort. Use date breakdowns, omit-one group counts without refits and repeat the
two dominant-group deletions with refits where both train and test are defined.
When deleting sw140b retain the precomputed duplicate flags. Require at least
20 positive C cases across two dates per cohort and 10 after deleting the dominant
group. Failure on a criterion retires that size claim. Missing support leaves
the corresponding prediction unresolved. A moment mismatch on a finite sample
is not a population-level rejection or a model of communication.

**Challenge.** Mirror the window onto future starts in (t,t+1] and reflect each
elapsed interval to prefix completion around its own start before applying the
same deadline criterion. Compare this impossible cue's conditional gain with the past
cue. Also compare only non-G options with exactly one direction of E present, no G
in either direction, restricting to sets whose winner qualifies and with another
eligible option. Count both directions. If the future performs as well, no directional
interpretation. Assess conditional sign diagnostics using whole dates (also join
adjacent dates up to 3 days), never as exchangeable clicks or a calibrated causal test.
Check temporal concentration via 2 s cells: assign each A onset the entire cell it
occupies and average the E and G indicators over 100 equally spaced midpoints in
that cell, moving all A starts within a cell by a common circular displacement,
carrying gaps along. Origin at each native tag/sheet zero. Descriptive only.

## Waveforms and sensor negative controls

* S04: on all 27 [pinned FLACs](../may-audio.sha256) in the same source folder,
  read the first channel. On the annotated joins, choose the latest qualifying A,
  retain all A for the deadline. Locate the absolute peak of a zero-phase 4th order
  Butterworth band (2–20 kHz) within ±2 ms of mark one and marks two and three, when
  available. Require a peak at least 8 times the median absolute filtered signal in
  the file and no full-scale (≥.999) within .5 ms of a peak. Compare detection against
  shifts ±25 and ±50 ms. Report B first as well. Count definite early cases for the
  third click where B and the leading A and its third click have those peaks, the
  third peak follows B's by >4 ms, and no other A in the window could supply a third
  mark by B+4 ms. Report missing and ambiguous observations, not forced assignments.
  This is an offline marker check. An unrelated pulse, echo or annotation error is
  possible. Use 4–18 kHz as a sensitivity. Do not claim the peak was assigned online.
* S07 WhAM v1, Paradise et al., DSWP, [manifest](../stereo-caller-label.sha256).
  Follow [#914's M1 procedure](../stereo-caller-label-plan.md) on clips 1204–1422
  (1390 unmapped) joined to S19A lines 2–219 of sw061b. Reproduce the full-call
  distinction on J737 first. Split **those same pairs** by whether A2 or A3 arrived
  strictly before B1. Report overlap with the 860-set panel. Compare the first
  pulse alone under the same acceptance criteria. Repeat in 4–20 kHz and with
  the stronger 10 ms exclusion. Distinct delays (>4 µs) are evidence against some
  double assignments on this one tag only. Independent direction and true sources
  are not interchangeable. No waveform from another bout can validate that pair.
* Audit every S19A sensor interval used (movement samples back through 15.3 s before
  candidate, conservative 16 s window) against the fault list from
  [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927) at 00810642,
  file experiments/pressure-faults/faults.csv, SHA-256
  0b0c6ab2e719f3957e5e0a24b25b65e72a3348939e396ac2d912b62111963585. If there are
  hits, repeat after excluding whole affected sets. [#1928](https://github.com/DenisSergeevitch/whales2human/pull/1928)
  studies full-record phase leakage, not this odds restriction. Use preceding
  motion here, never a future interval for predictive structure.

## Interpretation and implementation

A high unavailable-cell frequency challenges a *particular baseline and update class*.
Neither this nor a small sign tail entails a response to the first click. No result
can rule out a shared cause, cue information from earlier calls, unlisted marks or a
different onset process. A first click can carry spectral information before any rhythm.
We test a model of the recorded order only, with deliberately optimistic clocks.
Rebuild decisive counts by a second reader, test a counterexample driven by shared bursts
and one by a delayed pair, and verify the odds identity independently. Private time lists
and raw sound do not belong in a contribution. If any of the tests is underpowered,
report the actual bound rather than adding cutoffs for a positive result.
