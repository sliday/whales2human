# Within-recording coda density and catalogue-label disagreement

**Slot 62 · exploratory reanalysis · plan frozen before scoring**

## Question and scope

Within a single tagged recording, are catalogue type labels less often in exact agreement when other codas are locally denser? The endpoint is disagreement between the two existing S19A fields `guy_coda_type` and `decision_tree_coda_type`. This is a label-consistency audit only: neither label is ground truth, and disagreement is not a calibrated confidence or annotation-quality measure. There is no caller, recipient, predicted behavior, or biological horizon in this test.

The sole input is the pinned Assayag et al. S19A retagged table (source entry [S19A](../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The CSV is used read-only outside the checkout. Its standalone dataset license is unclear; publish no input rows, row-level values, or outputs that reconstruct them. All used dates and records have been examined in prior S19A work. This is exploratory, not a replication or holdout test. Results from different tags, records, or codas on a calendar date are dependent; inference is date-clustered and makes no biological replication claim.

Closest work is T02 mark-quality [#1769](https://github.com/DenisSergeevitch/whales2human/pull/1769), which compared human/automatic whole-coda label agreement by an external URN noise class on overlapping, previously examined records. This test asks about within-record local coda density, not URN noise. Unlike #1769's source-level noise contrast, the S19A file supplies no received-level or SNR field, so no level control is available here. #1512 also examined when codas are listed within jointly annotated exchanges; it did not test local density against type-label discordance.

## Frozen definitions

1. Read all table rows. Normalize `Date` by replacing Hebrew month names with their numeric month as in `tools/check_corpus_hygiene.py::normalize_s19a_date`, then parse either `D-M-YYYY` or ISO `YYYY-MM-DD` to the same ISO calendar date. Keep each recorder as its own stream; a record key is exact trimmed `Tag`, normalized date, and exact trimmed `REC`. No tag-level coda deduplication is attempted: re-recorded physical events remain separate dependent annotations, and dates are the uncertainty clusters.
2. A usable outcome row has finite numeric `TsTo`, integer `nClicks >= 2`, and both type fields present after trimming, Unicode NFC normalization, and lowercasing. Empty strings and the existing unclassified tokens `noise`, `-noise`, `i`, `na`, and `#n/a` are not usable labels. Outcome is 1 when the two remaining label strings differ exactly and 0 when they match. Report counts of excluded rows and missing/unclassified labels, without treating them as discordance.
3. For each usable-timing row, local density is the count of **other** S19A rows with finite `TsTo` in the same Tag/date/REC and within the inclusive interval `[TsTo−60 s, TsTo+60 s]`. Rows without usable labels still contribute to density. A row never counts itself. No cross-REC or cross-tag rows contribute.
4. In each record key, compute the median local density over rows with usable timing. Label a row high density only when its count is strictly above that median; counts at or below the median are low. Records lacking either side have no within-record contrast. Define elapsed-time decile from that record's minimum and maximum finite `TsTo`: `floor(10*(t−min)/(max−min))`, capped at 9; a zero-span record is excluded.
5. The matched cell key is record key × exact `guy_coda_type` × integer `nClicks` × elapsed-time decile. Retain only cells with at least one usable low- and one usable high-density outcome. For each cell calculate the high-minus-low disagreement-rate difference. Average cells equally within each record, records equally within each normalized calendar date, then dates equally. This is the primary percentage-point contrast; positive values mean more disagreement in locally denser windows after matching on the catalogue form label, click count, and coarse within-record time.

## Decision and uncertainty

Print the total/usable/excluded row counts, matched cells, records and dates, the primary contrast, every date's contrast, and the leave-one-date-out range. Obtain a 95% percentile interval from 9,999 resamples of normalized dates with replacement using Python `random.Random(62023)`; keep each sampled date's full set of matched cells and average sampled date estimates equally. This interval describes only sensitivity across the reused dates.

Call the narrow association supported in these exploratory rows only if at least five dates contribute, the primary contrast is positive, the bootstrap interval's lower endpoint is above zero, and every leave-one-date-out contrast is positive. Otherwise report failure of this prespecified criterion; fewer than five dates is inconclusive for the date-level criterion. No alternate window, cutoff, outcome, or covariate is substituted after scoring. The main rival is selection/composition: dense periods may contain different recorded forms, times, levels, noise, or annotation opportunities. Exact form/count and time matching addresses only the named variables. Without level or continuous audio this test cannot separate density from received level, range, masking, or which intervals were selected for annotation, and cannot establish missing-coda rates, caller identity, hearing, causation, or meaning.

## Reproduction command

After Draft verification, from the worktree root with the pinned CSV available outside the checkout at `$D/S19A/retag.csv`, run:

```sh
python -I experiments/s19a_density_disagreement.py --retagged "$D/S19A/retag.csv"
```

The scorer and independent recount will be added only after Draft verification. No outcome has been scored for this plan.

## Dated implementation clarification · 2026-12-23

The completed scorer used `rng = random.Random(62023)` and, for each of 9,999 replicates, `rng.choices(sorted(ISO_date_keys), k=len(ISO_date_keys))`; the sampled date estimates were averaged with replacement. The reported percentile endpoints use linear interpolation at position `p * (B - 1)` in the sorted bootstrap values for `p = .025` and `.975`. This clarifies the sampler used and does not change the frozen test. In the final aggregate, 18 of 3,933 rows were omitted solely because their Tag/date/REC record had zero `TsTo` span; no rows were missing/unclassified or had fewer than two clicks. Of 867 matched rows, 16/410 low-density and 20/457 high-density rows disagreed. Exact within-cell contrast was zero in 56/73 cells and date contrast was exactly zero in 8/11 date groups; only D03 (−1.4623 pp), D04 (+5.00 pp), and D05 (+3.4524 pp) were nonzero. The two positive dates drive the modest positive average, while the broad interval and sparse/nonvarying strata leave low power. The 8/11 count is the exact equality test in both implementations; it is not a rounded near-zero count.
