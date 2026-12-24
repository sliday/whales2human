# A larger pool after greedy suppression cannot restore any guarded series

On the original 43 clips, all 27 missing series disappear during greedy suppression. Even the weakest necessary survivor for the 16 complete series ranks eleventh. On the additional 15 clips, one series needs survivor rank 17 but then fails duration. **No guarded series returns when the search exhausts all survivors.**

| 2005 date | Clips | All peaks | After greedy suppression | First 15 | First 15 with bounds | All survivors with bounds | Joint spacing and bounds before greedy suppression |
|---|---:|---:|---:|---:|---:|---:|---:|
| Feb 1 |9|9|3|3|3|3|9|
| Feb 2 |9|9|5|5|5|5|9|
| Feb 3 |19|19|2|2|2|2|19|
| Feb 7 |5|5|5|5|5|5|5|
| Feb 18 |1|1|1|1|1|1|1|
| Original |43|43|16|16|16|16|43|
| Jan 26 |7|7|7|7|5|5|5|
| Feb 17 |8|8|2|1|0|0|3|
| Additional |15|15|9|8|5|5|8|

All 58 clips permit one peak per annotation window spaced more than 441 samples apart before greedy selection. The loss arises when earlier, stronger candidates block later positions. February 3 alone accounts for 17 of 27 original losses. Under both spacing and historical limits, 43 original and eight additional clips still admit a solution before greedy selection. Those solutions can require raw height ranks up to 1,230 and 292 respectively. A dense set of local maxima can match an annotation by chance. These ceilings assume knowledge of the marks and do not estimate recognition performance.

Sequentially, six additional clips fail suppression, one fails truncation and three fail the guard. These mechanisms overlap. Seven additional clips cannot meet the historical bounds even with all raw maxima. Clip 310 needs rank 17 for its third mark after suppression, then fails total duration. Clip 309 fails its fourth gap and clip 313 loses three marks. All three have alternatives before greedy suppression that satisfy both spacing and bounds. On January 26, clips 155 and 156 fail the first and fourth gap respectively even in the retained complete selections.

## Audit and replay

[Plan](id-audiorhythmpool-plan.md) · [Code](id_audiorhythmpool.py) · [Per-clip ranks](id-audiorhythmpool-clips.csv) · [Daily totals](id-audiorhythmpool-summary.csv). Rebuild the local S07 and S01 analysis using audiorhythmtransfer 5a6339e82, audiorhythmguard 120984b4a and audiorhythmlist 2ba22660a. Verify the original 15-peak support and ceilings. Historical bounds exclude both endpoints of same-day, same-count interval matches strictly below 2 ms on every gap.

Ranks start at one in descending filtered height order with earlier samples first on ties. Raw ranks count every local maximum. Survivor ranks count only greedy admissions. Empty rank fields indicate no feasible prefix, a dash denotes a missing mark, and failed fields 0 through 4 denote duration followed by the four gaps. The 88-sample windows are disjoint. For each first and current candidate, the dynamic program stores the smallest achievable worst rank over allowed preceding paths. Applying the duration constraint at the final step gives the minimum prefix. The script compares this calculation against exhaustive enumeration on 100 synthetic instances. No pool size was selected.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmpool.py ../inputs
```
