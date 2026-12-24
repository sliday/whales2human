# Does keeping the longest gap in place predict delayed following?

24 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [#1694](../theories/failed/recipient-depth-trend.md)
and [#2661](https://github.com/DenisSergeevitch/whales2human/pull/2661),
test whether B trails A during sustained coordination. When the longest
pause stays in the same position, forecast using A's displacement
one window earlier. If A just reversed, this and following A's latest
motion pull in opposite directions. Unlike [scheduled copy](../theories/failed/scheduled-copy.md)
the forecast time stays fixed and only A's history moves. A smoother
earlier measurement could help even without the cue, so compare to
always using it. B's persistence and shared dive phase are rivals.
Prior results known. [#2645](https://github.com/DenisSergeevitch/whales2human/pull/2645)
already counted position changes and tested bending. [#2661](https://github.com/DenisSergeevitch/whales2human/pull/2661)
exposed the baseline and target. No new delayed forecasts scored.
Reuse [#2123 linkage](paired-quiet-plan.md).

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
Abstain without a predecessor. Flag repeat if the position of the
largest of A's four gaps is the same as on the predecessor, taking
the earliest tied position on each. Other
calls are controls. Compare B flags separately. No assumption of
consecutive emissions, silence or identical type.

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
and a0, b0 at 50 ticks earlier plus a00 at jA−100.
Freeze before checking y=D_B(t+50).
Count missing by class. Report D_B(t) separately. Verify predictions
from histories through j alone and after hiding B pressure from t
inclusive with retrospective links fixed. No later calls enter the
main forecast. History predicts m=(a+3b)/4.
On repeat replace a with a0, giving (a0+3b)/4. No fitting.
Compare absolute error in metres to history, b, zero, always using a0,
cyclically moving flags forward one eligible case per B and applying
the replacement on the opposite class instead. Sort by t then B line,
rotate before missing exclusions. For the pre-call control use
(a0+3b0)/4 and (a00+3b0)/4 under the same rules to predict b.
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
B flags, t shifted by ±5 ticks, both j shifted by ±5 ticks (four
separate runs), .1 s link residual limit rebuilding links and one-second
means instead of medians. Report membership and gain sign changes.

Require ≥20 scored bursts, ≥5 calls per class on each of ≥2 dates,
repeats in ≥2 assigned runs, else insufficient. With support retire
if gain ≤0 or cue fails to beat always using a0. Candidate only
if gain ≥5% of history error and greater than pre-call gain, error
below b, zero, rotation and complement and positive gains in every
omission, assigned subset, alternative weighting, rerun and phase check
below. Otherwise inconclusive. No tuning. Independent arithmetic check.
Replay with NumPy and SciPy via
`python3 -I experiments/paired_delay.py "$D"`. Confirmation requires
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

## Contradictory predictions

Separate cases where the two A windows would pull B's forecast
in opposite directions relative to persistence, (a0−b)(a−b)<0,
from all others. Show counts and weighted errors with burst IDs fixed.
Require both classes and positive gain on the opposing subset for
a candidate. As an eighth sensitivity use the average (a+a0)/2
instead of a0 in the replacement forecast and analogously for
the pre-call replacement. This tests whether smoothing helps.
