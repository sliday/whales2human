# A chronological limit of the T-1754 clip-index control

T-2025 · [#2025](https://github.com/DenisSergeevitch/whales2human/pull/2025) · @SeiOkami with Codex

[Plan frozen before scoring](id-clip-index-control-plan.md) in `a6d4955a8b81da931c4d1242667a4d51c9545c3c`. Reuse the 231 existing S01/S07 clip rows and exact chronological `past-all` folds from [T-1754](../theories/failed/id-pooledlag.md). The sole model input is the absolute difference between numeric catalogue clip indices. Dates and labels define folds and training truth only. This is exploratory and uses no new encounter.

## Result

The predeclared index-gap model had **50.00% weighted forced-choice accuracy**, against **92.24%** for T-1754's pooled acoustic model; **0.00% false acceptance**, against **14.81%**; and **0.00% unique true acceptance**, against **19.49%**. It was outside the plan's five-point similarity band on both primary comparisons. Across the nine supported pair/date folds, weighted accepted-true and accepted-wrong rates were both zero and weighted forced choice was 0.50. One fold was unsupported because its earlier-only training data had fewer than two label classes: 5703/5727, 23 January–26 January 2005.

The independent checker prints forced-choice rates of 1 and 0 for the two labels in each fold. The only fold where the second label won was 5560/5561 from 3 to 17 February 2005. Every score fell below the 0.80 acceptance threshold. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2025#pullrequestreview-6479064749).

| Summary, equal label-pair then fold weights | Clip-index only | T-1754 pooled acoustic |
| --- | ---: | ---: |
| Forced choice | 50.00% | 92.24% |
| False candidate accepted | 0.00% | 14.81% |
| True candidate accepted alone | 0.00% | 19.49% |

## Why the control is uninformative about position or batch

**Post-score review, 2026-12-24.** Clip numbers increase strictly across dates in the pinned table. In every supported fold, all query indices `q` exceed every enrolled index `g`. The mean absolute index gap to a candidate is therefore `q − mean(g)`, so minimizing that gap selects the candidate with the larger mean enrolled index for every query. Equal weighting of the two true labels then gives 50%. Averaging nonlinear logistic probabilities can change the mean-gap ranking in principle. Here it picked the same candidate as mean gap in all nine folds and gave a single winner per fold, with the second candidate winning in only one fold.

Within query dates, the labels occupy disjoint index ranges in **6 of 9** supported folds. On 17 February 2005, label 5561 occupies 304–307 and 5560 occupies 308–320. On 7 February 2005, label 5727 occupies 276–278 and 5560 occupies 281–292. This positional structure is present in the table even though the chronological gap scores give both query labels the same ranking.

The 50% score is thus uninformative about position or recording-batch confounding in T-1754. A test of that explanation requires file, recorder or within-file position metadata, or independently identified repeat callers recorded across batches. The existing labels are catalogue assignments. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2025#pullrequestreview-6488418286).

## Replay and independent check

Run from the repository root with Python 3.11+, NumPy and scikit-learn for the primary fit, and NumPy and SciPy for the independent Newton recount:

```sh
python -I experiments/id-clip-index-control.py experiments/id-pooledlag-features.csv
python -I experiments/id-clip-index-check.py experiments/id-pooledlag-features.csv
```

Both commands verify SHA-256 `3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8`, 231 rows, nine dates and five labels. Both returned one unsupported and nine scored folds, summary `(true, false, both, neither, only_true, only_wrong, forced) = (0, 0, 0, 1, 0, 0, 0.5)`, with exact agreement to the printed precision. The checker independently enumerates training pairs and solves the weighted penalized logistic fit by Newton iteration.

Sources and scope: already credited S01 and S07, as in T-1754; no source rows or audio redistributed. See [T-2025](../theories/current/id-clip-index-control.md) for the unresolved batch question.
