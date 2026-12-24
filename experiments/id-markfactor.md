# Five new agreement errors trace to historical autocorrelation averages

[Plan](id-markfactor-plan.md) · [Paired outputs](id-markfactor-decisions.csv) · [All date, label and deletion results](id-markfactor-summary.csv)

Averaging only the 30 autocorrelation bins in historical training and gallery reproduces all five extra agreement errors of markmean. All five queries have unique detection sets. None changes either finalist or the direct classifier's choice. Three leaders change within the same pair and two unchanged leaders cross .80. A general rise in confidence cannot account for this pattern.

| Clip | Actual | Leader before → after | Direct both times | Top before → after |
|---|---|---|---|---|
| 186 | 5130 | 5561 → 5727 | 5727 | .874 → .843 |
| 188 | 5130 | 5727 → 5727 | 5727 | .761 → .844 |
| 189 | 5130 | 5561 → 5727 | 5727 | .851 → .862 |
| 196 | 5130 | 5561 → 5727 | 5727 | .940 → .946 |
| 228 | 5560 | 5561 → 5561 | 5561 | .791 → .836 |

Scores above compare the original with all-coordinate means on both sides. The first four events share the only natural newcomer and date, 1 February 2005. Clip 228 is from 3 February. Before agreement, .80 still makes 11 errors. Two errors disappear (177 and 219), two appear (188 and 228) and three switch wrong names. Agreement used to veto the three wrong names that switched. After averaging they pass.

## Fixed contrasts

Each entry gives unrestricted direct hits, raw .80 errors and agreement errors in order. H averages only earlier history. Q changes only query features. B changes both. Each set of models uses the same queries. Rows test mechanisms and cannot select a superior configuration.

| Coordinates | Side | Natural, 144 | Masked, 305 |
|---|---|---|---|
| Original | — | 92 / 11 / 3 | 124 / 22 / 16 |
| Intervals | H | 92 / 10 / 3 | 124 / 23 / 17 |
| Intervals | Q | 92 / 11 / 3 | 124 / 22 / 16 |
| Intervals | B | 92 / 10 / 3 | 124 / 23 / 17 |
| Autocorrelation | H | 83 / 11 / 8 | 122 / 24 / 19 |
| Autocorrelation | Q | 92 / 11 / 3 | 125 / 20 / 14 |
| Autocorrelation | B | 84 / 11 / 8 | 121 / 22 / 17 |
| Lag | H | 89 / 11 / 4 | 121 / 21 / 15 |
| Lag | Q | 91 / 11 / 3 | 123 / 22 / 16 |
| Lag | B | 88 / 11 / 4 | 121 / 21 / 15 |
| All | H | 82 / 11 / 8 | 123 / 24 / 19 |
| All | Q | 91 / 11 / 3 | 125 / 20 / 14 |
| All | B | 81 / 11 / 8 | 122 / 22 / 17 |

Masked agreement errors change from 16 to 17 with all means. Four unchanged leaders cross .80 upward (189, 216, 258, 351) and three cross downward (234, 251, 261). The visible net change hides that turnover. All seven keep their finalist pair. Hidden errors stay at 13, while natural errors in the masks rise from three to four. These are repeated catalogue queries. Training effects and gallery effects remain coupled and interactions can prevent simple addition of changes.

## Replay

Use [markmean](id-markmean.md) inputs and environment. The first four arguments are identical. The fifth is the prior per-query CSV. The code checks the original and complete mean decisions and scores before saving the contrasts.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_markfactor.py ../inputs experiments/id-markambiguity-sets.csv ../inputs/id-pcmfolds-edges.csv ../research-id-runoff/experiments experiments/id-markmean-queries.csv
git diff --exit-code -- 'experiments/id-markfactor-*.csv'
```
