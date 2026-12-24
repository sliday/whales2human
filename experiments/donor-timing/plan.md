# T01 · Does the timing of a named donor's buzzes improve the forecast?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory replay on spent encounters

Given the same recent amount and temporal pattern of group foraging, ask
whether knowing which donor supplied each mark improves prediction of one
fixed target wearer's next minute with a buzz start. Predict lower Brier
loss with the named timing. The rival is shared foraging context plus the
target's own dive history and persistent donor-specific activity. [#95](../../theories/failed/shared-foraging.md)
pooled donor residuals. [#578](../../theories/failed/buzz-switch.md) tested
changes of donor versus repeats across two marked slots, with sparse
outcomes. Here the target stays fixed and a donor swap preserves all
anonymous slots and each donor's total. [#1506](../../theories/failed/triad-buzz-choice.md)
chose one of two peers by depth after a fixed sender's mark. [#1691](https://github.com/DenisSergeevitch/whales2human/pull/1691)
asked about a recent-start update for an active target.

## Scope and windows

- Primary 18 July 2005, sw05_199a/b/c, one encounter across midnight.
  [S148M](../../SOURCES.md#s148m-norwegian-minute-records) SHA-256
  966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
  Read mtab index, Tag_ID, Start_UTC, sfromtot, Session, depth_first and
  nBUZZ. Require Session = Baseline and finite nonnegative nBUZZ for
  a mark slot. Mark is nBUZZ > 0. Use the archived Start_UTC clock.
  Check that Start_UTC minus sfromtot gives origins within 0.2 s of
  11:05:47, 12:43:15 and 14:57:12 UTC in tag order. [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
  Table 1 gives local starts two hours later; the difference cancels.
- Separate sensitivity 12 September 2019, sw19_255b/c/d.
  [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) SHA-256
  aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
  Read mtab index, ind, datetime, depth_first and BUZZ_pres, plus the
  row-aligned fitBool_baseline mask. Require a true mask and binary
  BUZZ_pres. Use the archived datetime clock, 255b once and 255d
  solely as an acoustic donor because its pressure failed.
  Skip 254a, which belongs to a different experiment.
  [S164F](../../SOURCES.md#s164f-double-deployments) Tables 3.1, 3.8
  and 3.12 and [#578](../../theories/failed/buzz-switch.md) support
  assignment, with some duplicated c/d metadata. Fit and score each
  encounter separately. Both were reused in #578 and 2005 in #95 and
  #1506. No fresh holdout. Prior published aggregates known.
- Sort each selected tag by time, round Unix seconds to integer tenths
  with ties to even, and reject a selected grid with error >0.0001 s
  or a non-60 s step. At each recipient B minute start t, forecast
  whether [t,t+60 s) contains a positive mark. B needs t and the
  previous three consecutive bins with valid mark labels and finite
  first depths. The previous three mark flags are available at t.
  B depth at t is a boundary sample. Leave out absent cases.
- For each other tag, choose the latest three contiguous bins whose
  ends are at or before t−60 s. The latest end must be strictly after
  t−120 s. This copies the one-minute guard and stale-record exclusion
  in [#578](../../experiments/buzz-switch-plan.md), adding a third bin.
  Require all six donor mark labels. Donor geometry is each
  pressure-capable donor's latest first depth at or before t and its
  change from three bins earlier. Require those two depths finite
  and both rows baseline. Skip all 255d pressure features. Name
  donors by lexicographic tag order for each B. Do not require depth
  similarity, a single active donor, or any recent buzz to qualify.
  Count first failures in order B history, unavailable B outcome,
  missing donor timing, missing donor marks, missing donor geometry.

## Forecasts and comparisons

Fit separate logistic models for each B. Intercept plus B depth,
one- and three-minute signed depth changes (later minus earlier), the
three B history flags and elapsed minutes since the earliest start
on any of the trio. Add each donor's latest depth, signed three-minute
change and absolute depth gap to B when pressure is usable. Given
vectors a and c of the two donors' mark flags from newest to oldest,
also include the three slot sums, the three pairwise same-donor
products summed over both donors, and each named donor's three-bin
total. This comparison knows how much activity came from each wearer
and when the group was active. The timing model adds two terms,
d[0]−d[1] and d[2]−d[1], where d = a−c. Thus a constant difference
over all slots cannot change those terms.

Hold out each elapsed-hour block, floor((t−earliest start)/3600 s).
Exclude training rows within 5 minutes on either side of that block
using the half-open enlarged interval. Train on the same remaining
rows for both fits. Standardize features by training mean and population
standard deviation (replace zero scales by 1). Minimize mean logistic
log loss plus 0.01 times the sum of squared slopes, leaving the intercept
unpenalized. Use L-BFGS-B from zeros, analytic gradient, up to 1,000
iterations, ftol 1e−12 and gtol 1e−8; stop on optimizer failure.
If training lacks either class, omit that fold for both fits and count
its rows. This offline blocked replay allows later hours in training.
Primary Brier gain is mean[(p_base−y)^2−(p_timing−y)^2] over all
eligible scored minutes in 2005. Report both losses, support, per-B
and per-hour gains and extrema on deleting an hour or recipient from
the scored aggregate with predictions fixed. No row-wise confidence
interval because both trios and adjacent bins are dependent.

On held-out rows where donor totals are equal and at least one added
contrast is nonzero, also score the timing model after negating the
two additions at input, before standardization. This is exactly a
full exchange of mark allocations. It preserves all baseline features,
including each named donor's total. Say how many hours, recipients
and positives support the swap. For a pre-cue check, reselect donor
mark histories at t+360 s while keeping B's outcome and all depth
features at the original times. These sham donor windows start at
or after t+60 s. Fit and compare on the intersection of the original
and sham-eligible decisions, requiring both fits in each fold. This
diagnostic can reflect persistent prey context. Check clock sensitivity
at all four combinations of ±5 s added to the middle and last tags,
with the first fixed, preserving all decisions and windows rules.
These are perturbations without a known error bound. Also report
nominal gains where B is at least 100 m deep and has risen less than
50 m over the last 180 s, using predictions already fit.

A useful candidate needs nominal 2005 gain above .002, positive
gain after every scored hour or B deletion, positive true-versus-swap
gain on the swap subset and a larger gain than the sham on common
rows. Require at least 20 positives in at least 3 hours with nonzero
added contrasts for the primary comparison and at least 10 positives
in at least 3 hours for the constrained swap, counting hours with a
positive on such rows. Below either support floor the claim remains
inconclusive. Otherwise a missed criterion retires this forecast on
the trio. No evidence of acoustic receipt: each mark is attributed
in a wearer record, with no exact onset, propagation, direct arrival,
echo or masking check, or continuous pair range. Baseline masks
restrict retrospective coverage. Positive marks do not locate prey
or establish which animal another whale could hear. A zero is an
observed zero of the released annotations.

## Replay

Use Python 3.11, numpy 1.26.4, scipy 1.16.2 and rdata 1.0.0. Verify
both hashes before decoding. The public command from repository root is
`python -IB experiments/donor-timing/score.py PATH_TO_S148M PATH_TO_S160W`.
Use `--details PATH` to write private row locators and all squared
errors, including misses and both predictions. Independently check
coverage and decisive counts by scanning the original minute pointers
and recomputing mean squared errors. Publish aggregate derived counts.
