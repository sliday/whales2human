# A single peak ranks membership well, with little disjoint evidence after screening

On the frozen #2540 comparisons, the nearest native peak beats maximum cosine and its gap on the broad panel after every single date and label exclusion. The [planned](id-audiopeakreject-plan.md) joint criterion fails on the unmixed panel. Removing January 23 or label 5727 leaves peak credit 56.67% against 64.58% for the gap. Removing 5560 empties that panel.

| Panel | Comparisons | Reference pairs | Query days | Native peak | Maximum cosine | Cosine gap | Disjoint maximum |
|---|---:|---:|---:|---:|---:|---:|---:|
| Screened |7340|212|4|84.54%|77.13%|56.86%|13|
| Close reference peaks |1055|28|4|99.98%|89.82%|34.35%|5|
| Other peaks |6285|184|4|76.97%|70.20%|69.81%|13|
| Unmixed |48|15|3|72.28%|62.89%|66.67%|2|
| Unmixed close |7|3|1|96.67%|40.00%|60.00%|1|
| Unmixed other |41|12|3|72.22%|65.56%|64.44%|2|

The member and outsider are compared against exactly the same earlier pair. Only their ordering matters. The [#1399](id-pulse-plan.md) 0.10 ms tolerance defines close reference peaks (at most four native samples). The high close score comes from 1,053 wins and two ties. Every close comparison includes 5561 and 973 of 1,055 use January 23 references. After dropping 5130 both peak and cosine score 100% in this stratum. Close references can still sit far from an outsider. This does not show that the two enrolled names are separable.

On February 1, 2, 3 and 7 the broad peak scores are 100%, 76.73%, 78.58% and 82.86%. February 7 has one member and one outsider clip for the close stratum. Removing 5561 makes the broad peak lead over cosine only 0.045 percentage points. The unmixed February 2 peak score falls to 20.83% across only two reference pairs.

## How many opposing decisions use separate audio?

| Panel and comparator | Strict disagreements | Maximum disjoint disagreements | Peak-only maximum | Comparator-only maximum |
|---|---:|---:|---:|---:|
| Screened cosine |1569|11|10|7|
| Screened gap |2905|13|12|9|
| Unmixed cosine |13|2|2|1|
| Unmixed gap |22|2|2|1|

Each maximum is optimized separately. They cannot be added. Counting differences involving ties leaves the same maximum capacities. Four disjoint close comparisons can favor peak over cosine and none strictly favors cosine. All results reuse the same recording dates, with no verified source or prospective refusal threshold. A useful next test would require new close reference pairs without 5561.

## Replay

[Code](id_audiopeakreject.py) · [Trial credits](id-audiopeakreject-trials.csv) · [Day and label exclusions](id-audiopeakreject-summary.csv) · [Packing witnesses](id-audiopeakreject-capacity.csv). Lines are source comparison CSV lines counting the header as one. The script checks the #1754 x39 peak bin and reproduces both original audioabsent d9db9feeb score differences within 1e−12. Averages weight each comparison within reference pair and query date equally, then pairs and dates equally. PCM components use audioindependence 6f8401570.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopeakreject.py experiments/id-audioabsent-comparisons.csv ../inputs/id-audioindependence-components.csv
```
