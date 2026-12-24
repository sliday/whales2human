# Earlier lag templates recover 47 marks on ten supported pairs

Given the two catalogue names, earlier lag templates choose an
orientation for ten of 13 partitions. **On those ten**, they match
47/100 marks against 23 in crop order and 25 under a fair orientation
coin. Nine decisions beat reversal and one ties on mark count.
Only one pair recovers both complete series. Across all 13, counting
refusals as zero, the method earns **47/130 against 48 in crop order**
and 37.5 by coin. Missing history costs 25 attainable matches.

[Plan](id-audioguardorient-plan.md) · [Per pair](id-audioguardorient-pairs.csv) · [Sensitivity](id-audioguardorient-summary.csv)

| February 2005 | Issued / pairs | Lag matches | Order on issued | Random on issued | Best on issued |
|---|---:|---:|---:|---:|---:|
| 1 |0/3|0|0|0|0|
| 2 |1/1|7|7|4|7|
| 3 |7/7|21|16|11.5|21|
| 7 |2/2|19|0|9.5|19|

The 5130 template is missing on February 1. No supported cost ties
occur. Of 20 issued series, five match completely versus two by
order and 2.5 by coin. The sole complete pair is 277/283.
Three marks are recovered
in the reverse score on issued pairs, including one on 238/257
where both orientations score one. Orientation agreement with the
better score cannot repair missing pulses in the frozen partitions.

## Dependence and coverage

Full history, dropping cross-label #2144 intersections and removing
mixed components all give identical decisions. For 197/208 the
unmixed 5130 template relies on one component. Dropping January 23
or February 1 separately from history removes that comparison,
leaving 40 marks versus 16 by order and 21 by coin. Other history
omissions leave the main counts. Excluding the five evaluation
pairs with cross-label #2144 overlaps leaves five supported pairs
out of eight, giving 32 versus 13 and 16.

The planned matched comparison survives individual date omissions
for both full and unmixed history. February 7 supplies 19 of the 24
extra marks over order. Omitting it leaves 28 versus 23 and 15.5.
There are only three supported dates, each with a single supplied
name pair. Every query pair was selected for shared blind inputs.
The two actual names are privileged information. These results
concern orientation in a closed catalogue. A useful next test would
withhold one of those names and count incorrect compulsory matches.
Neither correct source assignment nor open identification follows.

## Replay

[Code](id_audioguardorient.py) verifies historical x39 against
stored features and the absolute-cost difference against twice
the signed overlap of the two lag intervals. It checks every
partition against audioguardpartition b80deac60. Additional local
inputs are audioguardassign 92351bd77, audioguarddual fc5950989,
audioguardduplicate f278ebda7 and audiopeakcut e169736df.
Credit to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardorient.py ../inputs
```
