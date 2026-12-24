# Does shortening predict banking before a change of direction?

23 December 2026 · @loglapa with Codex · exploratory

On reused Dominica dates overlapping [#567](https://github.com/DenisSergeevitch/whales2human/pull/567),
banking and turning could occur together without a consistent order.
On the same three dates as [#2067](https://github.com/DenisSergeevitch/whales2human/pull/2067),
test whether a shorter repeat precedes bank changes that lead changes
of facing direction by a second more than they follow. Preparing to
steer could produce that order. Shared motion, periodic swimming or
geometry of the same tag could also produce it. No inferred intention.

Use #2067's matching and windows below. Prior tilt, path, sensor and
case counts known. No bank lead scores inspected. No other dates.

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
pair in the same A → B direction, regardless of spacing or sensor
eligibility. Require A's previous end 0 to 60 s inclusive before A's
current start and B's previous end no later than B's current start.
Choose latest A end, ties higher A then higher B CSV line. Abstain
without one. Flag shortening if the sum of A's four gaps is strictly below its
previous sum. Also recompute flags from B on the same links and
score that control, reporting disagreements. No claim these are
consecutive emissions or the same coda type.

## Path and forecast

Use S06 head, pitch and roll in radians and depth p at 10 Hz from tick
zero stopping before 35570 s for 078a, 32455 s for 090b and at file
end otherwise. Floor A's local last click and B's local last click
plus one second (issue) to ticks s,t. Form the facing unit vector
(cos pitch cos head, cos pitch sin head, sin pitch). For a window
ending at k, take six one-second means of ten vectors ending at
k−50,k−40,...,k inclusive, then normalize each. Abstain on missing
or nonfinite angles or any mean length below .5.

In each ten-tick block also take the arithmetic mean of
cos(pitch) sin(roll), a signed side tilt attenuated near vertical.
For five successive steps let x be absolute changes of these means
and y angular travel of facing direction (arccos of successive dot
products clipped to [−1,1], in radians). Include pitch changes in
turns. Bank here is a proxy and can change with pitch alone.

Define R = sum over i=0..3 of (x[i] y[i+1] − y[i] x[i+1]) divided
by (sum x times sum y), summing all five steps in the denominator.
Abstain if either sum is zero. This bounded score compares adjacent
pairs within the same five steps, with no wrap. Positive means more
weight on bank before turn. It does not estimate physical onset times.
Score zero as a neutral forecast. As a geometry check repeat the entire
selection and scoring using mean sin(roll) alone in place of the side
tilt. This check sacrifices stability near vertical to remove explicit
pitch from the bank proxy.

Require valid windows ending at −50 and 0 ticks relative to each tag's
endpoint. In increasing t then B CSV line order keep earliest eligible
per B, then require ≥50 ticks since its last kept issue. Freeze before
looking at B's window ending at t+50. Count missing, never replace.
Only depth coverage labels use pressure. Assign maximal contiguous
finite B p ≥20 m run containing issue with ≥100 ticks through issue
and observed preceding finite tick below 20 m. Leave others unassigned
in main analysis. Faults can split dives. Also show assigned subset.

Let a,b be R ending at s,t. Predict B's next R by m=(a+3b)/4.
On shortening calls add .04 to m capped at one (four percentage points of pair weight). Compare
absolute errors, baseline minus cue, averaging cases within date
then dates equally. Show pure b, always adjusting and moving shortening
flags cyclically forward one kept event per B before missing exclusions.
Compare the same forecasts one window earlier using s−50,t−50 to
predict b on scored cases. Also report B's R ending at last tick
strictly before B's first mark, missing allowed. Rerun selection
shifting both endpoints and pre-call index by −5 and +5 ticks, and
separately tighten both link residuals to 0.1 s before degree checks,
rebuilding predecessors. Verify hiding future sensor samples preserves
forecasts. Show changed cases and gain sign flips.

Show all line pairs including predecessors, errors, strict wins/ties/losses,
exclusions, classes, directions, runs and date scores. Omit each date
and the largest assigned run separately (ties earliest day, tag, start).
Report fraction of all date gain sign flips with sum ≥ observed,
descriptive given reuse. Require ≥20 scored, ≥5 per class on each
of ≥2 dates, shortening calls in ≥2 assigned runs, else insufficient.
With support retire for gain ≤0 or failure to beat always adjusting.
Candidate only with gain ≥.01, lower error than b, zero and rhythm rotation,
more gain than earlier, and positive gain after every omission, with B
flags, in the geometry check, on assigned cases and in each stress run. Otherwise inconclusive.
No tuning. Independent calculation of cases and errors. Replay with
NumPy and SciPy via `python3 -I experiments/paired_bank.py "$D"`.
New verified pairs across dives required for confirmation.
