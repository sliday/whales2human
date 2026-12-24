# Does a shorter repeat predict copying a change in vertical speed?

23 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [#2091](https://github.com/DenisSergeevitch/whales2human/pull/2091)
and overlapping [#599](../theories/failed/pace-adjustment.md)
and [#227](../theories/failed/vertical-pace.md), a caller A descending
faster than B but slowing down separates two explanations. Matching
speeds predicts speeding up, copying the change predicts slowing down.
If shortening marks a coordinated maneuver, B may follow the change.
Shared dive phase, ordinary persistence and pressure error are rivals.
Previous movement results including depth directions, bursts and 39 of
102 shorter flags known. No scoring of this forecast. Reuse the
[previous linkage, weights and phase check](https://github.com/loglapa/whales2human/blob/3cad38cde/experiments/paired-reversal-plan.md).

## Frozen cohort

Use the [paired swing files](README.md#paired-swing) flat in D, verifying
[Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) and
[Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) against
inputs.sha256 and recipient-pace.sha256 as in [the scorer](paired_swing.py).
All views including S01, excerpts and reannotations stay together by date.
No training, reservation or independent test. Prior results above known.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available
in these inputs. Treat B's local mark as a timing proxy only. No hearing,
causal order or identified listener claim.

For each linked five-click pair find the previous linked five-click
pair in the same A → B direction, regardless of sensor
eligibility. Require A's previous end 0 to 60 s inclusive before A's
current start and B's previous end no later than B's current start.
Choose latest A end, ties higher A then higher B CSV line.
Abstain without a predecessor. Span is the sum of four gaps. Flag shorter
when previous span minus current span exceeds .004 seconds, allowing
one millisecond per gap. Other cases are controls. Compare B flags on
the same links. Call boundaries, censoring, echo and silent gaps remain
uncertain. Test only the retrospective annotations.

## Forecast

Use S06 pressure p in metres at 10 Hz from tick zero, stopping before
tick 355700 for 078a and 324550 for 090b, otherwise at file end.
At k let d(k) be the trailing five-sample median including k as in
[paired descent](paired_descent.py). Downward speed V(k) is
(d(k)−d(k−50))/5 m/s. Require all 55 pressure samples finite and
present. Floor ten times A end and ten times (B end plus one second)
to ticks s,t. Require a=V_A(s), b=V_B(t) and both speeds 50 and
100 ticks earlier. Freeze before checking y=V_B(t+50). Count missing
by class. Report B speed ending at the last tick strictly before
its first mark separately. No outlier censoring.

Let h be one quarter of a minus one quarter of A's speed 50 ticks
earlier. History predicts b+h/2 (same history with half the proposed
weight regardless of sound). Cue predicts b+h on shorter calls and b
otherwise. Compare absolute errors in m/s, also against b alone,
always b+h, copying speed level b+(a−b)/4 only on shorter calls
(else b), and cyclically moving shorter flags forward one eligible
case per B before missing exclusions. Sort by t then B line. Score
the same forecasts 50 ticks earlier predicting b. Show the shorter
subset with h and a−b strictly opposite in sign separately. No
minimum support for this diagnostic.
Group eligible issues per B into bursts by chaining successive gaps
strictly below 50 ticks. Keep burst IDs fixed in subsets. Average errors
within burst, then within date, then equally across dates with data.
Gain is history error minus cue error. Also show equal cases within date
and first eligible per burst only. Mark depth groups by maximal finite
B p ≥20 m runs at issue with ≥100 ticks through issue and a preceding
finite tick below 20 m. Report assigned subset and omit largest assigned
run (most scored, tie earliest tag then start). Runs may split a dive.

Show lines and prior lines, classes, losses, errors, directions, runs,
dates, wins/ties/losses, each date omission and fraction of all date
gain sign flips at least as large as observed (descriptive). Verify
hiding future sensor samples leaves forecasts unchanged. Rerun with
B flags, both endpoints and pre-mark index shifted ±5 ticks separately,
.1 s clock residual limit rebuilding links, and ordinary least squares slopes
over 51 consecutive raw samples ending at k against time in seconds instead of median speeds (require all 51 finite). Report membership and
gain sign changes. No tuning.

Require ≥20 scored bursts, ≥5 scored calls of each class on each of
≥2 dates and shorter cases in ≥2 assigned runs. Otherwise insufficient.
With support retire if gain ≤0 or cue fails to beat b alone.
Candidate only if gain ≥.005 m/s, greater than earlier gain, lower error than
always b+h, speed level and rotation, and positive gains in every omission, assigned subset,
weighting and rerun above, including the phase check below. Otherwise inconclusive. Independently check
the arithmetic. Replay with NumPy and SciPy using
`python3 -I experiments/paired_speed_change.py "$D"`. Confirmation requires new
paired continuous audio, synchronized sensors and verified caller and
arrival times across dives.

## Depth check

Within assigned cases split each B run by sign of p(t)−p(t−50)
(positive, zero, negative). Keep cells containing both classes among
scored calls. Compare errors under the main burst and date weights on
their union. Also show each cell and counts. Require positive gain
in this union on at least two represented dates combined (each date
need not win) for candidate status. Sparse coverage cannot override
retirement. No pressure interpolation or matching across runs.
