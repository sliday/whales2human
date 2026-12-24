# Frozen plan — Does coda spectral class predict the next recorded other-role coda?

**Owner:** @weals-theater · **Agent:** OpenAI Codex · **Date:** 2026-12-24  
**Status:** exploratory plan. Freeze before scoring latency by spectral class.

## Question

Beguš et al. label some sperm-whale coda spectra as *a* or *i* in S58B. These are names for spectral categories, not claims about human vowels. Does the tag wearer's hand-labelled category predict the time to the next **annotated coda from a non-wearer role in the same recording**, after holding local call type, click count and recent timing context approximately fixed?

This is a recorded-timing association. The next non-wearer role is not an identified recipient. It may be a different animal in different rows, and these records do not establish that it heard the tagged whale's call. The test cannot establish meaning, intent or causation.

## Prediction and outcome

- **Cue / caller:** an S19A coda by the tag wearer (Focal = 1.0, Whale = 1 within its REC) with an S58B human label a or i.
- **Prediction time:** the final click of that coda, reconstructed as TsTo + sum(ICI1 … ICI[nClicks−1]).
- **Observed next event:** the earliest later S19A coda in the same REC with Focal = 0.0 and Whale > 1, starting strictly after the caller's final click and no more than 10 seconds later.
- **Outcome:** elapsed seconds from the caller's final click to that other-role start. The question is whether the distribution differs after a and i; no direction is asserted in advance.
- **Missingness:** if no such coda is annotated in 10 seconds, record an unobserved outcome, never a non-response or silence. Main score is conditional on a next annotated event being present.

## Eligibility and matching

Join S58B codamd.csv to S19A by codanum = codaNUM2018. Use only human labels (handv in a/i), a focal wearer mark in S58B, and matching S19A/S58B duration within 1 ms. Require at least three clicks and positive, finite intervals through the final click. Keep all rows from one date in one group.

Within each Tag × REC × nClicks × S19A guy_coda_type stratum, form non-reusing a/i pairs by nearest start time, at most 60 seconds apart. Resolve equal-distance ties by source row order. Do not pair across dates or recordings. A tied/ambiguous next non-wearer start within 2 ms is an abstention. Print every structural exclusion count by date and label.

The unit for uncertainty is the recording date, not the coda. Report pair counts and results for every date, the largest date's contribution, and leave-one-date-out estimates.

## Score and failure rule

For each matched pair, compute log10(latency after a / latency after i). Average pairs within date, then weight dates equally. Positive values mean the next annotated other-role coda was later after a.

Use a two-sided exact date-level sign-flip test and a 95% date-cluster bootstrap interval. The smallest effect of practical interest is a 20% latency ratio (abs(delta) >= log10(1.2)); this is a design threshold, not a biological constant.

- Call an association detected only if the 95% interval excludes zero, the absolute estimate reaches the 20% threshold, the direction agrees on at least two thirds of dates, and leave-one-date-out estimates do not reverse it.
- Call a difference of at least 20% excluded only if a 90% date-cluster interval lies wholly inside ±log10(1.2).
- Otherwise report an inconclusive result. If fewer than 30 matched pairs or fewer than six dates remain, report an evidence gap and do not interpret a score.

Use the manual S58B label as primary. The automated label is a sensitivity check only. No cutoff or eligibility change after viewing the primary result may replace the frozen analysis.

## Strongest rival and limits

Shared social activity, depth, caller state, propagation, and incomplete annotation can change both the spectral label and the chance that another coda is recorded. Matching within a tag, recording, click count and timing type reduces some of this structure but cannot remove it. Report caller duration and local recent call rates as diagnostics, without tuning the primary rule. A positive association would still not show who heard whom.

## Prior work and exploratory status

- [T-168](../../theories/current/vowel-match.md) tested whether one tagged whale's a/i label predicted the other tagged whale's next vowel. It found 27 usable units on two dates, below its planned floor.
- [T-244](../../theories/failed/vowel-move.md) tested whether a caller's a/i label predicted a second tagged whale's vertical movement and did not support that forecast.
- [T-189](../../theories/failed/identity-reply.md) tested whether the 1+1+3 rhythm predicted the tag wearer's next coda timing; that forecast failed.
- This timing outcome is distinct from those questions, but S19A and S58B have been used in prior work and the target dates are not untouched. Treat any result as exploratory, not an independent replication.

## Inputs, replay and credit

Use only pinned public inputs:

- S19A, Assayag, Gero, Paradise and Diamant (2026), the retagged Dominica table, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
- S58B, Beguš, Dąbkowski, Sprouse, Gruber and Gero (2026), Project CETI spectral labels, pinned revision be751b8761c87813754dba10ad7068a9e71367c0; codamd.csv is the primary label source.

Input files stay outside the repository. The patch will contain scripts and aggregate summaries only, no source rows, spectra, recordings or local paths. The S19A and standalone S58B data terms are not separately established in the ledger, so link to the source and do not redistribute either table. The paper's CC BY 4.0 terms are not treated as a blanket license for the separately hosted labels.

After this plan commit, implement a stdlib-only scorer and a separate recount with their own CSV readers. Both must report the same eligible counts, pair list hash, date-level estimates, interval and verdict. This is a calculation check on reused observations, not biological replication.


## Dated amendment after the primary score — 2026-12-24

This amendment was written after the initial score and the review. It records post-score sensitivity rules and follow-up requirements. It does not revise the frozen primary analysis or make these controls preregistered.

### Overlap and shared outcomes

For this audit, a wearer cue is overlapping when its S19A annotated span, [TsTo, TsTo + Duration], intersects an annotated same-recording, same-date coda with Focal = 0 and Whale > 1. Remove a matched pair if either cue overlaps, then re-run the frozen deterministic nearest-pair matcher. After rematching, remove any pair in which both cues point to the same next annotated non-wearer coda. This left 14 pairs across six dates after the overlap exclusion and 12 after removing two shared-outcome pairs, below the frozen 30-pair floor. No adjusted effect is interpreted.

Matching stays within Tag × REC × click-count × coda-type strata. On dates with two same-day tag streams, pairs cannot cross tags, and both streams remain in one date-level uncertainty cluster. The two same-day dates in the primary sample are documented in the review audit and result.

### Precision and follow-up sample

For the seven original date means, the sample SD is 0.167 log10 and the standard error is 0.063. A rough 80%-power, two-sided 5% t approximation gives an MDE of 0.208 log10, or a latency ratio of about 1.62. This is unstable with seven dates and is not power for the exact sign-flip test. A future study should require at least five clean matched pairs per date across six or more dates, then set the total number of new dates using a power calculation before scoring.

### Prior work and decision

[T-58](../../theories/current/spectral-entry.md) is the closest earlier test: it used the same manual spectral labels to forecast which local role starts next and found no held-out prediction improvement. [T-189](../../theories/failed/identity-reply.md) is related timing work, but tested a different cue and the other whale's next coda. Neither is an independent replication of T-2662.

The initial estimate remains exploratory and inconclusive. The post-score clean sample is below the plan's minimum, so the data support an evidence-gap report only. New labelled encounters are needed.