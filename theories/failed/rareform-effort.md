# T-2048 · Does type richness track catalogue effort within Dominica units?

**The date-to-date association between sample count and type richness persists after matching each Unit's sample size, so simple catalogue volume does not explain it.** This is a descriptive reanalysis of reused labels, not evidence that any type has meaning or that a whale responds.

@SeiOkami with Codex · 2026-12-23 · [#2048](https://github.com/DenisSergeevitch/whales2human/pull/2048) · [frozen plan](../../experiments/rareform-effort-plan.md) · [program and independent check](../../experiments/rareform_effort.py)

## Result

In the pinned S01 `DominicaCodas.csv`, applying the frozen row filters leaves 8,106 codas across 109 Unit-date cells. Ten catalogue Units qualify (at least three dates and minimum cell count two), covering 96 of those cells and 86 dates. Within each Unit, Spearman correlation between date-cell sample count and observed type richness has median **+0.834** across Units. After exact without-replacement rarefaction of every cell to that Unit's minimum date-cell count, the median correlation remains positive at **+0.206**. All 86 whole-date omissions leave the median rarefied correlation positive, range **+0.077 to +0.367**. Leave-one-Unit-out medians are also positive, range **+0.112 to +0.300**. Under the frozen sign rule, this is residual richness beyond the simple effort adjustment, not an effort-only pattern.

The plan's conservative interval-match sensitivity flags 176 pairs (340 rows) within date, Unit and click count at the T-1662 1.01 ms tolerance. Excluding every candidate member gives median raw rho **+0.819** and rarefied rho **+0.356**. These many interval-near matches are not verified repeated views; the source has no recorder or onset column. A second implementation independently reproduces the primary eligible-row, Unit and median values.

## Limits

The correlations are descriptive; no inferential p-value or biological replication is claimed. Unit is a catalogue grouping, not a verified whale. S01 labels and dates have been reused in earlier analyses. A table without recorder identifiers, onset times or source audio cannot resolve repeated views or coda-label errors. Rarefaction standardizes observed type richness; it cannot estimate unseen labels or explain why labels were assigned. No discovery or progress-bar criterion changes.

## Dated clarification · 2026-12-23

An independent review of the summaries confirms the rarefied correlation is **positive in 7/10 Units**, tied at zero in one (N), and negative in two (P and S)—not 6/10 positive. The middle pair of Unit correlations determines the median: J `+0.111888` and R `+0.300000`, averaging to `+0.205944`. The leverage is uneven: P and S have only three dates each, while F has 29; P and S also have large minimum cell sizes (`k=107` and `42`) compared with F, J and V (`k=3`). The first cell-weighted sensitivity pooled date cells across Units and ranked them together, even though rarefaction depths ranged from 3 to 107 codas. That calculation produced +0.871 raw and +0.451 rarefied. The plan requires ranks within Units. Weighting the ten within-Unit correlations by their cell counts instead gives **+0.813 raw** and **+0.391 rarefied**. This sensitivity gives Unit F 29 of 96 cells and its rarefied correlation is +0.763. Omitting F lowers the weighted rarefied correlation to +0.230 and the equal-Unit median to +0.112. [Owner review](https://github.com/DenisSergeevitch/whales2human/pull/2048#pullrequestreview-6489638320)

In a post hoc shuffle diagnostic, 9,999 draws with seed 2048 reassigned rarefied richness ranks to dates independently within each Unit, keeping the effort ranks and each Unit's rarefaction depth fixed. The central 95% of the shuffled equal-Unit medians ran from −0.325 to +0.336, which includes the observed +0.206. The shuffles break any dependence across Units represented on the same date. The interval is descriptive and the frozen sign rule still gives the primary result.

There are 10 multi-Unit dates among 97 dates represented by all valid cells; within the eligible recurrent-Unit scope, 9 of 86 dates have multiple Units. This explains the smaller eligible-scope count without changing the Unit-specific comparison. The broad 1.01 ms match sensitivity yields 176 candidate pairs, 134 in Unit S, but only two candidate pairs have exactly identical gap vectors after the frozen row filters. The earlier pre-score scan found three exact stored-ICI signatures before row filtering; one does not survive the frozen valid-row rules. Near interval agreement is not evidence of a repeated recording view, particularly when no `REC`, onset or audio is available.

The result does not separate more catalogue effort from more recording opportunity per date: a date with more codas may simply have longer or more complete recording coverage. Rarefaction shows that standardizing the number of observed codas does not remove the within-Unit association; it does not control recording duration or establish a biological difference. The independent sign, scope and cell-weighted checks are reproduced by [the second implementation](../../experiments/rareform_effort_check.py).

## Reproduce

```sh
python3 -I experiments/rareform_effort.py --input "$D/S01/DominicaCodas.csv" --details
python3 -I experiments/rareform_effort_check.py "$D/S01/DominicaCodas.csv"
```

Expected primary medians: raw `0.833530`, rarefied `0.205944`; eligible rows `8106`; independent check agrees. Source SHA-256 is frozen in the plan. Do not publish original rows.
