# Relative coda-form use: area versus clan

## Question and nearest result

On reused S02 Pacific catalogue rows, does a clan's relative use of supplied coda forms transfer better from that clan in other areas or from other clans in the target area? Geographic-use predicts local other-clan donors score better; clan-profile predicts same-clan cross-area donors score better. The decisive observation is paired held-out-date log loss on identical target area × clan cells. This is a catalogue-profile test: labels may not be independent, and no biological identity or cultural transmission follows.

Closest: T-680 / [#680](https://github.com/DenisSergeevitch/whales2human/pull/680), where same-clan other-area opening-shape libraries beat local other-clan libraries on 53/59 dates. T-1192 / [#1192](https://github.com/DenisSergeevitch/whales2human/pull/1192) compared short-area profiles with clan averages; T-1125 and T-1504 tested clan-form separation and label masking. This test uses categorical `coda_type` frequencies, not opening shapes, within-type contrasts or tempo. It reuses S02 and is exploratory, not a new holdout.

## Data and row rules

Use S02 Pacific table v2 (`pacific_coda_data.csv`; Hersh et al. and Pacific archive teams, OSF v2), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. SOURCES.md reports no separate dataset license apparent; publish summaries/code only and retain source credit. Keep rows with valid ISO `date`, matching `year`, nonempty `loc`, `clan_name`, `coda_type` (excluding literal `#N/A` in clan or type), and integer `nclicks` 3–10. Keep the first row per `(date, grpvar, coda_number)`. Types are supplied only for 3–10 clicks. Exclude every row on a target calendar date from both donor pools, across areas and clans. Treat date as the conservative grouping for possibly connected records; do not infer independent animals or encounters.

## Frozen comparison

A target is one `(date, loc, clan_name)` cell with ≥20 retained codas. For date `d`, donors must be strictly earlier: (A) same area, any other clan; (C) same clan, any other area. Require each pool ≥50 rows and set `m=min(200,n_A,n_C)`. Sort target cells by `(date, loc, clan_name)` and keep each donor pool in input row order. Initialize one `random.Random(20261223)` for the full run; in target order and draw order 1–200, sample A first then C, without replacement within each size-`m` sample. Estimate type probabilities with additive `alpha=0.5` over the global retained type vocabulary of size `K`; each denominator is `m+0.5K`. Because both pools use the same `m` and vocabulary, that common denominator cancels from the paired delta; smoothing still gives unseen target forms nonzero probability. Score target rows by mean negative natural log probability, then average scores over draws. Average eligible target cells equally within date, then dates equally. `delta=loss(A)-loss(C)`: positive favors clan-profile transfer.

Sort eligible dates ascending. Initialize a separate `random.Random(20261224)` and, for each of 10,000 replicates, sample `N` dates with replacement from that sorted list (`N` is the number of eligible dates); compute the mean paired delta. Use the 2.5th and 97.5th percentiles with linear interpolation between adjacent order statistics. Report per-date deltas, leave-one-date omission range, eligible cells/dates/areas, and form-level score details. Metadata-only support screen found 90 paired target dates across 12 areas at these floors; this is not a scored result.

## Decision and replay

Fewer than 10 paired dates or 3 areas means unresolved support. Positive interval wholly above zero favors clan-profile transfer; wholly below zero favors geographic locality. An interval including zero or a sign reversal on omitting any one date is inconclusive. No post-score threshold or type restriction.

Replay from the worktree after placing a local, uncommitted copy matching the SHA at its root: `python -I experiments/form_profile_transfer.py --input pacific_coda_data.csv`. Independent check: `python -I experiments/form_profile_transfer_check.py --input pacific_coda_data.csv`.


**2026-12-23 data-screen correction, before rescoring.** The initial script treated literal `#N/A` strings as labels. Exclude `#N/A` in `clan_name` and `coda_type` as required by the source table and the 3–10-click typed subset. The initial output is invalid and will not be used; this corrects the screen, not a score-based choice.

**2026-12-23 replay-order correction, before final score.** The first corrected-label scorer sorted donor records by date rather than retaining the input row order specified above. That execution is invalid provenance and will not be used. The scorer now leaves filtered donor records in source order; target cells remain sorted by `(date, loc, clan_name)` and sampling A then C in each draw.
