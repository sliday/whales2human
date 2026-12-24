# W03 · Does one click ordinal move the IPI voice vote?

**Frozen plan, 2026-12-23.** @SeiOkami with OpenAI Codex. Exploratory measurement sensitivity on already examined observations; no new encounter or biological replication.

## Question and closest work

The published W03 voice check classifies paired calls using the absolute difference between their median per-click IPIs. Does deleting one recorded click-level IPI at any ordinal change a pair's frozen voice class, especially at the two decisive March 26 pairs? A measurement outlier is the rival; two whales with similar IPI, one whale producing two assigned trains, and source/echo ambiguity remain beyond this check. The closest result is [W03 voice check](../discoveries/paired-starts.md#voice-check), from [#77](https://github.com/DenisSergeevitch/whales2human/pull/77), which reports medians and ranges but no ordinal-deletion breakpoint. [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) checked 25 of 26 S01 row joins. This test distinguishes only whether the published median vote depends on one IPI entry; it cannot establish caller identity.

## Fixed data, unit, and rules

- Roster: all 19 published rows of `experiments/paired-starts.csv`, one adjacent cross-role opportunity each. S01 supplies 13 pairs (26 coda rows) from 2015-03-19, 2015-03-26 and 2015-03-31. S04 supplies six May 2018 pairs, with no S19A IPI coverage. Group descriptive tables by recording and date; do not treat clicks or overlapping opportunities as independent trials.
- Inputs: S01 `sperm-whale-dialogues.csv`, pinned revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`; S19A `dswp-2014-2016-retagged-maor-2025.csv`, pinned revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; and published paired-starts roster and thresholds. S01 table terms are not separately explicit despite the paper's CC BY 4.0; S19A code states Apache 2.0/MIT while dataset terms are unclear. Keep inputs private and publish no rows or IPI values.
- Join each S01 coda to S19A by exact `REC` and `round(TsTo, 3)` seconds; require exactly one S19A row. Use `IPI1`–`IPI40`, converted to decimal milliseconds. Exclude blank, numeric zero and sentinel 65535. The schema-only check found 12 fully joined pairs (24 rows) plus one pair with one coda unmatched (25/26 rows joined). Keep the partial pair as abstention; all six S04 pairs abstain for absent IPI source. Denominator is 19: report 12 scored, 7 abstained and reasons. No other exclusions or clock corrections.
- For each complete pair, baseline is each coda's median valid IPI and Δ = absolute difference. Preserve published classes: distinct if Δ > 0.10 ms; same if Δ ≤ 0.05 ms; ambiguous otherwise. Echo-like means same class and maximum absolute difference of corresponding S01 ICI gaps < 2 ms; a gap difference exactly 2 ms is not echo-like. Report all pair classes, not just decisive pairs.
- Sensitivity: for every valid IPI ordinal on either coda, remove that entry only, recompute both medians and Δ, then reclassify. A removal is eligible only when at least three valid IPIs remain in that coda. Record every eligible ordinal and class transition; the breakpoint is 1 if any single deletion changes the baseline class, otherwise report “not reached by one deletion” (no multi-deletion search). Do not label an ordinal “suspect” from its observed value. Compare each ordinal's leverage with deletion at all other ordinals and report the same-ordinal deletion on the partner coda as a paired ordinal control. No threshold tuning, randomization, p-value or pooled click-level inference.

## Decision, failure, and replay

The narrow robustness check fails if either decisive March 26 pair changes from distinct to same or ambiguous after any eligible single-ordinal deletion; it passes only if both stay distinct under every eligible deletion and each coda has at least one eligible deletion. If a coda has fewer than four valid IPIs, deleting one leaves fewer than three: mark its deletion test **untestable**, not stable. Missing joins also stay abstentions and cannot pass. A pass means only that the published distinction survives one-entry deletion under these rules, not that there were two whales or a response. Publish per-opportunity baseline classes, eligible/ineligible deletion counts and reasons, class transitions, abstentions and minimum breakpoint; retain counterexamples.

Verify hashes and run the analysis plus a separate standard-library checker:

```sh
python -I experiments/w03_ipi_ordinal.py ../private/sperm-whale-dialogues.csv "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" ../private/w03-ipi-ordinal-primary.json
python -I experiments/w03_ipi_ordinal_check.py ../private/sperm-whale-dialogues.csv "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" ../private/w03-ipi-ordinal-primary.json
```

The primary writes a derived report without IPI values. The checker independently parses both explicitly supplied pinned inputs, enumerates deletions, and agrees on all 19 statuses, baseline classes, eligible and untestable removals, transitions and breakpoints in the primary report. No outcomes were viewed to choose these rules; previously published voice, timing and source-attribution outcomes are exploratory.

## Dated execution clarification — 2026-12-23, before scoring

After verified Draft PR [#1912](https://github.com/DenisSergeevitch/whales2human/pull/1912), the one-deletion test is untestable for a coda with fewer than four valid IPI entries: no eligible deletion leaves the required three values, and that absence is not stability. Both replay programs take the S01 and S19A file paths as explicit positional arguments so the checker does not assume a checkout-local data directory. Roster, thresholds, join, exclusions and adverse verdict are unchanged.

The primary also takes an explicit third path for its compact derived report; the independent checker takes both source paths and that report path. This report contains only opportunity row locators, classes, counts, deletion ordinals/statuses and abstention reasons, never source IPI values or source rows. It is written under the assigned private directory for the check.

## Post-hoc reviewer sensitivity — 2026-12-23

Following the [#1912 review](https://github.com/DenisSergeevitch/whales2human/pull/1912#pullrequestreview-6475996722), both replay programs now report an explicitly post-hoc exact `nClicks` match filter: keep a fully joined scored opportunity only when the S01 and S19A click counts agree on each of its two coda rows. This does not alter the frozen primary analysis. Across all 19 roster rows, 7 remain original abstentions, 10 of 12 scored pairs pass the filter, and 2 are excluded (1912/1913 and 1913/1914). The retained baseline classes are 9 distinct and 1 ambiguous; 101 eligible deletions produce two transitions after the post-scoring arithmetic correction below. Both decisive pairs are retained, with 1784/1785 distinct throughout and 1917/1918 ambiguous at baseline. Independent checker reconstructs the filter from both pinned inputs.

The review also prompted a descriptive QC qualification, not a new exclusion: 1904 repeats one valid reading six times, while 1905 and 1912 contain mixed readings; the 1904/1905, 1911/1912 and 1912/1913 rows may reflect annotation artifacts. No voice interpretation is assigned to these patterns. The published finding reports no source IPI values.

## Post-scoring arithmetic correction — 2026-12-24

Following the [grid review](https://github.com/DenisSergeevitch/whales2human/pull/1912#pullrequestreview-6488391911), both scripts restore valid IPI measurements to the nearest 1/120 ms tick before taking medians. Stored precision varies across the W03 recordings, including six decimal places outside the decisive March 26 pairs. Rounded export strings had previously moved the ordinal 3 comparison just above the strict boundary. On the original grid the difference is exactly (406−394)/120 = 0.10 ms. The corrected result is two changes in 138 deletions, also two in 101 deletions after the post-hoc count filter. Both occur for row 1918 ordinals 4 and 5. The original thresholds, roster, eligibility and both-distinct decision rule stand.
