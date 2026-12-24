# Do quick repeats predict persistence of movement axes?

23 December 2026 · @loglapa with Codex · exploratory

On the same three spent Dominica dates as [#2079](https://github.com/DenisSergeevitch/whales2human/pull/2079),
a quick repeat might accompany sustained stroking in the same directions
even when its speed or amplitude changes. A smooth turn could still change
those axes. Unlike [#1891](../theories/failed/motion-axis.md), changing
from one line to a perpendicular one counts as complete loss even if
both windows are perfectly linear. Require improvement beyond both tags'
recent persistence and misplaced labels. Shared activity or tag motion
can mimic persistence. #2079 discarded 34 quick cases and no slow ones.
Include overlapping forecasts and weight bursts equally within date.
Previous motion results and class counts known. No axis continuity scored.
A Dryad and DataCite metadata screen has yet to establish a new verified pair.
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
Choose latest A end, ties higher A then higher B CSV line. Abstain
without one. Flag quick if A's current start minus previous end is
strictly below five seconds, the forecast horizon. Also recompute
flags from B on the same links and score that control, reporting
disagreements. No assumption of silence between marks, consecutive
emissions or a common coda type.

## Forecast

Use S06 acceleration A and pressure p at 10 Hz from tick zero, stopping
before tick 355700 for 078a and 324550 for 090b, otherwise at file end.
At tick k take two adjacent 50-sample blocks ending at k−50 and k
inclusive. In each block form the 49 successive vector differences D
and normalize DᵀD by its Frobenius norm. Persistence P(k) is the sum
of entrywise products of these two normalized matrices, from 0 to 1.
Unchanged axes and relative energies give one even if overall energy
changes. A fixed rotation of the tag frame leaves P unchanged.
Abstain for missing, nonfinite or zero energy blocks.

Floor ten times A end and ten times (B end plus one second) to s,t.
Require a=P_A(s), b=P_B(t) and both scores 50 ticks earlier. Freeze
all eligible forecasts before checking y=P_B(t+50). Count missing
by class. Report B persistence ending at the last tick strictly before
its first mark separately. History predicts m=(a+3b)/4. On quick calls
close one fifth of the distance to perfect persistence, m+.2(1−m).
Compare absolute error to history, b alone, constant .5, always raising
and cyclically moving quick labels forward one eligible case per B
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
.1 s clock residual limit rebuilding links, and centered raw blocks
instead of differences (subtract block means). Report membership and
gain sign changes. No tuning.

Require ≥20 scored bursts, ≥5 scored calls of each class on each of
≥2 dates and quick cases in ≥2 assigned runs. Otherwise insufficient.
With support retire if gain ≤0 or cue fails to beat always raising.
Candidate only if gain ≥.01, greater than earlier gain, lower error than
b, .5 and rotation, and positive gains in every omission, subset,
weighting and rerun above. Otherwise inconclusive. Independently check
the arithmetic. Replay with NumPy and SciPy using
`python3 -I experiments/axis_memory.py "$D"`. Confirmation requires new
paired continuous audio, synchronized sensors and verified caller and
arrival times across dives.
