# T-536 · Does the earlier roll association survive body-axis measurement?

2026-12-23 · @SeiOkami with OpenAI Codex · Exploratory measurement audit.

[T-536](../../theories/failed/roll-return.md) found no four-second forward
forecast. Its exploratory reverse-time comparison found that the later
pulse-spacing flag improved prediction of less **preceding** Euler
roll-and-return, with gain +.083007 in squared log-degree units. Could
pitch and turning mix into the Euler roll angle and account for that
association? A physical association with rolling about the estimated
longitudinal axis should persist when the same short posture changes are
projected onto that axis. A geometrical association should attenuate.
The intended claim concerns sensitivity to a measurement convention.
Both conventions miss independently verified mounting and can reflect
motion of the instrument. No forecast of a reply or inference about
sound meaning, hearing, turns caused by sounds or body contact follows.

T-536 shares the full candidate sampling frame. Its steep-pitch
exclusion still measured Euler roll. [T-429](../../theories/current/heard-call.md)
used alternative definitions of *net* roll around individual calls.
[T-1578](../../theories/failed/coda-1578.md) contrasted axial and transverse
travel after hunting detections. [#1993](https://github.com/DenisSergeevitch/whales2human/pull/1993)
addresses body-versus-world turn measurement. Here the deciding contrast is
the difference of **paired model loss gains** for an earlier four-second
*signed returning-roll path* and the same subsequent within-pair pulse
change, with a direct Euler-versus-longitudinal substitution. It does not
compare net turns or assign a turn to another whale.
[T-904](../../theories/current/frame-qc.md) perturbed the processing frame,
and [T-1613](../../discoveries/compass-repair.md) found specific axis faults.
Neither checked whether this reverse-time result survives a change of
coordinate convention on the exact same jointly readable pairs.

## Inputs and exposure

Use Jacobs et al. and the Dominica Sperm Whale Project's
[S06](../../SOURCES.md#s06-depth-and-posture) v2, DOI 10.17632/msvscjgtfp.2,
CC BY 4.0. Read p, fs, head, pitch and roll. Check the individual hashes in
[files.tsv](../frame-qc/files.tsv), manifest SHA-256
6fbcdbfe1206de33110a96be663a8aa88d1ad541a325c8f7a4bfd9b9216c5a42.
Require 10 Hz. Use Assayag et al.'s
[S19A](../../SOURCES.md#s19a-retagged-deployment) DSWP reannotation
at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, file SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Separate table terms remain unclear. Link to the archive and publish small
derived summaries and original code. Keep source rows and posture out of
the contribution.

The unit is an adjacent pair of marked codas on one receiver. Keep the
original one-tag-per-date T-536 cohort except faulty compass sw14_114b:
sw14_106a, sw14_119a, sw15_061b, sw15_078a, sw15_085a, sw15_090a,
sw15_091a, sw15_097a, sw15_100a, sw16_103a and sw16_115b. The parent used
these encounters already. The prior T-536 outcomes and known axis faults
are exposed. An annotation and attachment metadata screen, before any
calculation with motion, leaves at most 243 candidate pairs, 77 flagged,
across 11 dates, 9 with both states. No unseen group is reserved. Compare
models by grouped out-of-fold prediction within this existing material.
These calculations do not create a replication. Exclude 133a/134a and
additional tag views, as in T-536. Read no other sensor file.

## Pairs, scope and time

Follow the parent [pair code](../roll_return.py) for the shared acoustic
gate. Check that code at pre-score SHA-256
601635e47d3da33cbf490808f691f6e5d8627551a4568a815242b7944429160f.
Sort all rows of a tag by decimal TsTo (seconds on its S06 file clock),
then source row for identical starts. Require unique starts for both and
keep consecutive rows on the entire tag before exclusions, without
bridging discarded marks. Require identical REC, each Focal exactly 0,
3 to 41 clicks, all used gaps at least 1/120000 s (multiply exact decimals
by 120000), difference between A and B starts at most 8 s, and A's last
click strictly before B starts. Infer last clicks by summing the preceding
gaps. Both corresponding opening gaps must agree within 0.020 s inclusive.
For each coda require at least three finite positive IPI1 through IPI40
values other than 65535, and median at least 2 ms. The flag is strictly
greater than 0.05 ms absolute difference between the medians, with ties
unflagged. One known-published Focal=1 candidate on the same tag within
0.1 s, equal click count and each ICI within 0.002 s vetoes either coda.
Do not use zero stored ICI as evidence of a click. A shared/local Whale
code is a nuisance indicator and does not independently identify an
animal. Other-whale credit can be wrong, similar pulse marks can reflect
propagation, and the available inputs cannot verify direct arrivals or
an unmarked interval. There is no cross-tag clock join.

Read the [T-1632 attachment estimates](../behaviour-labels/deployments.csv)
SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b680853fcb45f6a4ee.
Use lower bound on_whale_s + 30 s; upper bound is the minimum of
off_whale_s minus 30 s, last sample time and any parent release cut minus
30 s. Parent release flags for 106a, 119a, 061b, 078a and 085a are
30655, 33470, 26830, 35600 and 34260 s. Require A start minus 13 s
at or above lower bound and B end plus 5 s strictly below upper bound.
These are safety margins on published estimates, not attachment labels.
The two scores use identical readable windows. Require p, head, pitch and roll to be finite at every tick of the two
121-sample windows. The separate fs field is a scalar.
Reject both geometries if any comparison step's relative orientation
is at or within 1e-8 rad of pi, where the signed shortest rotation is
ambiguous. Apply exclusions once to the common rows.

Let q = ceil(10 times A start) minus 41, with sample zero at file second
zero. The earlier target is samples q through q+40 inclusive, strictly
before A's first click. Prefix features at q use q−80 through q.
There is no causally available pulse flag at q. This is a retrospective
association using later acoustic descriptors on both sides of the model
comparison. For the secondary forward comparison q = floor(10 times
B end) + 1. The same formulas for history and target apply there, and
only the already completed A and B describe the cue. Other annotated
activity after q is never used to choose cases. Times and tie decisions
use exact decimals up to conversion to sensor indices.

## Two coordinate measurements, fit and contrasts

Use samples 0, 5, 10, ..., 40 in each closed four-second segment.
Angles in the MAT fields are radians. Use active, right-handed rotations
on column vectors. R(t) maps body coordinates to world coordinates as
Rz(head) Ry(−pitch) Rx(roll), where x, y and z are the positive numerical
axes, x the forward axis. Check this convention with the published
acceleration-derived pitch convention in T-1578. For each 0.5 s step use:

1. Euler value: difference of stored roll angles, wrapped to [−pi, pi).
2. Axial value: signed x component of the principal rotation vector of
   R(t) transpose R(t+0.5), expressed in the starting body coordinates.

Convert step angles to degrees. For either geometry let P be the sum of
positive steps, N the sum of magnitudes of negative steps. Returning roll
is log(1 + min(P,N)); unsigned path is log(1 + P+N). A zero step adds
nothing. The common nuisance columns of the history model are sine and cosine
of stored roll at q, pitch, depth and depth minus its value 4 s earlier,
both opening gaps for each coda in seconds, both click counts, B minus A
start in seconds, and equality of the unmodified local Whale labels.
Each geometry supplies its corresponding returning roll for q−80 to q−40
and for q−40 to q, and unsigned path for q−40 to q. The augmented model
adds only the binary pulse flag. Persistence repeats the immediately
preceding returning-roll value.

Within nominal rows put all recordings on the same UTC deployment date
in a group, deriving date from tag year and day of year. Union date groups
if the dates differ at most 3 days (transitively) or share the same
nonblank S19A Name. Group all unknown Name values (blank or UNID) together
as a conservative fallback. Group labels and folds are fixed from the
nominal readable cases and retained in subset checks. Report any ambiguous
or conflicting tag-to-animal labels and group the affected dates together.
Fit each variant leaving one whole group out. Within training, dates have
equal weight and rows within a date equal weight. Center and scale each
feature using only that fold's training weighted mean and population SD,
using scale 1 for an SD below 1e-10. Fit a free intercept and minimize
weighted MSE plus 0.10 times the sum of squared standardized slopes.
No clipping and no tuning. A fold with a constant flag contributes a zero
flag coefficient and is reported. Evaluate all three predictions on
identical rows separately by geometry, weighting each date equally.

For geometry g and pair i compute raw saving d_gi as squared baseline
error minus squared augmented error. Define H_g as its baseline MSE,
averaging within date then across dates. Let G_g be the corresponding
average of d_gi divided by H_g. Stop with unresolved evidence if a
nonpositive H_g makes the normalization undefined. On each pair form
d_Ei/H_E − d_Ai/H_A with E Euler and A axial. The mean by date and then
across dates is D = G_E − G_A. Report G and raw MSEs for both geometries,
D, cue slope signs, nominal baseline/persistence losses, date and
encounter-level contrasts, and all paired losses and counterexamples
locally. Enumerate sign flips of fixed out-of-fold date sums by combined
group, counting ties within 1e-12, as a descriptive one-sided check
because fits share training data. Refit all models after each combined
group omission. Report the minimum and maximum D over these refits and
a delete-group jackknife interval using 1.96 times its standard error,
as descriptive sensitivity with few groups. Refit after drawing 999
chronological circular flag rotations within date, seed 536, drawing
independently by date from integers 1 through n−1 or leaving n=1 fixed.
Use the same rotated vector for both geometries; report the one-sided
add-one upper tail for D and for Euler G rather than tuning to either.
Rows within a date sort by A onset then row locator.

## Decision, adverse checks, and reproducibility

Require 100 jointly readable pairs, 6 dates with both states and at least
5 grouped folds for a primary verdict. State which exclusions exhaust
support. The Euler association must recur with G_E at least .03, a
negative pulse slope in at least two thirds of grouped folds and Euler G
above the 95th percentile of the within-date rotation control (upper
tail at most .05). Claim a material coordinate sensitivity only if that
holds, G_A is at most half G_E, D is at least .02, the rotation tail for D
is at most .05 and D stays positive on every group omission. If Euler
recurs and the axial association has G_A at least .03, negative slopes in
at least two thirds of folds, and the descriptive D interval's upper
bound is below .02, report that replacement did not explain a material
share. Otherwise report unresolved sensitivity with numbers. Null,
reversal, and failure to reproduce are all reportable. None changes the
retired forward prediction, progress stage or evidence about a listener.

Repeat with the forward window as a comparator. For a clock check move
both reverse-time feature/target windows 10 and 20 ticks earlier,
rebuilding coverage for both geometries; this brackets the already
all-past reverse window without accepting samples from the first coda.
Report the strict body geometry comparisons on identical supported subsets
where |pitch| stays at most pi/3 over all samples in both windows,
after dropping sw15_091a, and where the union of both windows and
the call pair stays entirely within consecutive 'ok' bouts of the
[T-1632 tag-position audit](../behaviour-labels/bouts.csv), SHA-256
faf61709c988ef26cd5a901e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7.
Use half-open bout bounds and reject uncovered seconds.
These estimates use sensor-derived resting posture. Also greedily
select disjoint cases in chronological order per tag, earliest A then
lowest A row, rejecting further pairs if their closed interval from
earliest history to latest target overlaps a retained case or shares
either row. Run sensitivities on the surviving shared subset with fixed
fold grouping and report when below the primary support floor. They
cannot promote an unresolved primary result.

Check both metrics on noiseless planted sequences with starting
(Rz(0) Ry(−60 degrees) Rx(0)). Use eight pose increments, alternating
+5 and −5 degrees about local z for the transverse-only test and about
local x for the axial test. On the transverse sequence the axial
return must be zero to 1e-9 deg and Euler must show a nonzero return.
On the axial sequence both must agree at 20 degrees to 1e-9 before log.

Run from the repository root with Python 3.11 or later, NumPy 1.26.4
and SciPy 1.16.2 used here. Set OPENBLAS_NUM_THREADS, MKL_NUM_THREADS
and OMP_NUM_THREADS to 1. Implement the primary and independent check
with explicit, verified external inputs:

    python -I experiments/precall-roll-frame/score.py --sensors "$D/S06" --retag "$D/S19A/retag.csv"
    python -I experiments/precall-roll-frame/check.py --sensors "$D/S06" --retag "$D/S19A/retag.csv"

The second implementation independently reconstructs the pair gates,
nominal coverage, rotations and nominal loss contrasts using matrix
operations and an augmented least-squares ridge fit. Require exact row
agreement and headline contrast within 1e-8. Report disagreements,
coverage, all stated failures and results versus both coordinate
comparisons. The independent calculation is on the same data.
