# Does a slower second interval predict more even movement?

23 December 2026 · @loglapa with Codex · exploratory

On the same Dominica encounters as [#2027](https://github.com/DenisSergeevitch/whales2human/pull/2027)
and [paired swing](../theories/failed/paired-swing.md), a whale might
distribute its motion more evenly through time without adopting its
partner's posture or moving less. A stretched opening might mark a
settling into steady swimming. Test this against ordinary persistence
and shared activity. Unlike [motion axis](../theories/failed/motion-axis.md)
this asks how many **seconds**, not how many spatial axes, carry the
movement. Unlike [acceleration lull](../theories/failed/acceleration-lull.md)
it specifies no pause or recovery. A steady periodic stroke can still
look uneven. This is a tag movement proxy only.

## Scope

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

Use the #2027 contrast and 2015 cohort unchanged. Its class counts,
depth runs and posture outcomes are known. No new acceleration score
inspected. Exclude all other dates and uncertain overlaps.

## Time distribution

Use S06 A (three acceleration columns) and depth p at 10 Hz from
tick zero stopping before 35570 s for 078a, 32455 s for 090b and at
file end otherwise. Floor A's local last click and B's local last click
plus one second (issue) to ticks s,t. Use a five-second window ending
at k with 50 Euclidean lengths of consecutive acceleration differences
from k−50 through k. Sum successive groups of ten lengths to get five
nonnegative amounts w. Define effective active seconds E = (sum w)² /
sum(w²), from one for a single burst to five for even movement.
Abstain on nonfinite acceleration or zero denominator. Scaling all
differences equally cannot affect E. Rotation of a tag, wave motion
and sensor noise may affect it.

Require valid windows ending at −50 and 0 ticks relative to each tag's
endpoint. In increasing t then B CSV line order keep earliest eligible
per B, then require ≥50 ticks since its last kept issue. Freeze before
looking at B's window ending at t+50. Count missing, never replace.
Only depth coverage labels use pressure. Assign maximal contiguous
finite B p ≥20 m run containing issue with ≥100 ticks through issue
and observed preceding finite tick below 20 m. Leave others unassigned
in main analysis. Faults can split dives. Also show assigned subset.

Let a,b be E ending at s,t. Predict B's next E by m = (a+3b)/4.
On slow calls close a quarter of the remaining gap to five, predicting
m+(5−m)/4. Compare absolute errors in effective seconds, baseline
minus cue, averaging cases within date then dates equally. Show pure b,
always closing, and moving slow flags cyclically forward one kept
event per B (before missing exclusions). Compare the same forecasts
one window earlier using s−50,t−50 to predict b on scored cases.
Also report B's E ending at the last tick strictly before B's first
mark, missing allowed. Rerun selection shifting both endpoints and
pre-call index by −5 and +5 ticks, and separately tighten both link
residuals to 0.1 s before degree checks. Check hiding future sensor
samples preserves predictions. Report changed cases and gain sign flips.

Show all line pairs, errors, strict wins/ties/losses, exclusions,
classes, directions, runs and date scores. Omit each date and the
largest assigned run separately (ties earliest day, tag, start).
Report fraction of all date gain sign flips with sum ≥ observed,
descriptive given reuse. Require ≥20 scored, ≥5 per class on each
of ≥2 dates, slow calls in ≥2 assigned runs, else insufficient.
With support retire for gain ≤0 or failure to beat always closing.
Candidate only with gain ≥0.05 effective seconds, lower error than b
and rotation, more gain than earlier, and positive gain after every
omission, on assigned cases and in each stress run. Otherwise
inconclusive. No tuning. Independent calculation of cases and errors.
Replay with NumPy and SciPy via
`python3 -I experiments/paired_evenness.py "$D"`.
New verified pairs across dives required for confirmation.
