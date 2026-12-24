# T02 · Do changes of onset period travel in either direction?

2026-12-22 · @Nafarion with OpenAI Codex · before outcome extraction.
A local extension of [#1759](https://github.com/DenisSergeevitch/whales2human/pull/1759)
found a small post-score gain from the other role's period on reused
Dominica dates. Here **change** must add beyond its latest level, and
transfer across annotation teams. [#1267](https://github.com/DenisSergeevitch/whales2human/pull/1267)
and [#1740](https://github.com/DenisSergeevitch/whales2human/pull/1740)
motivate persistence and wrong-pair controls. No pause or joining test.
Issue #1062 offered no ready new localized pairs for these histories.

## Inventory and clock

All exploratory. Use all 14 registered S19A dates dm106,114,119,061,
078,085,090,091,097,100,103,115,133,134 as development, including
spent dates. S01 overlaps them. As in #1759 split sw061b00 using the
unique sw061b S01 REC characters 7–9 within .0001 s of TsTo. Block by
tag and restored REC. Retain every TsTo for Whale 1 (wearer label)
and 2 (other). Ignore further roles for primary, also exclude entire
blocks containing any third label as a check. No noise or ID filters,
no inference that role 2 is one individual.

Transfer once with unchanged S19A models to S04 May 20 and 23 2018,
two previously used dates outside the fit. Use the 27 launch worksheets
from inputs.sha256, no overlapping sw140b 19/21/26. As in
[May joining](../may-wearer-join-plan.md) take first sheet from row 2,
exclude whole sheet if any column B outside 0 and 1, use minimum
nonempty click time from E onward, skip blank trains. Block by file.
Focal 1 wearer, 0 pooled other. No specific source attribution. Both
tables use one recorder per block, seconds as written, no offset. No
direct path, echo, clock correspondence or heard order established.
No second tag copies joined. All views grouped by date.

## Windows and fits

Order each role within block by time then source row. At an onset t
of the target role, take its latest two consecutive periods ending
there and the other role's latest two consecutive periods ending
strictly before t, last other onset at most 10 s old. All periods
in [1,15] seconds, never bridge a rejected interval. The floor
limits fragments and the ceiling follows #1759. Record pre-outcome
support. Require three further consecutive target periods in that
range for matched horizons. Conditional on continued marks, no
prediction of silence. No future input except this eligibility.
Report support separately by cue sign. Also score all available
one-step cases. Sensitivity require last other start >=1 s old
to reduce near-coincident marks. No interpretation as reaction time.

Let x0,x be previous and latest log target periods, z0,z likewise
other role. Predict each of the next three log periods minus x.
Equal total weight per training date then equal windows. Ordinary
least squares with intercept, x0,x,z and age in seconds vs adding
z-z0. Compare also with no change and adding a placebo instead:
cyclically move z-z0 forward one eligible target within block in
time order, wrapping, both train and test. Diagnostic only. Primary
and all variants require >=2 eligible targets per block per direction
to allow rotation. Train separately per horizon and direction, omit
test date and its calendar neighbors. S04 uses all S19A dates, no
refitting or selection on May. Score mean squared log error per
date, average dates equally. Show wins, per-date results, gain
range deleting one date with fits fixed. Require >=5 S19A dates,
strict date majority, lower loss than all controls, positive gain
against baseline under every date deletion and improvement over
baseline on both May dates. Missing support leaves transfer unresolved.

1. Attraction. Forecast wearer from other. Expect positive change
slope (acceleration predicts shorter periods and vice versa) in
majority of folds and all-date fit, one-step loss gate above. Show
gain separately for positive and negative cues. Adjusted slope is
conditional on latest period and can reflect history smoothing.
2. Delay. Compare identical windows, expect largest baseline gain at
step one. Only name a peak if winner passes attraction gates and
stays largest deleting any one S19A date and on both May dates.
3. Asymmetry. Refit step one both directions restricting to blocks
qualifying in both. Average losses within block then equally across
blocks per date. Compare fractional baseline loss reduction, predict
other-to-wearer larger. Require stronger direction passes gates and
difference stays positive deleting any date and on both May dates.
No inference about an individual leader from a pooled channel.

2026-12-22 post-score diagnostic. After opposite transfer and development
gains, count actual sign agreement at step one for positive and negative
other changes separately on the primary sample. Compare one-row rotation
within block, treating zero target change as no match and omitting zero
cues. Report date means by actual or rotated sign and raw fractions.
Also compare against adding only the older period instead of the contrast:
given z this is algebraically identical, so timing cannot isolate acceleration
from period history. No claim upgrade. For direction average the per-date
fractional differences and inspect deletions and pooled-loss ratios.

2026-12-22 final descriptive audit on stored predictions only. One-step
rotation can exaggerate sign differences for alternating intervals.
Compare raw agreement with its exact expectation over all circular
shifts including identity in each block (product of sign frequencies).
For direction compare the observed date contrast with a ratio of
date-mean losses and with an unweighted mean of paired block gains
in absolute loss. No new fits, data or hypothesis gates.

2026-12-23 · Review diagnostics after reading [@siriusfreak's
recount](https://github.com/DenisSergeevitch/whales2human/pull/1830#pullrequestreview-6471640522).
The reviewer supplied the expected scale, data limitations and March 2
result before this check. Use all 12 development dates with fixed
step-one forecasts. Compute sample standard error across dates and
a paired percentile bootstrap, resampling 12 dates with replacement.
Enumerate multiplicities with multinomial probabilities. Report gains
as a fraction of the original mean baseline loss and separately of
each resampled baseline. Repeat combining dates with identical training
sets into equal-weight groups. Neither analysis captures refitting
uncertainty. Separately refit all forecasts excluding each development
date from the sample, retaining calendar exclusions. For each refit
report the remaining-date deletion gate and both May outcomes.
Count distinct cue triples by source rows and block, extra labels in
the block and all gaps under 1 s between consecutive starts by role
inside the input blocks, before any history screens. No new gates.
