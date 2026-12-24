# Does movement recover late after a more regular repeat?

24 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [#2123](https://github.com/DenisSergeevitch/whales2human/pull/2123),
movement could stay low throughout or briefly dip and return. A larger
share of changes late in the next five seconds separates these predictions
even at identical total activity. A [recount by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/2123#issuecomment-7996313308)
found that samples near calls may explain unconditional quieting.
So leave a gap before onset and check steps away from all marked calls.
Shared cycles and later calls could still mimic recovery. This differs
from [peak placement](../theories/failed/peak-placement.md) after buzzes.
Prior outcomes, 55 flags in 102 cases and review known. No late-share
scores seen. Reuse [links, classes and bursts](paired-quiet-plan.md).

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
For R(k) split 50 samples ending at tick k inclusive into two halves
of 25. For each half average the absolute differences of consecutive
three-axis acceleration magnitudes (24 steps). Exclude the step across
the split. R is the second mean divided by the sum of both means.
Abstain for zero sum, nonfinite or incomplete windows. This measures
timing, not a return to a specific level or swimming effort.

Set t=floor(10*(B end+1)). On each tag let j=ceil(10*(current start−.8))−1
using local seconds. Require a=R_A(jA), b=R_B(jB) and both R values
50 ticks earlier. Freeze before scoring y=R_B(t+50). Count missing
by class. History predicts m=.25+(a+3b)/8, halfway from equal halves
to a mixture weighted toward B. On regularizing calls raise m by .05.
Compare absolute error to history, constant .5, b alone, always raising,
cyclically moving regularizing flags forward one eligible case per B
and applying the increase to the opposite class instead. Sort by t then
B line, rotate before missing exclusions. Use earlier R values with
the same rules to predict b as a pre-call control only.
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
B flags, shifting t and both j by ±5 ticks separately, .1 s link
residual limit rebuilding links, and Euclidean lengths of vector
differences instead of changes of magnitude. Report membership and
gain sign changes. No tuning.

## Samples around calls

In a retrospective diagnostic only, start with main scored cases.
On each tag mask steps whose midpoint (later tick minus .5)/10 lies
in any closed interval from TsTo−.8 to TsTo+Duration+.8 for all
S19A rows on that tag regardless of role. Require ≥8 remaining steps
per half of each of the five windows (including earlier histories),
recompute means and R, drop invalids. Keep flags, rotations and burst
IDs fixed. Report losses by class and compare masked and original
errors on identical retained calls. Later annotations cannot enter
the main forecasts. Absence of marks does not establish silence.

Require ≥20 scored bursts, ≥5 scored calls per class on each of
≥2 dates and regularizing calls in ≥2 assigned runs, else insufficient.
With support retire if gain ≤0 or cue fails to beat always raising.
Candidate only if gain ≥.01, greater than pre-call gain, lower error
than .5, b, complement and rotation, positive gain in each date and
largest-run omission, assigned subset, alternative weightings, reruns
and phase check below, and positive masked gain across ≥2 retained
dates combined. Otherwise inconclusive. Independently check arithmetic.
Replay with NumPy and SciPy via
`python3 -I experiments/paired_rebound.py "$D"`. Confirmation needs new
paired continuous sound, synced depth and acceleration with verified
caller identity and direct arrivals across dives.

## Depth check

Within assigned cases split each B run by sign of p(t)−p(t−50)
(positive, zero, negative). Keep cells containing both classes among
scored calls. Compare errors under the main burst and date weights on
their union. Also show each cell and counts. Require positive gain
in this union on at least two represented dates combined (each date
need not win) for candidate status. Sparse coverage cannot override
retirement. No pressure interpolation or matching across runs.

## Cutoff

With retrospective links and labels held fixed, verify forecasts from
histories ending at j alone and after changing B acceleration from t
inclusive. No later marks enter the main history or prediction given
these links. Rotation and masking are offline comparisons. This cannot
validate prospective link selection or the order of sound and motion.
Report R_B(t) separately for context only.
