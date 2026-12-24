# T02 · Does relative tempo converge beyond common time-scale drift?

2026-12-23 · @SeiOkami with OpenAI Codex · [plan and pre-score corrections](../../experiments/tempo-drift-convergence/plan.md) · [#1964](https://github.com/DenisSergeevitch/whales2human/pull/1964)

**The frozen convergence test failed on the reused S01 dialogue annotations.** Across 10 previously studied dates, the date-weighted excess-contraction score against a date-held-out forecast of expected absolute tempo difference was −0.00844 log units. It was positive on 7/10 dates, short of the required 8/10, and the mean did not remain positive under date deletion. Keeping one preselected tag view per date gave −0.01019 on 6/10 dates. The earlier signed point-forecast contrast was even less favorable (−0.04316), but it is only a conservative diagnostic because of Jensen's inequality.

## What was compared

The pinned Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue table has numeric onset times `TsTo`, coda intervals and local role labels. In each REC and exact click-count stratum, we paired the role-1 and role-2 codas in onset order, once each, with at most 8 s between onsets. Tied timestamps and three known incomplete records were excluded; failed pairs break a run. The pace for a coda is the log median of its positive within-coda ICI values. For each pair, `d = log pace(role 2) − log pace(role 1)`. A common multiplicative time-scale change moves both log paces together and cancels from `d`; convergence predicts a smaller `|d|` on the next consecutive pair.

Before interval filtering, the frozen structural rules gave 37 REC × count runs (all five-click calls), 254 paired coda observations and 217 transitions on 10 dates. All dates had been used in prior S01 analyses; this is an exploratory reanalysis, not new evidence or biological replication. The annotation roles do not establish individual callers, received times or listening.

The primary control fits the next absolute difference from the current absolute difference on the other nine dates, with each training date and each run within date weighted equally. The score is predicted `|d_next|` minus observed `|d_next|`; positive values would mean more contraction than expected from the training-date magnitude regression to the mean. This direct magnitude model addresses the Jensen gap in an absolute-value score from a signed point forecast. The signed AR(1) point forecast is retained as a diagnostic, not a separate verdict.

| Date | Direct magnitude Q | Signed-point Q |
| --- | ---: | ---: |
| 2014-04-24 | +0.03597 | −0.01531 |
| 2014-04-29 | −0.02047 | −0.05153 |
| 2015-03-02 | +0.06320 | +0.01200 |
| 2015-03-19 | +0.02619 | −0.01721 |
| 2015-03-26 | +0.01128 | −0.03392 |
| 2015-03-31 | +0.01788 | −0.02468 |
| 2015-04-01 | +0.02925 | −0.01660 |
| 2015-04-07 | −0.07233 | −0.11128 |
| 2015-04-10 | +0.00396 | −0.01799 |
| 2016-05-12 | −0.17934 | −0.15511 |
| **Equal-date mean** | **−0.00844** | **−0.04316** |

The no-change comparator's equal-date contraction was −0.01109. The direct magnitude test therefore did slightly better than carrying the current absolute difference forward, but its mean remained negative and only 7/10 dates were positive. Only one of ten leave-one-date means for the primary score was positive (omitting 2016-05-12); the frozen pass condition required all ten to remain positive. The planned descriptive convergence criterion failed.

With the lexicographically first eligible tag retained per date, the 10-date canonical sensitivity had 29 runs, 216 pairs and 187 transitions. Its direct magnitude score was −0.01019, positive on 6/10 dates; only one leave-one-date mean was positive. Thus, same-day multi-tag weighting does not explain the failure.

The date-weighted mean change in common log pace was +0.01362, while the mean change in the role difference was −0.00582. The product of the two roles' log-pace changes was positive on only 2/10 dates (mean +0.00028). These mixed shifts do not identify a stable common time-scale drift or repeated convergence.

The circular-shift diagnostic is averaged within each run over all nonzero offsets, subtracts that run's observed mean `|d|`, then weights runs equally within date and dates equally. It is +0.01717 log units for the primary analysis and +0.01163 for the canonical sensitivity. An earlier offset-pooled summary of +0.02996 over-weighted long runs by their `n−1` possible shifts and is withdrawn. The rotated sequence wraps its end to its start and fails to preserve the common time trend, so neither corrected number adjudicates drift or convergence.

The 2016-05-12 group is one REC × count run with six transitions. Its Q_abs is −0.17934 versus no-change contraction +0.01095. Omitting that date makes the equal-date mean Q_abs +0.01055, positive on 7/9 remaining dates. The six transitions belong to one date-level run, not six independent cases. The full-sample frozen failure remains.

## Correction and limits

The first scorer draft mapped sw114b to 2015-04-24. The pinned encounter register maps it to 2014-04-24. This metadata error was corrected before the reported final score; the initial output was discarded. The correction and the Jensen clarification are dated in the [plan](../../experiments/tempo-drift-convergence/plan.md).

The failure is limited to these previously examined catalogue annotations. Local role 2 may pool callers, coda types are not present in the dialogue table, shared clocks do not establish shared biological tempo, and no listener response or causal effect was tested. A decisive follow-up needs synchronized recordings with independently localized callers and repeat coverage in new encounters.

## Reproduce

Use the pinned dialogue CSV outside the checkout; no source data are included. From the repository root:

```sh
python -I experiments/tempo-drift-convergence/run.py "$D/sperm-whale-dialogues.csv" > "$D/score.json"
python -I experiments/tempo-drift-convergence/check.py "$D/sperm-whale-dialogues.csv" "$D/score.json"
python -I experiments/tempo-drift-convergence/run.py "$D/sperm-whale-dialogues.csv" --canonical > "$D/canonical.json"
python -I experiments/tempo-drift-convergence/check.py "$D/sperm-whale-dialogues.csv" "$D/canonical.json" --canonical
```

The scorer emits the complete source-line transition ledger. The independent Decimal implementation reconstructs pairings and date-held-out fits and verifies the rows and per-date scores.
