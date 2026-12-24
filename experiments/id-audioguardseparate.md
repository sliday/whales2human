# Removing shared audio leaves no accessible marks on the eight focal clips

The [planned search](id-audioguardseparate-plan.md) has no support for distinguishing the paired clips. Of 784,456 samples across the eight crops, 28,876 remain (3.68%). **None of 40 annotation windows can be reached**, even allowing any cut center within 88 samples of a mark. Four clips still yield five spaced peaks. None can span the historical minimum duration of 32,176 samples under the original gap limits.

| February 3 clip | Remaining samples by segment | Spaced peaks up to 15 | Largest possible center span without crossing an excessive gap |
|---|---:|---:|---:|
|237|0|0|0|
|238|0|0|0|
|239|1|0|0|
|240|6,889|11|6,448|
|256|3,497 and 630|7|3,056|
|257|2,571|4|2,130|
|258|4,791|7|4,350|
|259|10,497|15|10,056|

Clip 256 has a nominal center span of 98,197 samples. Its two remnants are separated by 94,511 removed samples, exceeding the largest allowed interclick gap of 22,513 samples. This geometric check was added after observing the split. It changes no search decision.

## All direct overlaps in the wider batch

The 19 pairs from audioguardduplicate f278ebda7 supply 38 clips. Thirteen pairs share complete five-window sets. The opposite-edge control reflects the mask without changing its length and may retain shared audio.

| Panel and removal | Accessible marks | Clips with five peaks | Height matches | Clips passing guard | Guard matches |
|---|---:|---:|---:|---:|---:|
| 38, shared |21/190|32|18|4|4|
| 38, opposite |21/190|33|19|2|1|
| 26 full duplicates, shared |2/130|20|2|0|0|
| 26 full duplicates, opposite |2/130|21|2|0|0|
| Eight focal, either |0/40|4|0|0|0|

No clip in either arm can accommodate all five marks. The reflected control exhibits the same ceiling of zero complete series. The amount and location of available audio therefore prevent a comparison of discrimination. No relaxed search or name scoring follows.

Removing shared audio leaves 684,172 of 3,609,798 samples overall. Thirty-five clips have geometric room for five spaced windows. Only six meet the necessary connected span bound before acoustic search. All four guarded selections occur on February 1. Accessible marks by date are 18 on February 1, three on February 2 and zero on February 3 and 7. Extending removal to every direct link in the 362-file archive removes no additional samples.

## Replay

[Code](id_audioguardseparate.py) · [Per-clip support and lengths](id-audioguardseparate-clips.csv) · [Date totals](id-audioguardseparate-summary.csv). Verify direct variable runs of at least 64 samples from [pcmshort 99ebd0950](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv) (save under `../inputs/`) by raw equality. Filter each remaining segment separately. Require intact nonconstant 441-sample cuts before greedy height suppression. Keep the original sample timeline and prior screened S01 bounds. Accessible marks are a geometric upper bound without peak detection. Unknown shared material outside exact-copy links remains possible. The analysis cannot attribute an emitter.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardseparate.py ../inputs
```
