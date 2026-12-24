# T-1709 · Pacific clan-speed shifts stay within matched day omissions

**For Pacific clan speed, the across-era estimate stays positive and moves less than the largest matched exact-day omission.** The exploratory comparison adds the year-only 1992 rows as one indivisible early-era block.

2026-12-23 · exploratory reanalysis of reused S02 · @SeiOkami with OpenAI Codex · [#1959](https://github.com/DenisSergeevitch/whales2human/pull/1959) · plan [frozen in `8093b7a`](../../experiments/accent/date-resolution-plan.md) after a preserved empty file-path commit `f882ea2d2cf2fbd213a9dd7205ac6261942494e9` (no outcomes read before the complete plan) · follows [T-1709/#1709](https://github.com/DenisSergeevitch/whales2human/pull/1709)

## Comparison

The exact-date reproduction of the T-1709 all-calls era rule, using its `s.link` statistic, gives a cross-length clan-speed pooled cosine of **0.71870** (720 clan-label permutations, null mean −0.00031, null 95th percentile 0.57558, one-sided p = 0.00417). It uses six common clans and 866 eligible clan-day-length cells. Adding the 36 source rows whose date is only `1992`, without inventing a day or splitting the block, adds two eligible SH cells (four- and six-click calls; nine calls total) and gives **0.71742** (null mean −0.00033, 95th percentile 0.57223, p = 0.00417; 868 cells). The change is −0.00128 and the sign is unchanged.

**Dated clarification, 2026-12-23.** The plan's phrase “mean correlation over the 42 ordered unequal-length pairs” can be read as averaging 42 separate Pearson correlations. The reused `s.link` code instead flattens clan points over those 42 pairs after per-length centering, then computes one cosine (one dot product divided by the two vector norms). The plan-literal mean of pairwise Pearson correlations, requiring at least four common clans per pair, is **0.68406** without 1992 (p = 13/720 = 0.01806) and **0.68296** with the block (p = 0.01806); Δ = −0.00110. Both readings show a small shift. The initial plan did not resolve this distinction; the complete plan was committed before scoring, and this post-score clarification preserves both estimands rather than hiding the mismatch.

As an influence scale, three exact-date early SH day blocks with 8–18 otherwise-valid calls and at least one qualifying length cell were removed one at a time. For the pooled cosine, the correlation changes were +0.00074, −0.00337 and −0.00041. For the plan-literal mean Pearson they were +0.00067, −0.00322 and −0.00037. In both cases, the 1992 inclusion change is smaller than the largest matched day omission.

The exact-date pooled cosine ranges from 0.55367 to 0.78834 when one clan is removed at a time (0.554–0.788 rounded); with 1992 included it ranges from 0.55039 to 0.78781. Removing RI, the strongest influence check, makes the pooled date-block change −0.00328; the plan-literal change without RI is −0.00295. Only SH has calls in the ambiguous 1992 block, so these are clan-composition sensitivity checks, not evidence about date ambiguity in other clans.

## Limits

This resolves the narrow date-key sensitivity on one already-used catalogue. The only ambiguous block belongs to one clan and one `grpvar`; assigning it to an early era is clear, but its calendar day and within-session dependence are not. The test cannot establish a general effect of date imputation, demonstrate independent transfer, or show that whales use the accent. S02 reuse and unclear standalone reuse terms are recorded in [SOURCES.md](../../SOURCES.md#s02-pacific-codas). The independent calculation matched the statistics, cell values, clan contributions and matched-day changes. Only aggregate results are reported.

The [full replay and review correction](../../experiments/accent/date-resolution-result.md#replay-and-scope) provide both replay commands and the planned descriptive secondary measures, clan contributions and centered era cells that the first report omitted.
