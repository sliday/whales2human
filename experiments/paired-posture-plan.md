# Does an opening slowdown forecast a closer posture?

23 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [paired swing](../theories/failed/paired-swing.md)
and [#2017](https://github.com/DenisSergeevitch/whales2human/pull/2017),
B could move toward A's existing pitch and roll without making larger
swings or copying a turn. In contrast to [roll alone](../theories/failed/recipient-roll.md),
ask **which posture** B moves toward. A slowing opening might mark
coordination. Shared activity could already draw postures together.
Freeze A at issue so A's subsequent movement cannot create the result.

## Sample before movement scoring

Use the [paired swing files](README.md#paired-swing) flat in D, verifying
[Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) and
[Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) against
inputs.sha256 and recipient-pace.sha256 as in [the scorer](paired_swing.py).
All views including S01, excerpts and reannotations stay together by date.
No training, reservation or independent test. Prior results above known.
I checked the annotation counts for adjacent gap increases from A.
Among 6, 72 and 45 linked five-click calls, the second gap exceeded
the first on 3, 29 and 19. Gap three never exceeded two and four
exceeded three on 2, 36 and 6. Choose the first contrast for coverage
before inspecting posture outcomes. Exclude all other dates, including
2014 and 2016, to keep the #2017 cohort fixed.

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

## Forecast and controls

Use S06 p, pitch and roll at 10 Hz from tick zero until just before
35570 seconds on 078a, 32455 on 090b, otherwise file end as in #2017.
Floor A's local last mark and B's local last mark plus one second
(issue) to ticks. At −10, −5 and 0 seconds from each endpoint use
the ten ticks ending there inclusive. Require continuous finite triples
from the earliest tick through zero on both tags. For pitch p and
roll r in radians use (sin p, cos p sin r, cos p cos r), vertical
expressed in body coordinates up to common axis conventions. Normalize
each block mean, abstaining for length <0.5. This avoids treating roll
at vertical pitch like roll at horizontal pitch. Measure angular distance
by arccos of the dot product clipped to [−1,1], in degrees.

Keep earliest eligible per B then require ≥50 ticks since its last
kept issue, ties by lower B CSV line. Only then check B through +5
for finite triples and a valid block there. Count missing, never replace.
Let d(t) be the distance from B at t to A at **zero**. Predict d(+5).
Baseline m = 0.8 d(0) + 0.2 d(−5) allows partial return toward B's
recent state relative to A. On slow calls predict 0.8 m instead,
shrinking the remaining separation by one fifth. Compare absolute
degree errors, baseline minus cue. Also score persistence d(0), always
shrinking m, and rotating slow flags one kept event forward cyclically
within B in issue order before follow-up exclusions. To check for an
earlier effect repeat the primary comparison one step back on scored
cases (A at −5, B at −10 and −5 predicting B at 0). Also tabulate
separation at the last tick strictly before each local first mark using
the same block rules, missing allowed. Rerun selection shifting both
sensor endpoints and diagnostic ticks by −5 or +5 ticks, and separately
tighten both clock residuals to 0.1 s before degree checks. Show changed
rows and sign reversals. Verify hiding future sensor values leaves
forecasts unchanged.

Report all row errors and win/tie/loss counts (strictly positive/zero/negative),
class and direction counts, exclusions, date means and equal-date means.
Use maximal continuous B depth ≥20 m runs containing issue with ≥100
finite ticks in that run through issue and an observed finite preceding
tick below 20 m. Keep unassigned cases. Report runs and omit largest
assigned by scored count (ties earliest date, tag, start), and each
date separately. Runs can fragment dives. Give exact one-sided fraction
of date gain sign flips with sum ≥ observed, descriptive only.

Require ≥20 scored with ≥5 per class on each of ≥2 dates and slow
calls in ≥2 assigned runs, else insufficient. With support retire for
nonpositive gain or failing to beat always shrinking. Candidate only
for ≥1° gain, beating persistence, rotation and prior gain (compare
errors for persistence), positive after each omission and in every
stress run. Otherwise inconclusive. No fitting or tuning. Replay with
NumPy, SciPy and `python3 -I experiments/paired_posture.py "$D"`.
Independently recount cases and errors. Confirmation needs new dives
with verified dual audio, source identity, arrival and movement clocks.
