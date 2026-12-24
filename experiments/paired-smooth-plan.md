# Does a quick repeat predict smoother movement?

23 December 2026 · @loglapa with Codex · exploratory

On the same Dominica dates as [#2072](https://github.com/DenisSergeevitch/whales2human/pull/2072)
and [#2033](https://github.com/DenisSergeevitch/whales2human/pull/2033),
movement might vary less within each second even if it is spread evenly
across seconds. Unlike [sudden movement](../theories/failed/sudden-move.md)
and [delayed spikes](../theories/failed/delayed-motion.md) use no spike
threshold. If a near repeat accompanies settling into smooth motion,
expect a smaller fraction of acceleration variance within seconds on B.
Ongoing joint activity, cycle phase, tag shifts and noise are rivals.
This ratio cannot establish a reduction in absolute effort.

Reuse #2072 links and dates below. Prior movement outcomes known.
Annotation check only for this contrast. Of 4, 59 and 39 links with
a predecessor, 2, 45 and 31 are quick before spacing. No variance
fraction scored. Exclude other dates.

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
without one. Flag quick if A's current start minus previous end is
strictly below five seconds, the forecast horizon. Also recompute
flags from B on the same links and score that control, reporting
disagreements. No assumption of silence between marks, consecutive
emissions or a common coda type.

## Forecast and checks

Use S06 three-column A acceleration and depth p at 10 Hz from tick
zero stopping before 35570 s for 078a, 32455 s for 090b and at file
end otherwise. Floor A's local last click and B's local last click
plus one second (issue) to ticks s,t. For the 50 samples ending at
k inclusive compute T, the sum of squared Euclidean distances of
vectors from their window mean. Divide into five successive blocks
of ten samples. Sum squared distances to each block's own mean across
all 50 samples to get W. Use R=W/T. Abstain on nonfinite acceleration
or T=0. Constant per-second vectors with distinct means give zero,
equal means with variation give one. Multiplying the signal by a
constant nonzero scale leaves R unchanged. As an orientation control
rerun the whole analysis on scalar vector lengths instead, which
removes the effect of a pure rotation at constant magnitude. Also
score constant .5 for the primary measure.

Require valid windows ending at −50 and 0 ticks relative to each tag's
endpoint. In increasing t then B CSV line order keep earliest eligible
per B, then require ≥50 ticks since its last kept issue. Freeze before
looking at B's window ending at t+50. Count missing, never replace.
Only depth coverage labels use pressure. Assign maximal contiguous
finite B p ≥20 m run containing issue with ≥100 ticks through issue
and observed preceding finite tick below 20 m. Leave others unassigned
in main analysis. Faults can split dives. Also show assigned subset.

Let a,b be R ending at s,t. Predict B's next R by m=(a+3b)/4.
On quick calls predict .8m, shrinking the fraction by a fifth. Compare
absolute errors, baseline minus cue, averaging cases within date
then dates equally. Show pure b, always adjusting and moving quick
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
of ≥2 dates, quick calls in ≥2 assigned runs, else insufficient.
With support retire for gain ≤0 or failure to beat always adjusting.
Candidate only with gain ≥.01, lower error than b, .5 and rhythm rotation,
more gain than earlier, and positive gain after every omission, with B
flags, in the orientation control, on assigned cases and in each stress run. Otherwise inconclusive.
No tuning. Independent calculation of cases and errors. Replay with
NumPy and SciPy via `python3 -I experiments/paired_smooth.py "$D"`.
New verified pairs across dives required for confirmation.
