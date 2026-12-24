# Frozen plan — Does coda spectral class predict the wearer's next coda timing?

**Owner:** @weals-theater · **Agent:** OpenAI Codex · **Date:** 2026-12-24  
**Status:** exploratory plan. Freeze before scoring the same-wearer latency outcome.

## Question

S58B assigns the tag wearer's coda a manual spectral category `a` or `i`. Does that category predict when the same tag wearer starts its next annotated coda, after matching for current coda type and size and the wearer's recent pace?

This is a same-wearer timing question. It does not identify a listener or test whether the category has meaning. A result would show only an association with subsequent recorded timing.

## Cue and outcome

- **Trigger:** an S19A coda with Focal = 1, Whale = 1, joined to a focal S58B `codamd.csv` row with `handv` in `a/i` and duration agreement within 1 ms.
- **Trigger end:** `TsTo + sum(ICI1 … ICI[nClicks−1])`; require at least three clicks and positive finite intervals through the last click.
- **Target:** the earliest later S19A coda in the same `Tag` and `REC` with Focal = 1, Whale = 1, and a start strictly after trigger end and within 10 seconds.
- **Outcome:** seconds from trigger end to target start. If no target is annotated within 10 seconds, the outcome is unobserved, not silence.
- **Intervening role:** if an annotated Focal = 0, Whale > 1 coda starts after trigger end and before the target, censor that trigger. Do not call it a self-timing response.
- **Ambiguity:** abstain if two eligible same-wearer target starts are within 2 ms of one another, or if a non-wearer start is within 2 ms of the same-wearer target. If the two triggers in a matched pair point to the same next wearer coda, drop that pair.

## Exclusions and matching

Exclude a trigger if an annotated non-wearer coda in the same date and REC overlaps its span `[TsTo, TsTo + Duration]`. This overlap rule is fixed before scoring in light of the review of [T-2662](https://github.com/DenisSergeevitch/whales2human/pull/2662).

Make non-reusing `a/i` pairs within `Date × Tag × REC × nClicks × guy_coda_type`. Require the trigger starts to be within 60 seconds, the current coda durations to be within a factor of 1.2, and the previous same-wearer start-to-start intervals to be within a factor of 1.2. The previous wearer coda must end before the trigger starts and must have started no more than 30 seconds before it. Greedily choose the nearest start-time pair, then break equal-distance ties by S19A source row order. Normalize English and Hebrew month names to ISO dates before all grouping. Never pair across dates, recordings, or tags.

Report eligible trigger and outcome counts by date and label, and pair counts per date. The date is the uncertainty unit. Same-day tags can contribute within-date pairs but cannot create extra date clusters.

## Score and decision rules

For each matched pair, compute `log10(latency after a / latency after i)`. Average pairs within date, then give each date one vote. Positive values mean the same wearer waited longer after `a`.

Use the exact two-sided date-level sign-flip test, with alpha 0.05, and a 95% date-cluster bootstrap interval from 20,000 resamples with fixed seed 20261224. Also report the 90% interval for the equivalence gate. The smallest effect of practical interest is a 20% latency ratio (`abs(delta) >= log10(1.2)`); this is a design threshold, not a biological constant.

- Call a difference detected only if the 95% interval excludes zero, exact sign-flip p < 0.05, the estimate reaches the 20% threshold, the sign agrees on at least two thirds of dates, and leave-one-date-out estimates do not reverse it.
- Call differences of 20% or more excluded only if the 90% date-cluster interval is entirely within `±log10(1.2)`.
- Otherwise report inconclusive. Require at least 30 pairs, six dates, and five pairs on every scored date; below any floor, report an evidence gap and do not interpret an effect.
- The automated S58B label is a sensitivity check only. No eligibility, cutoff, or outcome change after viewing the primary score can replace this analysis.

## Rival and interpretation

The strongest rival is a caller state that affects both spectral category and its own next-call timing. Matching type, click count, coda duration, and recent wearer pace reduces some of this structure. Depth, social activity, breathing, annotation coverage, and detection can still change both the cue and observed latency. A positive self-timing association would make the same-wearer state explanation more plausible for the other-role timing explored in T-2662; it would not establish a social signal. A null result would not establish that the other-role timing is a response.

## Prior work and reuse

- [T-58](../../theories/current/spectral-entry.md) tested the same spectral categories as predictors of which local role starts next; held-out forecast improvement was not shown.
- [T-445](../../theories/current/vowel-switch.md) tested whether an intervening other-role coda predicted a change in the wearer's next spectral class. It found no clear held-out gain, but did not test next-coda latency.
- [T-189](../../theories/failed/identity-reply.md) used a different cue and predicted the other whale's next coda, not the caller's own next-coda latency.
- [T-2662](https://github.com/DenisSergeevitch/whales2human/pull/2662) tests latency to the next annotated other-role coda and is inconclusive after overlap and shared-outcome checks.

This is another analysis of previously used S19A/S58B records, not an independent biological replication.

## Inputs and replay

Use the pinned S19A retagged DSWP table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and S58B `codamd.csv` (SHA-256 `e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899`). Inputs remain with the source repositories; separate table terms are unclear. Add standard-library scoring and an independent recount with separate CSV readers. Both must agree on eligibility counts, pair-list hash, date estimates, intervals, and verdict. Do not publish source rows, spectra, or recordings.
