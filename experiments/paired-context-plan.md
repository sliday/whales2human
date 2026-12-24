# Do closely spaced calls predict a stronger match to A's vertical pace?

24 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [#2668](https://github.com/DenisSergeevitch/whales2human/pull/2668),
86 of 102 longer windows contained another mark. Move the question
to context observable before the forecast. If repeated signals help
coordinate travel, B should track A's prior displacement more closely
after two nearby linked calls than after a single mark. Compare
with B's own persistence and always giving A the higher weight.
[#1694](../theories/failed/recipient-depth-trend.md) tested trend
copying, [#2014](../theories/failed/paired-response.md) tested a
role change and pitch. Here the same A retains the floor in the
linked annotations, even if other marks intervene. Shared motion
within a bout could mimic following. Earlier outcomes including
[#2665](https://github.com/DenisSergeevitch/whales2human/pull/2665)
known. No new scores viewed. Reuse [#2123 linkage](paired-quiet-plan.md).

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

Keep every linked five-click pair, including the 21 without a
predecessor in #2668. Flag if any other linked five-click pair in
the same A → B direction began strictly earlier and at most five
seconds before this start on BOTH clocks and ended on each tag no
later than the respective new start. Ignore predecessor sensor
availability. Report the latest qualifying A start, ties higher A
then B line. Others are controls, not inferred silence. Annotation
counts using CSV duration for 3/5/10/20 second screens were 2/0/0,
2/33/30, 3/53/34 and 4/57/37 by date. Five seconds is the shortest
with both classes well represented on two dates, matching the
forecast length. Use gap-derived ends for scoring. No other threshold
tested on outcomes.

## Forecast

Use 10 Hz S06 pressure in metres via [s06](../tools/s06.md) with
faults and end repairs. Intersect with [deployment intervals](behaviour-labels/deployments.csv)
in order 078a [0,35538), 078c [0,36143), 090a [0,36851), 090b
[0,32423), 091a [0,31504), 091b [5373,29500) seconds. Preserve raw
indices. Reject windows crossing the 6432 s 091a or 16346 s 078c
break by setting that tick missing. Use local coda clocks per
[clock review](../theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
No inferred shift across files.

For a 50-sample window ending at tick k inclusive, take five successive
one-second median depths d0 through d4. Take D(k)=d4−d0, signed displacement
in metres, positive down over four seconds between median centres.

Abstain on incomplete or nonfinite windows. Zero is valid.

Use exact decimal timestamps. Set t=floor(10*(B end+1)) and on each
tag j=ceil(10*(current start−.8))−1. Require a=D_A(jA), b=D_B(jB)
and both scores 50 and 100 ticks earlier. Freeze before y=D_B(t+50).
Count missing by class. Report D_B(t) separately. Verify predictions
from histories through j alone and after hiding B pressure from t
inclusive with retrospective links fixed. No later calls enter the
main forecast.
History predicts (a+7b)/8, a modest move toward A's pace.
On flagged calls double A's weight to predict (a+3b)/4. Compare
absolute errors in metres to history, b, zero, always doubling,
cyclically moving flags forward one eligible case per B and doubling
on the opposite class. Sort by t then B line, rotate before missing
exclusions. For a control before both starts, use scores 100 ticks
earlier and the same flags to predict D_B(jB−50). The main histories
can include the first call. No fit.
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
A-only and B-only predecessor timing separately (keep links fixed), t shifted by ±5 ticks, both j shifted by ±5 ticks (four
separate runs), .1 s link residual limit rebuilding links and one-second
means instead of medians. Report membership and gain sign changes.

Require ≥20 scored bursts, ≥5 calls per class on each of ≥2 dates,
flags in ≥2 assigned runs, else insufficient. With support retire
if gain ≤0 or cue fails to beat always doubling. Candidate only
if gain ≥5% of history error and greater than pre-call gain, error
below b, zero, rotation and complement and positive gains in every
omission, assigned subset, alternative weighting, rerun and phase check
below. Otherwise inconclusive. No tuning. Independent arithmetic check.
Replay with NumPy and SciPy via
`python3 -I experiments/paired_context.py "$D"`. Confirmation requires
continuous paired raw sound, synced depth, verified identity and
direct arrivals across multiple new dives.

## Depth check

Within assigned cases split each B run by sign of p(t)−p(t−50)
(positive, zero, negative). Keep cells containing both classes among
scored calls. Compare errors under the main burst and date weights on
their union. Also show each cell and counts. Require positive gain
in this union on at least two represented dates combined (each date
need not win) for candidate status. Sparse coverage cannot override
retirement. No pressure interpolation or matching across runs.

## Intervening marks

After scoring split by any other S19A start on B in (t/10,t/10+5]
seconds, all roles and counts. Report counts and weighted errors in
each with burst IDs fixed. This descriptive split never gates predictions.
Also report on flagged cases whether any other B mark starts strictly
between the selected predecessor start and current start. A gap in
annotations cannot establish silence.
