# Does a shorter repeat predict more back-and-forth movement?

23 December 2026 · @loglapa with Codex · exploratory

On the three spent Dominica dates of [#2088](https://github.com/DenisSergeevitch/whales2human/pull/2088),
persistence of axes lost to always adjusting but looked stronger during
pressure runs. Continuing straight and repeatedly reversing along the
same axis give identical axis scores. If a faster rendition accompanies
a shift toward oscillating motion, expect more opposed successive changes
on B after A shortens its five-click span relative to its own preceding
call. Test beyond ongoing movement on both tags and compare both classes
in the same depth run and direction of travel. Dive phase, noise and
tag rotation can mimic alternation. No assumption of identical call type
or of known stroke frequency. Prior motion results known. No alternation
outcomes inspected. Reuse the [link and burst rules](https://github.com/loglapa/whales2human/blob/4c79bf227/experiments/axis-memory-plan.md).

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

Use S06 acceleration A and pressure p at 10 Hz from tick zero, stopping
before tick 355700 for 078a and 324550 for 090b, otherwise at file end.
Define P(k) for a window of 50 samples ending at tick k inclusive, take five
successive one-second mean vectors and their four consecutive changes.
For neighboring changes u,v sum squared lengths of u−v over the three
pairs. Divide by twice the sum over pairs of (|u|²+|v|²). This gives
zero for a steady ramp and one for equal alternating steps. Abstain for
nonfinite or incomplete windows and zero denominator. This measures
acceleration patterns in the tag frame, not a reversal of travel.
Floor ten times A end and ten times (B end plus one second) to s,t.
Require a=P_A(s), b=P_B(t) and both scores 50 ticks earlier. Freeze
all eligible forecasts before checking y=P_B(t+50). Count missing
by class. Report B alternation ending at the last tick strictly before
its first mark separately. History predicts m=(a+3b)/4. On shorter calls
close one fifth of the distance to perfect alternation, m+.2(1−m).
Compare absolute error to history, b alone, constant .5, always raising
and cyclically moving shorter labels forward one eligible case per B
before missing exclusions. Sort by t then B line. Score the same
forecasts one block earlier predicting b as a check for ongoing motion.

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
.1 s clock residual limit rebuilding links, and ten half-second means
instead of five one-second means (eight adjacent pairs). Report membership and
gain sign changes. No tuning.

Require ≥20 scored bursts, ≥5 scored calls of each class on each of
≥2 dates and shorter cases in ≥2 assigned runs. Otherwise insufficient.
With support retire if gain ≤0 or cue fails to beat always raising.
Candidate only if gain ≥.01, greater than earlier gain, lower error than
b, .5 and rotation, and positive gains in every omission, subset,
weighting and rerun above, including the phase check below. Otherwise inconclusive. Independently check
the arithmetic. Replay with NumPy and SciPy using
`python3 -I experiments/paired_reversal.py "$D"`. Confirmation requires new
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
