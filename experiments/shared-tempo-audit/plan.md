# Can a shared pace pass the reply test without copying?

24 December 2026 · @nekutsy with OpenAI Codex · Methods audit, fixed before running.

[The null bench](../../tools/null-bench.md) asks for a fitted forecast.
[The corrected T-269](../../theories/current/tempo-following.md) found a
gain on all seven S01 development dates but did **not** pass its full
rule and withdrew an earlier power estimate. [#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763)
shuffles observed cues to study win counts. On those same seven schedules
I will instead give each call a new tempo once, including calls used for
several pairs. If two voices that never copy pass the full rule more often
under a shared clock than under separate clocks, a win cannot by itself
identify copying. No test of a new whale, direction of travel or meaning.

## Fixed input

Use only REC, Whale (local role), TsTo (seconds) and file row number
from [Sharma et al., Project CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues),
CSV SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Sort by REC, then onset, then CSV row. Retain all starts on these tags,
one view per date, no other release. Counts below and published T-269
outcomes were known. All dates are spent. No raw records will be published.

| Tag | Date | Starts | REC files |
| --- | --- | ---: | ---: |
| sw106a | 2014-04-16 | 107 | 8 |
| sw114b | 2014-04-24 | 50 | 6 |
| sw119a | 2014-04-29 | 95 | 8 |
| sw061b | 2015-03-02 | 1,284 | 23 |
| sw078a | 2015-03-19 | 185 | 8 |
| sw085a | 2015-03-26 | 436 | 27 |
| sw090a | 2015-03-31 | 334 | 23 |

No inference from missing calls. Timing, errors in the labels and
interaction in the **onsets** can survive. No original click count,
interval, duration, audio, tag movement or test outcome enters generation.
This conditions on the clock. It does not simulate silence or detection.

## Make the alternative explanations disagree

1. Reset at each REC. In each replicate choose a uniform offset [0,30)
   seconds per REC. Bin each onset t by floor((t − first onset + offset)/30).
   Draw fair independent signs for each (REC, bin), or for each (REC, bin,
   role) in the private control. A sign is constant through its bin.
2. Give each start five clicks with four identical gaps in seconds.
   Log gap = ln(.16) + a × sign + u + b × previous u.
   Draw u independently per start, uniform on ±(.22 × sqrt(3)), i.e.
   a continuous interval with SD .22. The scale borrows the illustrative
   noise in [T-1674](../../tools/null_bench.py). The shared state at
   a=.14 moves the typical gap from 139 to 184 ms. Neither is fitted.
3. For b>0 take the innovation u (not the whole tempo) of the last
   **starting** other-role call to have finished strictly before t and
   no earlier than t−10 seconds. Break onset ties by later CSV row.
   Otherwise use zero. This artificial direct path is a positive control.
   At b=.25 a 20% longer gap from the innovation adds about 4.7% to
   the next gap, roughly 7.5 ms at 160 ms. Use that as the smallest
   target to assess at 80% detection and also try half the coefficient.
   Every call has a single duration and end used in every subsequent role.
4. Use 1,000 whole studies per row below, replicate i=0…999. Use NumPy
   PCG64 with SeedSequence([20261224,i,stream]). In sorted order draw
   offsets (stream 0), common signs (1), private signs (2) in lexicographic
   key order with integer 0→−1, 1→+1, and innovations (3). Reuse draws
   across rows. Do not select seeds. Generate the full schedule before
   excluding a day.

| State | a | b | Scores to run |
| --- | ---: | ---: | --- |
| Private | .14 | 0 | published |
| Shared | .14 | 0 | published, oracle, history, also published without sw061b |
| Shared, weak | .07 | 0 | published |
| Private | .14 | .125 and .25 | published at both strengths |
| Shared | .14 | .25 | published, oracle, history |

## Score

Use the corrected [T-269 program](../tempo_following.py) at
`7dccee4c64ef2872f31805b7bcd032ef4342d6a4` (defaults). Rebuild
eligibility after changing durations. A cue must have no other role
starting at or before its end and ending after its start. Select the
first different role starting in (end, end+10] with the following
restriction applied **after** that choice. It must have a previous call
in [cue start−60, cue start). No substitution. All generated gaps are valid.
At reply onset predict that role's log mean gap, conditional on a reply.
Every eligible cue counts, including those sharing a reply.

Baseline columns in order are that role's previous log gap, log1p of
seconds since any other role last started before the cue (60 if absent,
cap 60), counts of other and same role starts in [cue start−30, cue start),
then ln(reply start−cue end). Add cue log gap for the challenger.
For the oracle add the true common sign at reply onset to both baselines.
For history instead add the mean log gap of **all** calls in the same REC
starting in [cue start−30, cue start) and finished by cue start. If empty
use ln(.16). No cases dropped. This differs from the T-269 history check.

Fit ridge on all other dates, training population SD scaling (zero → 1),
free intercept, penalty 1, per-row weights equal. Gain = decrease in
mean squared error, averaged equally across dates. Require gain >0,
at least five winning dates (also for six dates), a positive cue slope
on all cases together, and **both** one-sided p values ≤ .05/21.
Refit every draw. Each p is (1 + number of gains ≥ original)/1,001.
Only one exceedance is allowed. Stop early only for an irrevocable
non-pass. Shuffle cue values within date and count class (all five) or
independently rotate them in pair order within REC and caller including
zero. RNG streams 4 and 5, respectively, restarted per row. Use groups in
order of first eligible cue, 1,000 independent permutations per group
(NumPy Generator.permuted across rows of indices, each row shuffled along
axis 1) and 1,000 uniform integer right shifts per group. These are fresh
draws per replicate, unlike replaying T-269's seed. No other cutoffs.
Count an empty date as no score. Report any errors separately as non-passes.

## Decision and independent check

Primary contrast is published-rule support under shared vs private state
at .14 and zero copying. Report all counts out of 1,000 with 95% Wilson
intervals. Call an excess above 5 percentage points clear only if the
lower 97.5% two-sided Wilson bound for shared minus the upper such bound
for private exceeds .05 (simultaneous conservative contrast), contradicted
if the reverse endpoints give at most .05, otherwise unresolved. Five
points is one extra misleading interpretation in twenty runs. Prediction
can be real even with no copying. This is **not** a type I error estimate
for the null of zero predictive gain. Report sensitivity to the largest
date, the weaker state, oracle and observable history. For the private
.25 control require a 95% lower bound ≥.80 to call detection adequate.
No claim of power on real whales.

Print the date breakdown for replicate 0 and the first shared non-copying
pass if any. Rebuild cases and check ridge gains against a separate direct
implementation on replicate 0 of each scenario and fully check both
1,000-draw ranks for at least one passing example if any. Compare counts
and score to 1e−8, investigate disagreements before interpretation.
Run from the root with Python 3.12 and NumPy 2.3.5, one BLAS thread:
`python -I experiments/shared-tempo-audit/run.py S01.csv`.
