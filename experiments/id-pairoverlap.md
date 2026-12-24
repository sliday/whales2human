# Only two affected pairs remain scoreable after masking

[Plan 61fb5b083](id-pairoverlap-plan.md) · [Code](id_pairoverlap.py) · [Decisions](id-pairoverlap-decisions.csv) · [History omissions](id-pairoverlap-summary.csv)

The original 12/12 paired assignments reproduce. Six comparisons have overlapping click windows. **Four of those six lose all but one gap and must abstain.** The two remaining cases concern the same 5560/5561 comparison on February 3, 2005. Component 237 keeps gaps 1 and 2 and reverses. Component 239 keeps gaps 1–3 and stays correct.

| Panel | Correct paired | Withheld | Dates | Distinct name pairs | Equal-date joint | Equal-date separate |
|---|---:|---:|---:|---:|---:|---:|
| Original |12/12|0|4|3|100%|58.04%|
| Masked, all eligible |7/8|4|3|2|93.33%|50%|
| Masked, affected only |1/2|4|1|1|50%|50%|
| Unaffected |6/6|0|3|2|100%|50%|

Both February 2 cases involving 5130 lose support. The eight remaining comparisons are eight distinct PCM components but only three date/name cells. Five repeat 5560/5561 on February 3, two repeat 5560/5727 on February 7, and one repeats 5560/5561 on February 17. All share 5560 and overlapping earlier template data. They form **one connected dependency block**. No number of statistically independent decisions can be inferred.

## History sensitivity

Remove each of six earlier dates in turn, retaining all test occurrences. The masked panel always has eight eligible pairs. Removing January 23 gives 8/8. Removing January 26 gives 6/8 and 76.67% equal-date credit, with a second error on component 276. The four February omissions leave 7/8 each. On the full panel removing January 23 or February 1 loses two comparisons to missing history. Removing January 26 gives 11/12 without masking.

## Measurement

Rebuild the direct shared-channel [S07](../SOURCES.md) comparisons from pairday. Across all tied mark sets, flag each pair of clicks closer than 441 samples at 44.1 kHz. Remove the union of gap positions touching either mark from both queries and all earlier [S01](../SOURCES.md#s01-dominica-dialogues) template calls. No joined gaps are introduced. Divide each remaining vector by its sum before averaging within and then equally across earlier days. Require two positions. Choose the mapping with smaller summed squared distance and verify by dot product. Half ties within 1e−12. Average within date and unordered name pair, then over pairs within date and dates equally. All calls still overlap in time. Conditioning on supplied names and mark sets cannot verify sources.

Run from repository root with the paircoverage inventory, [mark sets as above](id-pairday.md) and pairday f628fbd32.

```sh
python3 -IB experiments/id_pairoverlap.py ../inputs experiments/id_paircoverage.py ../inputs/id-markambiguity-sets.csv experiments/id-pairday-historical.csv
git diff --exit-code -- 'experiments/id-pairoverlap-*.csv'
```
