# Does an absolute waveform peak change envelope-anchored decisions?

Exploratory follow-up. #2203 moved query cuts together by ±22 and
±44 samples. It found 42/583 decisions sensitive to at least one
half-millisecond shift. Our local provenance audit found no verified
second blind marking pass. This test instead changes the localization
convention conditional on existing marks. No estimate of annotation
error or independent caller identity.

## Fixed convention and ambiguity

Use the #2144 anchors, full S07 mono waveform and [#1011 filter](s07-join-audit/common.py),
fourth-order zero-phase Butterworth 2 kHz to min(20 kHz, .45 fs).
The original markers derive from a smoothed Hilbert envelope with
S01 pattern matching. Recenter the pulse cuts on the earliest maximum
absolute filtered sample within ±44 samples inclusive at 44.1 kHz.
Do not filter the samples used to compute pulse features. Count shifted
positions, offset quantiles, boundary winners, exact ties and ambiguity
over all marks and separately over the held queries. Flag a mark if
the maximum is on a boundary, tied or a second local maximum at least
11 samples away (about .25 ms) reaches 95% of the winner. Count
one-sided edge peaks. Diagnostic only: retain original placement at
flagged marks, with no change to other marks.

## Scoring and control

Verify the #1754 baseline features within 1e-12 and the #2144 block_base
decisions on 190 missing and 393 enrolled single exclusions. Keep all
timing, training, gallery and .80 threshold unchanged. For 99 draws
of NumPy default_rng(2203) independently permute the realized offsets
among chronological marks within each of the 231 clips in ascending
clip order. Reuse each draw across masks. Include ties and unchanged
draws. This controls the multiset of offsets per clip but does not
simulate independent placement errors.

Report changed assignments, original hits lost and new hits, missing
issues, enrolled errors, distinct affected clips, dates and omissions.
Primary contrast is total wrong issues (missing plus enrolled) of
the recentered method versus the permutation distribution. Require
strictly fewer than the permutation mean overall and after every
date deletion, <=4/99 draws with as few or fewer errors overall,
no increase versus baseline in either error class and no loss in
total hits. Repeat on query clips free of possible intersections
on #2144 clocks at any displacement (separation >=529 samples)
and of exact repeated windows between clips at any allowed placement.
Do not refit after exclusions. Show the ambiguity diagnostic separately.
These dates are familiar and future gallery days are allowed.
