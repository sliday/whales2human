# Does a shorter five-click call predict more tilting within a turn?

23 December 2026 · @loglapa with Codex · exploratory

On the same Dominica dates as [#2052](https://github.com/DenisSergeevitch/whales2human/pull/2052),
a recipient could tilt more instead of steering sideways while keeping
the same directness of turn. [T-1547](../theories/failed/coda-1547.md)
tested leaving an animal's own recent plane. Here the reference is
gravity. If shortening accompanies preparation to change depth, expect
more of B's angular travel to go into changes in elevation. Ongoing
joint activity could account for it. No prediction of ascent versus
descent or horizontal displacement.

Reuse the #2052 linkage, windows and date grouping below. Prior path,
depth, sensor and call counts known, including the influential March 19
case. The new tilt share has not been scored. Exclude all other dates.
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

Use S06 head and pitch in radians and depth p at 10 Hz from tick
zero stopping before 35570 s for 078a, 32455 s for 090b and at file
end otherwise. Floor A's local last click and B's local last click
plus one second (issue) to ticks s,t. Form the facing unit vector
(cos pitch cos head, cos pitch sin head, sin pitch). For a window
ending at k, take six one-second means of ten vectors ending at
k−50,k−40,...,k inclusive, then normalize each. Abstain on missing
or nonfinite angles or any mean length below .5.
For each normalized mean calculate elevation by arcsin of its clipped
vertical component. Let V be the sum of absolute changes in elevation
over the five steps, L the sum of the five angles between successive
vectors (arccos of dot). Clip inputs to [−1,1] and use degrees.
Use R = (V+2.5)/(L+5), adding five degrees split equally between
tilt and other movement to draw tiny turns toward .5. R near one
means primarily tilt, near zero primarily horizontal turning. This
ratio does not decompose the arc additively into pitch and yaw.
Also score constant .5 on the same cases as a check on persistence.

Require valid windows ending at −50 and 0 ticks relative to each tag's
endpoint. In increasing t then B CSV line order keep earliest eligible
per B, then require ≥50 ticks since its last kept issue. Freeze before
looking at B's window ending at t+50. Count missing, never replace.
Only depth coverage labels use pressure. Assign maximal contiguous
finite B p ≥20 m run containing issue with ≥100 ticks through issue
and observed preceding finite tick below 20 m. Leave others unassigned
in main analysis. Faults can split dives. Also show assigned subset.

Let a,b be R ending at s,t. Predict B's next R by m=(a+3b)/4.
On shortening calls move one fifth toward one, m+.2(1−m). Compare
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
Candidate only with gain ≥.01, lower error than b, .5 and rhythm rotation,
more gain than earlier, and positive gain after every omission, with B
flags, on assigned cases and in each stress run. Otherwise inconclusive.
No tuning. Independent calculation of cases and errors. Replay with
NumPy and SciPy via `python3 -I experiments/paired_plane.py "$D"`.
New verified pairs across dives required for confirmation.
