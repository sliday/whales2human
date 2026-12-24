# Slot 50 plan · Does judge agreement enrich a Gulf coda motif?

@SeiOkami with Codex · 2026-12-23 · exploratory audit of already judged observations; frozen before computing any vote-by-motif result

## Question and closest work

Among four-click coda candidates from the 40 whole-hour Gulf sample in [T-1765](../theories/current/gulf-codas.md), are two judges more likely to agree on the calls with the previously defined close-pair/two-wide-gap rhythm? If so, selecting only unanimously accepted calls can make that structure appear more frequent. The closest result is [#1765](https://github.com/DenisSergeevitch/whales2human/pull/1765): it reported 24 such calls among 1,705 four-click calls in the 40-hour sample, and reported aggregate card-vote totals, but did not compare this rhythm with card agreement. [T-840](https://github.com/DenisSergeevitch/whales2human/pull/840) found model confidence tracked agreement with catalogue labels, not independent truth. Neither result settles this question. All cases here were already examined; this is exploratory, not replication.

## Frozen inputs, scope and linkage

Use only the published derived tables `experiments/gulf-codas.csv` and `experiments/gulf-codas-second.csv`, at SHA-256 `de93f4419e1d7869c4d737a918eca5664a5bd64fdb7a2aa0356ba2567db0679d` and `dc16eb1e0a4ace153f871089ce82a314d74aef3f6fcd2698db4f22abd546013e`, respectively. A candidate card is a row whose `what` is `loud`, `run` or `both`, linked to exactly one coda-table row by `(hour, round(start, 4), clicks)`. Keep only linked rows with `kind=coda` and `clicks=4`; exclude hidden controls, shams, seven-July development cards, and non-codas. Duplicate keys or unlinked candidate cards abort the analysis and are counted before abort. Do not recover a missing link by tolerance or fuzzy matching.

The motif is fixed from the 7 July development definition: exactly three gaps, in milliseconds, with `36 <= g1 <= 65`, `215 <= g2 <= 300`, and `170 <= g3 <= 290`. It is not refit. The unit is one card/candidate coda, and the join must be one-to-one. Repeated calls within an hour and hours within a date are dependent; no animal or encounter identity is known.

## Comparison and decision

For each eligible card, judge agreement is `1` when the stored `yes` count is 0 or 2, and `0` when it is 1. The primary comparison is the paired difference in agreement rate for motif versus non-motif cards. Create non-reused pairs within exact `(what, hour, floor(level_db / 3))` strata. Within each stratum, sort motif and non-motif cards by `level_db`, pair in ascending order of absolute level difference, and break ties by lexicographically smaller motif card ID then control card ID. Every card is used at most once. Unmatched cards are counted and not scored. The fixed 3 dB strata and the card class/hours control gross level and sampling differences; residual acoustic visibility remains a rival.

Require at least 10 pairs from at least 5 distinct hours, spanning at least 3 calendar dates. Otherwise the test is under-supported and inconclusive. Report pair counts, exact agreement proportions, paired difference overall and per date, all unmatched cards, and the largest-hour omission. A candidate label-reliability enrichment requires an overall difference of at least +0.20, a positive difference on at least two thirds of represented dates, and a difference of at least +0.10 after omitting the largest hour. A difference at or below 0 retires this enrichment prediction for these cards; intermediate or contradictory results are inconclusive. These thresholds are descriptive decision gates on this finite reused sample, not population confidence limits or biological evidence. Also show the full `yes=0/1/2` distribution by motif status and the fraction unanimously accepted (`yes=2`), without using these secondary values to change the decision.

## Failure modes, rights and replay

The motif may itself be easier to see and judge; cards were selected by a detector; card votes are binary judgments, not calibrated confidence; one recorder and repeated dates limit scope. Judge agreement is not truth, unanimous rejection is still agreement, and the analysis cannot show whales produce the form or that it is a biological category. T-1765's 40-hour sample is from the same S6 deployment and is already spent; 7 July was used to define the motif and is excluded from scoring. No independent groups or holdouts are claimed.

Reuse only the published derived measurements and votes; credit BOEM, Cornell University and WHOI via NOAA's SRHGOM collection (DOI 10.25921/5zsb-7z22) under its NCEI terms, as recorded in [SOURCES.md](../SOURCES.md#srhgom-gulf-rockhopper-recordings). Do not redistribute audio or locations. After authorization, replay from the repository root with `python -I experiments/gulf_motif_agreement.py`; the script must print linkage/exclusion counts, every matched pair, the specified summaries and decision. No result has been calculated yet.
