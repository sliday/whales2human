# T02 · Does a change in one opening predict another role's change?

Exploratory, 22 December 2026. Local branch, @maxtre16. Muse Glimmer 1.5
proposed the contrast and drafted the plan. Codex pinned the data, defined
edge cases and will check the arithmetic independently. Frozen before
matching or scoring. We have seen the schema, counts, quality fields,
example rows, date inventory, previous work and its outcomes.

This is a test of [shared rhythm](../../theories/current/shared-rhythm.md)
using the signed change within a second role. Compare [fitted changes on
S01](../../theories/failed/partner-step.md), [attraction to the incoming
gap](../../theories/failed/quarter-step.md) and [older
rhythm](../../theories/failed/older-rhythm.md). Expect overlap with those
studies. This is another estimator on reused observations.

## Sample and clock

Use the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) table and
[retag context and deployment counts](../galapagos-ocean/extensions/DOMINICA.md).
Keep the tag with most S19A marks per date, ties by ascending tag. Within
each tag use exact REC and local Whale labels. Never share histories
between recordings. All views of a date stay together. No fitting,
selection on results or holdout. S01 development dates are 2014-04-16,
04-24, 04-29, 2015-03-02, 03-19, 03-26 and 03-31. Already scored S01
dates are 2015-04-01, 04-07, 04-10, 2016-04-24, 05-12 and 05-13.
Include the previously studied 2016-04-12 S19A date too. Report zero
coverage dates. No independence claim for a new tag or reannotation.

At an annotated start t with given role B, predict the mean natural log
of its first three interclick intervals in seconds (T). The score is
conditional on an opening with four or more marked clicks and three
positive gaps. This is a retrospective contest. Tag choice, measurement
of the outcome, focal, motion and duplicate quality screens can require
later information. Only past openings and their timestamps enter the
forecast. No prediction of call occurrence, silence or a listener.

Take the latest earlier acoustic opening of B (B0) and latest earlier
other opening (A1). Take the last acoustic opening of that same A before
A1 (A0). Rank by start. Do not skip any of these to repair a failed
check. Same-start ties affecting a chosen mark disqualify the case.
Require A1 to start at or after B0 ends and at most 120 s before t.
B0 ends within 180 s before t and A0 ends within 180 s before A1 starts.
No overlap among the four, touching allowed. Use TsTo + Duration.
Require unambiguous focal flags consistent with role 1, motion ok,
dual_credit 0, positive intervals and duration agreement within 0.0001 s
for all four. Report the results for focal B and without view_risk too.
Motion is a quality flag for the wearer. Direct paths, echoes, identity,
travel time, perception and the shared environment are unresolved.

## Score and alternatives

Predict T(B0) + 0.25 d, with d = T(A1) minus T(A0). Primary gain is
mean absolute log error for repeating T(B0) minus that for the update,
pooled by target. Generic regression toward a local mean and group drift
can imitate alignment. Keep the same targets for each paired comparison.

* The first draft proposed shifting both cue timestamps by 60 s. That
  leaves d unchanged. Before scoring, replace this with the last two
  qualifying openings of the same A starting after B finishes and
  finished by t + 60 s. Require the usual quality, ordering and pair
  checks. This is a future diagnostic only. Never use it to make the
  real prediction or pick its sample.
* Within each tag, REC, A, B, rotate d one event ahead by target start
  with wrap. Move entries even for tied values, preserving multiplicity.
  Omit singleton and constant groups. Count unchanged values and shared
  cue rows. These controls can retain local drift and dependence.
* Compare with a quarter of the change in mean T of all other roles
  between the 120 s before B0 and the 120 s before B, limiting the
  latter window to calls starting after B0 ends. Only clean, completed
  calls wholly in each window. Abstain on empty windows. Also compare
  10% and 25% shrinkage toward all clean past openings in this REC.
  Report correlation of d with T(B) minus T(B0).

Require gain >= 0.02, also with equal weight for dates of at least three
targets. Require >= 30 targets across >= 5 dates, >= 50% future and
>= 80% rotation coverage, >= 0.01 lower error than each control on
matched events, lower error than the group rival and gains >= -0.02
after dropping any one date. Comparable shrinkage leaves interpretation
open. Nonpositive primary gain retires this update on these targets.
A small or unsupported gain is inconclusive. Report counts, misses,
per-date scores, the deletion range and descriptive pooled gain intervals
by resampling supported dates with replacement 10,000 times (seed 20261222).

## 22 December 2026 UTC · Diagnostic added after the main result

The original plan above was frozen at d868020d. We have seen the 367
histories, all scores, the influence of 2 March 2015 and gaps of a few
microseconds in each of the five largest losses and the largest win.
The following is exploratory. It preserves every primary score.

[Partner timing](../../theories/failed/partner-step.md) fitted change and
pause on overlapping Dominica recordings. [T-506](../../theories/current/rhythm-return.md#where-is-the-disputed-mark)
found a disputed gap on tag sw061b. Here we ask how much of our fixed
forecast's loss comes from gaps like that in the other role's two past
openings. A concentration there and a different score when only those
predictors are read from the other annotation would implicate the
measurement in the size of the loss. We cannot decide which marks are
physical clicks. The 13 S01 dates above are reused. No holdout remains.

* Keep all fixed histories. Flag a predictor if any of its first three
  gaps is at most 0.001 s. This borrows the within-row screen suggested
  in [T-451](../../theories/current/click-avoidance.md#next-test).
  Compare cases with and without such a gap in A1 or A0. Count affected
  starts, distinct affected cue rows and share of summed excess error
  (update minus repeat). Also screen all three past openings, including B0.
  Never screen on the new B gaps. No replacement or retuning.
* For a separate, paired check, match each A by tag (first six characters
  of S01 REC) and exact decimal TsTo, unique on both sides, following
  [T-506](../rhythm-return-checks.md). Require at least four clicks and
  three positive opening gaps in both tables. Keep S19A histories, roles,
  B0 and B fixed. Require both A matches, report abstentions. Compare
  original error and error using the two [S01](../../SOURCES.md#s01-dominica-dialogues)
  openings on just these starts, including the subset where the openings
  differ. Count distinct A rows whose first three intervals differ and
  print their row locators. Ignore REC suffixes only in this diagnostic.
  This isolates the values, with no claim of independent speakers or
  encounters. Leave both releases intact.
* Use equal weight per target for the comparisons above. Separately
  report the original gain averaged equally over recording segments.
  The 0.02 criterion and all original decisions stay fixed.

## Implementation details recorded after scoring

An acoustic opening requires four marked clicks and three positive
initial intervals. Count ties across all starts in a tag and literal
REC before applying any screen. The independent check and Glimmer's
version counting ties only among acoustic openings yielded identical
367 histories. Validate all nClicks minus one declared intervals after
selecting the history. Missing fields count as invalid, including row
396 with 54 marks and only 40 interval columns. Focal must equal 1 for
role 1 and 0 otherwise. Apply view_risk to all four rows only for the
sensitivity check. Use the S19A tag to look up the date. No offset.

For the rival and mean use all fully completed, untied, quality-passing
openings in the literal recording. The rival's earlier window ends at
B0's start. The newer window starts at the later of B0's end and B's
start minus 120 s. Include boundaries. The future control takes the
last two clean, untied A openings in its window and rejects an overlap.
For the interval, draw as many dates as observed with replacement in
sorted date order using Python Random(20261222).choices. Pool the
selected targets each draw and take ranks 250 and 9750 of 10,000.

After seeing the paired comparison, we checked the complete declared
gap vectors on the seven differing cues. Require both complete and
positive. Omit gaps at most 0.001 s from S19A and compare to S01 by
exact decimal equality. This check never enters the forecast. We also
checked local role labels on paired cues and whether all four starts,
matched by unique tag and onset regardless of gap quality, share
one S01 REC. These diagnostics leave the primary 367 cases unchanged.
