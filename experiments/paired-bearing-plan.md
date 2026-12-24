# Does a quick finish predict following the caller's turn?

23 December 2026 · @loglapa with Codex for design and eligibility audit · exploratory

On the same Dominica encounters as [paired swing](../theories/failed/paired-swing.md),
[early travel](../theories/failed/early-travel.md) and
[#2014](https://github.com/DenisSergeevitch/whales2human/pull/2014),
B could copy the **sign** of A's recent horizontal turn without swinging
farther, diving earlier or leveling out. Predict stronger copying after
five clicks ending faster than they began. Shared steering already
underway could produce apparent copying regardless of rhythm. Test whether
rhythm adds to a forecast already allowing both whales to steer together.
Heading measures orientation, with no position or bearing to the other whale.

## Fixed sample

Use the [paired swing files](README.md#paired-swing) flat in D, verifying
[Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) and
[Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) against
inputs.sha256 and recipient-pace.sha256 as in [the scorer](paired_swing.py).
All views including S01, excerpts and reannotations stay together by date.
No training, reservation or independent test. Prior results above known.
Only hashes and acoustic eligibility examined here. Among 8, 78 and 48
linked marks, 6, 72 and 45 have five clicks, motivating fixed count.
Exclude 2014 day 119 (bad compass), 2016 day 133 (missing wearer credit
and unstable compass), incomplete dates and all other deployments.

Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks. Class quick if A's
fourth gap is shorter than its first, otherwise ordinary.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available
in these inputs. Treat B's local mark as a timing proxy only. No hearing,
causal order or identified listener claim.

## One prediction per retained mark

Use 10 Hz p, pitch and head from tick zero, radians converted to degrees.
Stop before 35570 s on 078a and 32455 s on 090b, otherwise at file end.
Issue at B's local final click +1 s, use A through its own final click.
Floor each endpoint to ticks. At relative seconds −10, −5, 0 use the
ten samples ending at that tick inclusive. Require continuous finite
triples from the earliest such sample through zero on both tags.
For each one-second block require all absolute pitches below 60° and
mean unit heading vector length ≥.5. Take its argument as heading.
Wrap all differences to [−180°,180°). Let a,b be respective heading
changes from −5 to 0. Keep earliest eligible per B then require ≥50
ticks since last kept issue, ties by lower B CSV line. Freeze before
checking B follow-up. Require finite triples through +5 and the same
block rules at +5 on B only. Report missing separately, never replace.
Target y is B's wrapped change from 0 to +5.

Predict y by m = .50b + .25a (partial persistence and shared steering).
For quick endings alone transfer .25 weight from zero to A, predicting
m + .25a. Compare absolute wrapped errors in degrees, baseline minus
cue. Also score zero, b and always using the stronger A weight.
Average over cases within date then equally over dates. Report both
classes and directions, all errors by row, exclusions and wins (strict
gain >0), ties and misses. For dive coverage label B by maximal contiguous
finite p ≥20 m run containing issue, counting only runs with ≥100 ticks
through issue and observed preceding finite p <20 m. Other cases stay
in score as unassigned. Report runs separately and drop the largest
assigned run (ties earliest date then tag then start). These are depth
excursions, potentially fragments of one dive.

## Decision and checks

Require ≥20 scored, ≥5 per class on each of at least two dates and quick
cases in ≥2 assigned runs. Otherwise insufficient. With support retire
if mean gain ≤0 or cue fails to beat always stronger copying. Candidate
only if gain ≥1°, positive after each date omission and largest-run
removal, and greater than both controls below. Otherwise inconclusive.
Report exact fraction of all date gain sign flips with sum ≥ observed,
descriptive given shared whales and few dates.

* Rotate quick flags forward one retained issue within date and B in
  chronological order, wrapping before follow-up exclusions. Compare gain.
* For prior copying repeat both forecasts using −10 to −5 changes,
  predicting b on the same cases. Also report A and B changes over
  five seconds ending immediately before each local first click (last
  tick strictly earlier, same block rules, omit missing diagnostics).
* Repeat full selection shifting both sensor endpoints by −5 or +5 ticks
  separately from a run tightening both offset residuals to .1 s before
  degree checks. Report changed cases and gain reversals. Require positive
  gain in each nonempty stress for candidate status. Check frozen predictions
  survive masking future sensor samples per case.

Planned replay from root with NumPy and SciPy
`python3 -I experiments/paired_bearing.py "$D"`.
Independently rebuild links and recompute errors from source headings.
Report discrepancies before interpretation. Any promising result needs
new dives with continuous dual audio, verified callers and bounded arrivals.

Use the nominal unshifted endpoints to order ties within each tag by tick then line. Shift pre-call diagnostic indices too. Count recorded directions separately within each date but weight cases equally within date. Compare prior and rotated gains against the main gain, using the same baseline formula at the corresponding time. If support fails, show the nominal eligibility funnel by date and class before and after the heading and overlap checks, to distinguish a lack of calls from missing observable turns. No relaxed score.
