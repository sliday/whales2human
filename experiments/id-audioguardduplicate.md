# The two surviving agreement hits also have exact five-window duplicates

**The apparent benefit depends on which crops enter the batch.** Among all 49 #2540 query clips, rejecting both sides of any five-window duplicate removes 18 outsider errors and 34 hits. The remaining 33 correct agreement issues reduce to two votes on clips 239 and 240. In the 66-clip same-rhythm batch, those clips share all five windows with 258 and 259 respectively under both searches. The wider veto removes every agreement issue, including all 67 hits.

## Duplicate audit before decisions

The [plan](id-audioguardduplicate-plan.md) follows known conflicts 237/256 and 238/257 in audioguardoverlap c8d1d40c4. Within the query batch, all seven full-copy pairs carry different catalogue labels. Three pairs occur on February 1 and four on February 3. Eleven pairs share any variable file run or any selected window, all cross-label. Four partial pairs fall outside calibrated support. On calibrated queries the five-window, one-window and direct file vetoes flag the exact same clips for each method within either batch.

The wider batch contains 13 full-copy pairs and 19 direct file pairs, all cross-label. Height shares at least one window in all 19, guard in 18. The two additional agreement-hit pairs share 95,903 and 90,334 raw samples. Exact equality says nothing about which label belongs to the acoustic event.

## Cost in calibrated slots

Entries are hits / wrong member names / outsider errors. All three vetoes give identical results here. Common requires both searches on the query and both references. The 49-clip batch includes uncalibrated queries. Only 21 clips contribute calibrated slots, with 19 on common support.

| Support | Method | No veto | Query batch | Wider batch |
|---|---|---:|---:|---:|
| All 1,753 | Height |124 / 37 / 78|64 / 19 / 22|3 / 3 / 3|
| | Guard |161 / 8 / 44|79 / 4 / 0|0 / 0 / 0|
| | Agreement |67 / 0 / 18|33 / 0 / 0|0 / 0 / 0|
| Common 1,021 | Height |103 / 16 / 36|51 / 8 / 0|0 / 0 / 0|
| | Guard |161 / 8 / 44|79 / 4 / 0|0 / 0 / 0|
| | Agreement |67 / 0 / 18|33 / 0 / 0|0 / 0 / 0|

The narrower veto withholds eight contributing clips in either support. The wider one withholds 12 on all and 11 on common. All common comparisons come from February 3, 2005. No second date supports the apparent improvement.

## Votes requiring two winning reference components

For both 82 all and 37 common groups, height changes from 0 / 0 / 1 to no issues in either batch. Guard already abstains throughout. Agreement changes from 4 / 0 / 2 to 2 / 0 / 0 to no issues. A veto removes every slot of the same query so cannot selectively resolve conflicts. The [full counts](id-audioguardduplicate-summary.csv) include one-issue and two-issue votes, date splits and member and outsider refusals.

Neither veto batch affects the unmixed panel. On 34 slots height retains 5 / 1 / 15 and the others 5 / 0 / 8. On 20 common slots all retain 5 / 0 / 8. Two winning components retain one hit alone in either support for each method.

## Reproduction and limits

[Code](id_audioguardduplicate.py) · [Window inventory](id-audioguardduplicate-inventory.csv) · [Direct pairs](id-audioguardduplicate-pairs.csv) · [Audit by day](id-audioguardduplicate-audit.csv). Compare nonconstant 441-sample cuts by SHA-256 over original little-endian 16-bit samples and verify exact sample equality. Match multisets within method and date. Agreement uses either method's veto. Direct variable runs of at least 64 samples use pcmshort 99ebd0950 with a fresh equality check. Wider eligibility uses mapped five-click 1+1+3 clips on query dates after the S01 duplicate screen. No name or offer enters veto selection. Original panel construction already conditions on labels. A matching crop may arrive later, so this retrospective batch check cannot validate online rejection.

Replay with audiopeakcut e169736df, audioguardreject 0d75c01c7, audioguardvotes c66b82e0d, [PCM runs](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv) saved in `../inputs/` and local S01/S07 inputs.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardduplicate.py ../inputs
```
