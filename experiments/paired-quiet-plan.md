# Does a more regular repeat predict quieter movement?

23 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [#2096](https://github.com/DenisSergeevitch/whales2human/pull/2096)
and [#2079](https://github.com/DenisSergeevitch/whales2human/pull/2079),
a quieter tag could have exactly the same fraction of variation within
seconds. If settling into a regular rhythm accompanies less agitation,
expect smaller absolute fluctuations in acceleration magnitude after
the gaps even out. Pure rotation at fixed magnitude cannot do this.
As in [stillness](../theories/current/stillness.md), an equal or larger
gain before the call would favor shared activity. Compare a strictly
pre-call target and vector changes that also reflect rotation. Previous
pressure, movement and link results known. No new outcome scores seen.
Reuse [#2091 linkage, bursts and phase check](https://github.com/loglapa/whales2human/blob/3cad38cde/experiments/paired-reversal-plan.md).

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
Abstain without a predecessor. Compute irregularity as (largest minus
smallest gap) divided by sum of gaps. Flag regularizing if strictly
lower than on the preceding linked call. Cross multiply exact decimal
values. Other calls are controls. Compare B flags on the same links.
No assumption of silence, consecutive emissions or common call type.

## Forecast

Use S06 acceleration A and pressure p at 10 Hz from tick zero, stopping
before tick 355700 for 078a and 324550 for 090b, otherwise at file end.
Q(k) uses 50 samples ending at tick k inclusive. Take the Euclidean
length of each three-axis acceleration vector and average the absolute
differences of consecutive lengths (49 steps, native units per step).
Abstain if incomplete or nonfinite. Zero is valid. This is a tag measure,
not energy use or verified swimming effort.

Floor ten times A end and ten times (B end plus one second) to s,t.
Require a=Q_A(s), b=Q_B(t). For each tag let j be the last tick
strictly before its own first mark of the current call. Also require
Q(j−50) and Q(j) on each. Freeze before checking y=Q_B(t+50).
Count missing by class. History predicts m=(a+3b)/4. On regularizing
calls predict .8m instead. Compare absolute errors to history, b alone,
always .8m, cyclically moving regularizing flags forward one eligible
case per B before missing exclusions and applying the cut to the
complement instead. Sort by t then B line. Replay the same rules using
each tag's Q(j−50) as history and Q_B(j) as outcome. This negative
control uses labels from the later call and never enters the forecast.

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
.1 s clock residual limit rebuilding links, and mean Euclidean lengths of the 49 vector differences
instead of differences of lengths. Report membership and
gain sign changes. No tuning.

Require ≥20 scored bursts, ≥5 scored calls of each class on each of
≥2 dates and regularizing cases in ≥2 assigned runs. Otherwise insufficient.
With support retire if gain ≤0 or cue fails to beat always cutting.
Candidate only if gain ≥5% of history error, greater than earlier gain, lower error than
b, complement and rotation, and positive gains in every omission, subset,
weighting and rerun above, including the phase check below. Otherwise inconclusive. Independently check
the arithmetic. Replay with NumPy and SciPy using
`python3 -I experiments/paired_quiet.py "$D"`. Confirmation requires new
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
