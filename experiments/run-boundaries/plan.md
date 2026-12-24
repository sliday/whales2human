# T02 · Do runs of codas have predictive boundaries?

2026-12-22 · @Nafarion with OpenAI Codex · before new scores.
Our local pace-reset (commit 9cf7c3efc)
follow-up to #1727 saw smaller within-coda pace changes across gaps below
5 s than 5–15 s in 65 disjoint triples on nine dates. The unpublished
analysis motivates a fixed working threshold only. [#689](../../theories/failed/last-voice.md)
and [#413](../../theories/failed/return-history.md) studied overlapping
Dominica material. Distinguish two short/long gap populations from a
single skewed distribution, and test whether the preceding run adds
information beyond the last coda and both roles' timing histories.
No test of hearing, language or reaction. All data exploratory.

## Common screens

Reuse all S19A views on [registered days](../../tools/encounters.csv)
dm106,114,119,061,078,085,090,091,097,100,103,115,133,134. Join S06
context by header-inclusive row and tag as [#1572](../../theories/current/caller-depth.md).
Restore sw061b00 by unique sw061b S01 REC characters 7–9 within .0001 s
of TsTo as [#1727](https://github.com/DenisSergeevitch/whales2human/pull/1727).
Order all Whale 1 marks per tag by TsTo then row. Require Focal starts
with 1, motion ok, dual_credit 0, depth present, four-digit IDN except
0000/9999, single alphabetic Unit, guy_coda_type present without NOISE,
3–41 clicks, first n−1 ICI positive. Sum those gaps for duration.
Never bridge a rejected wearer mark. Keep adjacent pairs within one
restored REC and ID with positive end-to-onset gap. Other labels do not
break runs. Use tag times as written. No limit on time gap. Per-day
means then equal dates. In fits exclude test date and calendar neighbors.
No new data, replication or inference of animal identity from role 2.

## 1. Natural boundary

Log seconds, Gaussian kernel density bandwidth .30 log units on grid
exp(-4 + .01*i), i=0..1000, equal weight per day then gap. Require two
strict local peaks, one on each side of 5 seconds, each >=20% global
peak height. Take tallest qualifying peak each side, first tie. Require
minimum between at most .80 of lower peak and >=10% weighted observations
each side of that minimum. Require this pattern in >=80% of training
folds and full data, with valley within a factor 1.5 of 5. Compare .20
and .45 bandwidths and including different REC within same tag separately.
A valley alone cannot establish a phrase. Use 5 s next regardless.

## 2. Position

Maximal chains of wearer series connected by eligible gaps <5 seconds.
Require >=3 series and observed eligible gaps >=5 on both sides to avoid
truncation. Compare equal-run averages of first, interior mean and final
log mean ICI (larger is slower) and nClicks. Predict slower final vs
interior (>=.05 log) and absolute count difference >=.5. Report first
vs interior too, restrict to a single named type throughout, also show
runs with censored edges allowed separately. Check working splits 3 and
8 seconds as sensitivity only. No position from this step enters step 3.

## 3. Predict another role

At each eligible wearer end with at least one linked predecessor (<5 s)
issue a forecast. Use only observed history within REC through that time.
Require a role 2 start in preceding 15 s including now, no overlapping
subsequent wearer start by issue, and at least one later mark (any role)
at least 3 s after issue as an excerpt-coverage proxy. Sequences may be
left censored. Target = a role 2 start in (0,3] s after issue strictly
before the next wearer start. Count ties and absence as misses. Other
labels ignored. No knowledge that a run ended. Conditioning on coverage
is retrospective. First 12 anchors per REC, then first 40 per tag, in
onset order. Sensitivities uncapped and using 3 and 8 s instead of 5.

Predict probabilities with weighted least squares plus .5 sum of squared
slopes, free intercept, each training date total weight one, standardized
using training weighted population mean and SD (SD <1e-12 uses 1), clip
to [0,1]. Brier loss. Compare training prevalence, last coda alone (log
mean gap, click count, log duration, type indicators 1+1+3 and 5R1),
timing baseline (last plus role 2 age since start, its square, role 2
start count in 15 s, most recent inter-start period among those starts
or 15 if missing, absolute period minus age distance, preceding wearer
end-to-onset gap, wearer start count in 15 s), then add run to date
(log length in calls, log span first onset to issue, earlier mean log
pace and count, mean end-to-start gap, fraction of earlier series with
same type as last). Also add run to last alone. Compare same anchors.
Require >=5% less loss than timing and last, positive gain after deleting
each test day and one-sided paired date sign fraction <=.025 including
ties vs timing. Same sign test for final slowing, two-sided count.
At least four dates for any lead, otherwise inconclusive. Reused windows
and multiple screens limit inference. Independently rebuild counts and
predictions. Run python3 -I run.py DIR > OUT then check.py DIR OUT.

## Before scoring role 2

One qualifying peak, 49 complete runs at 5 s. For the response panel,
count starts on [issue−15,issue] for both roles. Only same REC raw starts
of Whale 1 and 2 determine target order, including rows failing focal
screens. Reject later-in-order wearer starts up to issue. Missing next
wearer is infinity. Define period-distance as absolute difference between
period and age. Sort cap by onset then CSV line. SD below 1e-12 uses 1.
Add an available-history-only score for recurrence after role 2 has been
absent for >1 s before issue (restrict main predictions, no refitting).

## After response scoring

The complete-history model lost to timing. Fit nested controls on the
same rows with the same training rule. Compare role 2 timing only (age,
age squared, count, period, distance), age and age squared only, last
plus wearer gap and count, last plus role 2 timing, full timing with
no run features, and full timing plus run. Also test full timing plus
*only* the additional run acoustics (earlier mean log pace and count,
type repeat fraction). Repeat with lexicographically first tag contributing
anchors per date, refit, and on anchors with prior role 2 age >1 second
and run length >=3 (restrict main scores). No primary verdict upgrades.
For position, report concentration by date and same-type contrasts.
Resegment by fixed start-to-start <6 seconds (roughly 5 plus one series)
to check dependence on subtracting the prior duration. Still require
eligible positive gap and same REC. Test the same fully bounded runs
definition, report all and homogeneous runs. No threshold search.

## After role-specific timing comparison

Role 2 timing alone scored .18105 vs .22351 for the last coda. Test
chronological transfer using all anchors through 31 March 2015 for
training, scoring only dates from 2 April 2015 onward to leave a day
buffer. Exclude test IDs also present in training as a further subset
for the wearer only. The other local label remains anonymous. Report
same models with same weights, no tuning. Show raw denominators and
event rates for prior role 2 age in [0,1], (1,3], (3,5], (5,8] and
(8,15] on the main anchors. These ages are measured from start,
not time silent. Bin comparisons are descriptive, no peak test.
