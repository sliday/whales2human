# Acoustic agreement lost 15 marks and recovered no additional sets on balance

The [planned test](id-audiorhythmcoherence-plan.md) failed both gain criteria. On the same measurable five-peak subsets, selecting the largest median pairwise profile cosine recovered 79 of 215 annotations against 94 by height rank. Each recovered seven complete sets from 16 possible. Five were shared. Agreement gained clips 202 and 276 and lost 209 and 210. Timing constraints alone with uniform selection gave 65.47 expected marks and 0.84 complete sets.

| Selection | Marks | Complete / 43 | Refused clips | Trials retained | Lag credit | Profile credit |
|---|---:|---:|---:|---:|---:|---:|
| Original guard |94|7|1|2571|87.29%|83.13%|
| Uniform expectation |65.47|0.84|0|2656|79.53%|80.24%|
| Amplitude |94|7|0|2656|88.58%|85.09%|
| Agreement |79|7|0|2656|80.91%|81.67%|

Six of 1,676 timing-admissible subsets lacked measurable pulse windows. Filtering before selection avoided the original refusal on clip 172. Both pools had the same ceiling of 132 marks and 16 complete sets. The original guard counts selected marks even on refusal and assigns zero trial credit there. Each uniform result averages all measurable choices separately for each query.

| February 2005 | Queries | Amplitude marks / sets | Agreement marks / sets |
|---|---:|---:|---:|
| 1 |9|23 / 1|14 / 1|
| 2 |9|23 / 1|28 / 2|
| 3 |19|28 / 2|17 / 0|
| 7 |5|15 / 2|15 / 3|
| 18 |1|5 / 1|5 / 1|

Removing any one date in either role kept agreement below amplitude on both catalogue scores and at or below it on marks. Removing 5560 reversed both scores by +2.08 and +5.59 percentage points and gave 37 versus 33 marks with four sets each on 16 queries. Other name omissions retained both score losses. Omissions remove evaluation triples only and leave historical limits fixed.

On 109 unmixed triples, 12 queries offered 33 possible marks and four complete sets. Agreement recovered 27 versus 29 marks with three sets each and no refusals. Lag credit dropped from 100% to 98%, profile stayed at 99.29%. Only one query survives excluding 5560 here.

This diagnostic conditions on the crop, five clicks, supplied rhythm and two earlier candidates. Pulse agreement can favor other peaks in the same recording. Reused clips limit support and the marks cannot establish the caller.

## Replay

[Code](id_audiorhythmcoherence.py) · [Selections](id-audiorhythmcoherence-clips.csv) · [Results and omissions](id-audiorhythmcoherence-summary.csv). Use local S01-derived bounds and S07 audio with sibling outputs at 55cb16dfe, 10b8baa60 and 120984b4a respectively. The script checks input hashes, original selections, daily and pooled scores. Each trial compares the selected mean autocorrelation's native peak and binned profile to marked references. Averaging follows the plan.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmcoherence.py ../inputs ../inputs ../inputs/id-audiolink-triples.csv experiments
```
