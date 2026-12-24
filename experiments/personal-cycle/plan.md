# T02 · Does personal timing transfer across settings?

2026-12-22 · @Nafarion with OpenAI Codex · exploratory plan before scores.

On these same Dominica dates [#1759](https://github.com/DenisSergeevitch/whales2human/pull/1759)
lost a type-specific period advantage without 5151. Here personal and
environmental explanations compete directly by **crossing** settings.
[#1195](../../theories/current/individual-repeat.md) considered within-coda
timing. [#1740](https://github.com/DenisSergeevitch/whales2human/pull/1740)
compared earlier agreement. Here we also ask whether an individual weight
on the other role's period travels to another date. No new holdout.
Shared activity, social unit, label errors and sampling may mimic all three effects.

## Data and clock from #1759

Reuse all S19A views on [registered days](../../tools/encounters.csv)
dm106,114,119,061,078,085,090,091,097,100,103,115,133,134. Join S06
context by header-inclusive row and tag as [#1572](../../theories/current/caller-depth.md).
Restore sw061b00 by unique sw061b S01 REC characters 7–9 within .0001 s
of TsTo as [#1727](https://github.com/DenisSergeevitch/whales2human/pull/1727).
Order all Whale 1 marks per tag by TsTo then row. Require Focal starts
with 1, motion ok, dual_credit 0, depth present, four-digit IDN except
0000/9999, single alphabetic Unit, guy_coda_type present without NOISE,
3–41 clicks, first n−1 ICI positive. Sum those gaps for duration.
Never bridge a rejected wearer mark. Keep adjacent pairs within one
restored REC and ID with positive end-to-onset gap. Other labels do not
break runs. Use tag times as written. Per-day
means then equal dates. In fits exclude test date and calendar neighbors.
No new data, replication or inference of animal identity from role 2.

Screens from #1749. For this study impose an additional upper bound of
15 s inclusive on each wearer onset period used. These are all previously
examined dates, including other tags and overlaps. No reserved dates.
Depth is the S06 context median over five 10 Hz samples ending at onset.
Use all raw marks in the same restored REC and tag for coverage and role 2.

Target is log seconds to the next marked wearer onset from the current
wearer onset t, conditional on that qualifying pair. Decide at the current
end. Context fixed at t. No silence claim. Use only dates >1 calendar
day away in either direction as references, including for fitted weights.
These are cross-date reconstructions. Also check strictly earlier references.
Tag-local annotations do not identify a distinct listener. No propagation,
causal or perception inference. S04 has no matched multi-date S19A ID and
depth lookup here. DominicaCodas lacks the synchronized onset clock.

## 1 · Autonomy

For each eligible interval, index by current wearer IDN, current
guy_coda_type, date and setting. Primary setting is pre-onset depth
<20 vs >=20 m, the first boundary of #1748. Secondary settings tested
separately are any raw Whale 2 onset in [t-10,t) in the same block vs
none, and absolute context vertical_ms >=0.5 vs lower (5 m per 10 s).
Missing speed abstains on speed alone. Take median log period in each
cell, minimum one pair. Predict each cell median by the median of
eligible cell medians of the same type in each specified class.
Require all three references: other ID same setting (baseline), own
ID opposite setting (candidate), other ID opposite setting (control).
Autonomy predicts the candidate beats both. Personal identity can be
confounded with recording conditions even within setting. Repeat with
>=3 pairs per cell and excluding 5151 entirely, separately.

## 2 · Plasticity

Use every target with the immediately preceding qualifying wearer pair
in the same block. Let x be log period of that pair. From all raw Whale
2 starts in that block strictly before t take the latest two. Require
distinct starts, last aged at most 10 s, interval <=15 s. Let z be their
log period. No lookahead to that role's later starts or endings. Record
support before next-wearer eligibility. Baseline x. Predict x + a(z-x)
with a fitted by minimizing mean squared log error over training dates
(equal dates, equal cases within), clipped to [0,1], zero if denominator
zero. Compare the same-ID coefficient with pooled coefficient (all IDs),
and no pull. Require >=3 same-ID training cases. Sham rotates z forward
one row per date (tag, start, row order) across eligible windows before
the training requirement, refitting same-ID weights. Also score only
shifted dates with at least two windows as targets. Check excluding
sw106a (assignment concern #1671), and excluding 5151, refitting.
Positive individual pull should beat all alternatives and generalize.
A role can aggregate animals and apparent convergence can be regression
to the mean. No timing order claim beyond the raw recorder marks.

## 3 · Context memory

Use the same cells as 1, requiring own ID same setting vs own ID opposite
setting, also comparing to own ID ignoring setting (median across both
sets of cell medians). Expect same setting to beat both. Repeat requiring
both same and opposite references on each contributing reference date
to reduce calendar confounding. Same sensitivities as 1.

## Decision

Absolute log errors for cells, squared log errors for plasticity. Average
loss within ID and date, then equally across dates within ID, then across
IDs. Require >=3 test IDs and >=5 dates, lower loss than all comparators,
strict majority of ID wins vs each and positive gains after deleting
any one evaluated ID or date (fixed predictions). Require retained gain
without 5151 on at least two IDs. Missing support is inconclusive.
Show deletion range and individual failures. Depth is primary for 1 and
3. Secondary settings cannot rescue a failed primary. No discovery change.

## Dated challenge after primary scores

2026-12-22. Having seen the dense-cell reversal for autonomy and lower
pooled than individual error on 209 returns, diagnose two confounds.
For each primary depth cell comparison (1 and 3), draw one interval
uniformly within the target and one within a uniformly chosen eligible
reference cell. Average absolute errors exactly over all draws before
the same ID-date weighting. Each comparator now gets one example.
For 2 compare pooled pull to the identical fitted rule pulling to a
constant (training date-balanced mean of wearer target log periods),
to the pooled rotated cue and to an intercept plus x (weighted least
squares with each training date given unit mass). Use identical 209
targets. These checks cannot promote a failed gate.

2026-12-22 final diagnostic after shrinkage (.05613 vs .06966 pooled).
A convex combination cannot separate partner information from regression
to the mean. On the same 209 cases compare unrestricted date-balanced
least squares using intercept, x, current duration, onset depth, absolute
vertical speed and age in seconds of the last role 2 onset against
adding z, rotated z or z plus its interaction with x (raw product).
Use minimum norm solution, no clipping. No confirmatory claim.

2026-12-22 audit of the conditional result (.058845 to .057604).
Recompute with decimal clocks and normal equations, inspect slope signs
and repeat paired addition of z to just intercept and x on the same rows.
Also run both comparisons forward only (same 155 as pull-past), skipping
folds with no eligible target. This probes sensitivity to nuisance terms
and calendar direction after seeing gains on 9/10 dates.

2026-12-22 stopping check. Both adjusted and minimal slopes are positive.
A shared local calling rate could generate this. Require a second preceding
valid wearer period on top of the pull screen (three training windows
per same ID after restriction). Add its log to the six baseline columns.
Compare adding z vs adding the preceding eligible z in the same tag and
restored REC, wrapping within block, removing singleton blocks before
fitting. Both date splits, weighted least squares as above. Report all
sizes. This is the last diagnostic on these recordings, regardless of sign.

## 2026-12-23 · Requested audit before new scores

Follow [@lwroo's comment](https://github.com/DenisSergeevitch/whales2human/pull/1828)
on the previously scored 133 forward returns. This is a post-review
diagnostic of the rotation, not another attempt to pass the original
gates. The review already disclosed 31 identical rotated pairs and
32 cases with no new start. Recreate the final forward folds and weights
unchanged. Track exact ordered role-2 row pairs for the actual and rotated
feature and report contributions to total error gains with original
weights. Split by how many actual starts strictly follow the prior
wearer onset (0, 1 or 2). Report exact onset ties separately if present.

On the one- and two-new-start cases require the last two raw role-2
marks strictly before the preceding wearer onset within the same restored
block, last age <=10 s and period in (0,15] at that earlier cutoff,
just as at the current cutoff. Freeze each original forward fit with
the actual cue. Replace only the period feature by the previous log
period at prediction time, preserving current age and all other inputs.
Compare squared log error on identical rows, averaging within date and ID,
then dates within ID, then IDs. Show both forecasts, history only,
date and ID breakdowns, fixed-fit ID and date deletion gains, and
exclusion of 5151. Seek lower error with the update, majority ID wins,
positive gains after all deletions and at least three IDs and five dates.
A failure or insufficient support leaves the update unestablished.
Verify from raw starts independently. No new data or confirmation.
