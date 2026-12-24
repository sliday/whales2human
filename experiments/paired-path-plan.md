# Does a longer repeat predict a less direct change in orientation?

23 December 2026 · @loglapa with Codex · exploratory

On the same Dominica dates as [paired swing](../theories/failed/paired-swing.md)
and [#2043](https://github.com/DenisSergeevitch/whales2human/pull/2043),
a whale might scan back and forth without turning farther or aligning
two motion sensors. Unlike [turn reversal](../theories/failed/turn-reversal.md)
we test net versus total angular travel within a future window, including
vertical movement of the body axis. If stretching a repeated five-click
call marks reorientation, predict more retracing after lengthening.
Ongoing joint maneuvers and ordinary oscillation are rivals. This
measures facing direction, not a spatial track.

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

Use the same 2015 cohort only. Prior posture, acceleration, sensor
overlap and depth results known. In an annotation-only check 4, 59
and 39 links had a predecessor. No path outcomes inspected.

For each linked five-click pair find the previous linked five-click
pair in the same A → B direction, regardless of spacing or sensor
eligibility. Require A's previous end 0 to 60 s inclusive before A's
current start and B's previous end no later than B's current start.
Choose latest A end, ties higher A then higher B CSV line. Abstain
without one. Flag stretch if the sum of A's four gaps exceeds its
previous sum. Also recompute flags from B on the same links and
score that control, reporting disagreements. No claim these are
consecutive emissions or the same coda type.

## Path and forecast

Use S06 head and pitch in radians and depth p at 10 Hz from tick
zero stopping before 35570 s for 078a, 32455 s for 090b and at file
end otherwise. Floor A's local last click and B's local last click
plus one second (issue) to ticks s,t. Form the facing unit vector
(cos pitch cos head, cos pitch sin head, sin pitch). For a window
ending at k, take six one-second means of ten vectors ending at
k−50,k−40,...,k inclusive, then normalize each. Abstain on missing
or nonfinite angles or any mean length below .5. Compute angles in
degrees via arccos of dot clipped to [−1,1]. For total L of five
successive angles and endpoint angle D use R = (L−D)/(L+5°),
regularizing nearly stationary windows with one degree per step.
A direct rotation scores zero. Retracing or curved paths score higher.

Require valid windows ending at −50 and 0 ticks relative to each tag's
endpoint. In increasing t then B CSV line order keep earliest eligible
per B, then require ≥50 ticks since its last kept issue. Freeze before
looking at B's window ending at t+50. Count missing, never replace.
Only depth coverage labels use pressure. Assign maximal contiguous
finite B p ≥20 m run containing issue with ≥100 ticks through issue
and observed preceding finite tick below 20 m. Leave others unassigned
in main analysis. Faults can split dives. Also show assigned subset.

Let a,b be R ending at s,t. Predict B's next R by m=(a+3b)/4.
On stretch calls move one fifth toward one, m+.2(1−m). Compare
absolute errors, baseline minus cue, averaging cases within date
then dates equally. Show pure b, always adjusting and moving stretch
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
of ≥2 dates, stretch calls in ≥2 assigned runs, else insufficient.
With support retire for gain ≤0 or failure to beat always adjusting.
Candidate only with gain ≥.01, lower error than b and rhythm rotation,
more gain than earlier, and positive gain after every omission, with B
flags, on assigned cases and in each stress run. Otherwise inconclusive.
No tuning. Independent calculation of cases and errors. Replay with
NumPy and SciPy via `python3 -I experiments/paired_path.py "$D"`.
New verified pairs across dives required for confirmation.
