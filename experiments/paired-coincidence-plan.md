# Does an opening slowdown predict acceleration changes timed with turning?

23 December 2026 · @loglapa with Codex · exploratory

On the same Dominica dates as [#2033](https://github.com/DenisSergeevitch/whales2human/pull/2033),
movement could spread through time without acceleration and rotation
peaking together. If a stretched opening precedes a coordinated maneuver,
expect greater overlap between the times of acceleration changes and
changes in magnetic direction on B, beyond what their separate time
profiles imply. [Two sensors](../theories/failed/second-sensor.md)
tested late pitch crossings, [motion links](../theories/failed/motion-links.md)
used other motion summaries and [#2042](https://github.com/DenisSergeevitch/whales2human/pull/2042)
checks angular jumps. We predict excess same-second overlap against
all cyclic alignments. Shared tag rotation can move both signals even
without propulsion. Neither channel proves active steering.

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
even outside the clock window. Keep five clicks. Class slow if gap two on A
exceeds gap one, otherwise regular.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available
in these inputs. Treat B's local mark as a timing proxy only. No hearing,
causal order or identified listener claim.

Keep the #2033 split and cue. Prior acceleration evenness, posture,
case counts and run labels known. No joint overlap outcomes inspected.
Exclude other dates and uncertain overlaps.

## Movement and forecast

Use S06 A and M three-axis vectors and depth p at 10 Hz from
tick zero stopping before 35570 s for 078a, 32455 s for 090b and at
file end otherwise. Floor A's local last click and B's local last click
plus one second (issue) to ticks s,t. Each five-second window ending
at k covers k−50 through k. For each of 50 steps take Euclidean
length of change in acceleration and separately Euclidean length of
change in the unit magnetic vector (normalize each sample first).
For each channel sum successive groups of ten steps then divide by
the channel's total to give five shares. Abstain on nonfinite vectors,
zero magnetic norm or zero total in either channel.

For shift j sum the smaller of acceleration share i and magnetic
share (i−j) modulo five over i=0..4, giving overlap O(j). Target
C = O(0) minus the mean of O(0)..O(4). Identical flat profiles give
zero. A common isolated burst gives .8. As a timing control repeat
with O(1) replacing the first term for all windows, preserving the mean.

Require valid windows ending at −50 and 0 ticks relative to each tag's
endpoint. In increasing t then B CSV line order keep earliest eligible
per B, then require ≥50 ticks since its last kept issue. Freeze before
looking at B's window ending at t+50. Count missing, never replace.
Only depth coverage labels use pressure. Assign maximal contiguous
finite B p ≥20 m run containing issue with ≥100 ticks through issue
and observed preceding finite tick below 20 m. Leave others unassigned
in main analysis. Faults can split dives. Also show assigned subset.

Let a,b be C ending at s,t. Predict B's next C by m = (a+3b)/4
for shared motion and persistence. On slow calls alone add .02
(two percentage points of overlap, a modest shift), capped at .8.
Compare absolute errors, baseline minus cue, averaging cases within
date then dates equally. Show pure b, always adding with same cap,
and moving slow flags cyclically forward one kept event per B before
missing exclusions. Compare the same forecasts one window earlier
using s−50,t−50 to predict b on scored cases. Also report B's C
ending at last tick strictly before B's first mark, missing allowed.
Rerun selection shifting both endpoints and pre-call index by −5 and
+5 ticks, and separately tighten both link residuals to 0.1 s before
degree checks. Verify hiding future sensor samples preserves forecasts.
Show changed cases and gain sign flips.

Show all line pairs, errors, strict wins/ties/losses, exclusions,
classes, directions, runs and date scores. Omit each date and the
largest assigned run separately (ties earliest day, tag, start).
Report fraction of all date gain sign flips with sum ≥ observed,
descriptive given reuse. Require ≥20 scored, ≥5 per class on each
of ≥2 dates, slow calls in ≥2 assigned runs, else insufficient.
With support retire for gain ≤0 or failure to beat always adding.
Candidate only with gain ≥.002, lower error than b and rhythm rotation,
more gain than earlier and the O(1) control, and positive gain after
every omission, on assigned cases and in each stress run. Otherwise
inconclusive. No tuning. Independent calculation of cases and errors.
Replay with NumPy and SciPy via
`python3 -I experiments/paired_coincidence.py "$D"`.
New verified pairs across dives required for confirmation.
