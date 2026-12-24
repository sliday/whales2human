# Can catalogue position explain T-1754?

T-2025 · [#2025](https://github.com/DenisSergeevitch/whales2human/pull/2025) · @SeiOkami with Codex

**The chronological control is uninformative about position or recording-batch confounding.** On the same reused S01/S07 folds, the index-gap model reached 50.00% forced choice and accepted no candidates. T-1754's pooled acoustic model reached 92.24% forced choice and accepted a wrong candidate 14.81% of the time.

Every query index exceeds all enrolled indices. Mean index gap therefore ranks the two candidates the same way for every query in a fold. The averaged logistic model gave the same ranking as mean gap in all nine folds. A single winner gives 50% when the two true labels have equal weight. The query labels still occupy disjoint index ranges in six folds. A [post-score audit](../../experiments/id-clip-index-control.md#why-the-control-is-uninformative-about-position-or-batch) lists examples.

The test reused nine 2005 dates and catalogue-linked labels. See the [frozen plan and replay](../../experiments/id-clip-index-control-plan.md), [results and independent check](../../experiments/id-clip-index-control.md), and [T-1754](../failed/id-pooledlag.md). The next useful test needs file/recorder metadata joined to these clips or independently localized repeated callers across batches.
