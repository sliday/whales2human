# The ACF lead on F 1+1+3 reverses without 5727

[Plan 278cb529a](id-pairmodal-plan.md) · [Code](id_pairmodal.py) · [Cells](id-pairmodal-cells.csv) · [Averages and omissions](id-pairmodal-summary.csv) · [Coverage](id-pairmodal.txt)

Among the 231 screened [S07](../SOURCES.md) clips, 117 meet F 1+1+3 and five-click requirements. All have unique S01 and [S24G](../SOURCES.md#s24g-identity-cues) timing links with consistent ID, unit and type. All seven original pcmfree comparisons remain, using 73 clips from 57 audio components. Excluding components with multiple recorded names leaves 23 clips from 23 components. These are catalogue matches, with no independent confirmation of the emitting whale.

| Panel | Quartets | Date pairs | Workbook shape | Detected shape | ACF | Detected duration | Workbook duration |
|---|---:|---:|---:|---:|---:|---:|---:|
| All |19,917|5|64.30%|64.02%|81.83%|59.71%|58.81%|
| Without 5727 |12,519|3|79.90%|77.02%|62.27%|53.09%|53.29%|
| No mixed components |500|3|78.73%|74.35%|59.96%|55.83%|55.83%|

All four cells containing 5727 give ACF full credit and disappear with mixed components removed. In each remaining cell workbook shape beats ACF. Every February 17 comparison in the clean subset reuses one 5561 clip. Changing from workbook to detected shares changes 5.42% of assignments there.

## Which misses could the other method correct?

Each percentage below conditions on the same panel and original weights. The last two columns divide the weighted mass of corrections by the corresponding weighted error mass. Neither method ties on these assignments.

| Panel | ACF alone correct | Shape alone correct | Both wrong | ACF correct given shape wrong | Shape correct given ACF wrong |
|---|---:|---:|---:|---:|---:|
| All |32.56%|15.04%|3.13%|91.22%|82.76%|
| Without 5727 |12.75%|30.38%|7.35%|63.43%|80.51%|
| No mixed components |11.10%|29.88%|10.17%|52.20%|74.61%|

On clean data ACF recovers about half the shape errors, yet switching every disagreement would lose 18.77 percentage points. No information here tells a selector which method is right. Shared audio, echoes, noisy anchors and label-guided alignment limit interpretation.

## Design and replay

Use the #1395 screened S01 links behind the #1754 feature table, original #2141 components and #2144 anchors. Unlike #2510's early means, take one call per ID per side as in pcmfree. Compare sums over both mappings by squared distances between interval shares, centered cosine of 2–5 ms autocorrelation profiles, or absolute duration differences. Half credit within 1e−10. Both methods see identical quartets. Each day weights distinct ordered component pairs equally then clips within those pairs equally. Multiply across dates, restrict to matches and renormalize within cell. Average cells equally within date pair, then date pairs equally. The CSV also reports equal ID pairs. Counts are repeated combinations, with no independent-trial interpretation.

Use [the #2503 input instructions](https://github.com/alitsvin/whales2human/blob/6b83e17a799c3e6a484c12e7b24a6d7310568088/experiments/id-pcmnext.md#replay) and the pinned [script](https://github.com/alitsvin/whales2human/blob/6b83e17a799c3e6a484c12e7b24a6d7310568088/experiments/id_pcmfree.py) and [cells](https://github.com/alitsvin/whales2human/blob/6b83e17a799c3e6a484c12e7b24a6d7310568088/experiments/id-pcmswaptype-cells.csv) in a sibling checkout named research-id-pcmnext. The pinned temporary replay checks original support and detected-gap features.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_pairmodal.py ../inputs experiments/id-pcmswaptype-cells.csv experiments/id_pcmfree.py | diff - experiments/id-pairmodal.txt
git diff --exit-code -- 'experiments/id-pairmodal-*.csv'
```
