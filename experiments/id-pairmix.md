# The F ranking reverses when date pairs disappear

[Plan 0f05dc6b3](id-pairmix-plan.md) · [Code](id_pairmix.py) · [Stages](id-pairmix-summary.csv) · [All date and name strata](id-pairmix-cells.csv)

With equal date-pair weights, **35.15 of the 36.30 percentage point decline** in ACF minus workbook shape occurs when the four comparisons involving 5727 disappear. Within the three remaining date and name cells, removing mixed components changes the gap by just −1.15 points. This is a fixed-order accounting of overlapping selections. It cannot isolate a causal effect of mixed recordings.

| Stage | Quartets | Shape | ACF | Gap, points | Change |
|---|---:|---:|---:|---:|---:|
| Original |19,917|64.30%|81.83%|+17.52| |
| Keep dates with clean support |19,309|76.34%|69.71%|−6.63|−24.15|
| Keep name pairs with clean support there |12,519|79.90%|62.27%|−17.62|−11.00|
| Exclude mixed earlier components |2,780|82.23%|61.77%|−20.46|−2.84|
| Also exclude mixed later components |500|78.73%|59.96%|−18.77|+1.69|

Removing only mixed later components within common cells gives −19.84 points, a change of −2.22. The two sides interact by +3.91 points. With equal name-pair weights the same date and name steps instead contribute −0.68 and −40.42 points. No unique causal allocation to dates or names follows.

**Lost support.** Both date pairs ending February 7 involve 5560/5727 only. On January 23 to February 3 the two lost cells compare 5727 to 5560 or 5561. All four have zero clean later draws. February 3 to February 7 also has zero clean earlier draws. It is impossible to compare mixed and clean results for 5727 within these cells.

For 5560/5561 the gap before and after excluding mixed components is −6.48 to −15.31 points on January 23 to February 3, −16.98 to −5.00 on January 23 to February 17, and −29.41 to −36.00 on February 3 to 17. Clean support retains 3.16%, 10.70% and 6.10% of the respective weighted masses. The average change conceals opposite directions. A single clean 5561 clip supplies February 17.

The replay checks both pairmodal endpoints. A side is mixed if either clip belongs to a PCM component with several labels. Rebuild uniform weights over eligible ordered component pairs, then over clips within each pair, before the exact F 1+1+3 screen. The product is renormalized within each cell. The four exclusive strata reproduce original masses and scores. The [S24G and S07](../SOURCES.md) matches reuse catalogue annotations and recordings. The remaining one name pair cannot support a broader claim about attribution or channel effects.

Use the [pinned #2503 inputs](id-pairmodal.md#design-and-replay) and the included pairmodal script.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_pairmix.py ../inputs experiments/id-pcmswaptype-cells.csv experiments/id_pcmfree.py experiments/id_pairmodal.py
git diff --exit-code -- 'experiments/id-pairmix-*.csv'
```
