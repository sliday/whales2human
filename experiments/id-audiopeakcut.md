# A historical peak cutoff admits only exact sample matches on the broad panel

The [planned](id-audiopeakcut-plan.md) peak rule rejects all 771 outsider slots and makes no member mistakes on the broad panel, at the cost of 199 fewer hits than maximum cosine. Every one of its 595 issues matches a reference at the **same integer lag**. This follows from the historical medians. No exact-match rule was added. Of 1,753 available slots, 1,731 have a permitted distance of zero or half a sample. The other 22 permit one sample.

| Historical rule | Hits | Member errors | Member refusals | False outsider | Outsider refusals |
|---|---:|---:|---:|---:|---:|
| Broad cosine |794|10|178|300|471|
| Broad peak |595|0|387|0|771|
| Unmixed cosine |11|0|2|19|2|
| Unmixed peak |11|0|2|6|15|

Only 21 query clips underlie the broad slots. The 595 peak hits use 14 clips, with 554 hits on 5560, 38 on 5561 and three on 5727. February 3 accounts for 592 hits and February 7 for three. Removing 5560 from any test role leaves 41 peak versus 47 cosine hits, both rejecting 12 outsiders. Removing February 3 leaves three versus ten hits, both rejecting 35 outsiders. The unmixed panel covers six clips on February 3. Its permitted distances are 2, 2.75 or 3.5 samples. Its six false accepts involve four 5560 clips. A further 1,874 broad and 35 unmixed slots have insufficient calibration and are excluded from all refusal counts.

## Equal issue counts change the comparison

At the broad peak quota per day and exact pair, cosine has 534 hits, eight member errors and 53 outsider errors versus 595 hits for peak. At the larger cosine quota, peak with a tie veto instead gives an expected 778.1 hits, 16 errors and 309.9 outsider accepts versus 794, 10 and 300 for cosine. The peak advantage therefore depends on the issue count. Within unmixed at the peak quota, both have 11 hits and six false accepts. One issue cannot be filled under the unmixed cosine quota without breaking a peak winner tie. Capping both at 29 total issues yields ten peak versus eleven cosine hits and 19 versus 18 false accepts.

Broad peak winner ties affect 18 members and ten outsiders. Only one tied member meets its threshold. Four member slots equal the cutoff, three of them issued. Both unmixed member ties equal the cutoff and are withheld. One unmixed outsider equals its cutoff and is accepted. For the offline cosine quota only, allowing uniform name choice on ambiguous winners would yield 781.6 expected broad hits, 19.5 member errors and 302.9 outsider accepts. Cutoff rank ties receive fractional weight throughout the offline comparisons. No batch quota is a live decision rule.

The consistency criterion fails. Reused references, correlated recordings and the concentration of exact sample matches on one catalogue label limit interpretation. A future test should check sensitivity to lag quantization before treating exact equality as transferable. These data do not establish caller identity.

## Local verification

[Code](id_audiopeakcut.py) · [Slot decisions](id-audiopeakcut-slots.csv) · [Ties](id-audiopeakcut-ties.csv) · [Counts, quotas and omissions](id-audiopeakcut-summary.csv). The replay verifies every primary calibration history, trial count and cosine decision against audioglobalcut 8f42b7cce using audiolink 10b8baa60, audioscreen d85428cce and audioindependence 6f8401570. Omissions preserve historical cutoffs and recalculate batch quotas.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopeakcut.py experiments/id-audioglobalcut-slots.csv ../inputs/id-audioindependence-components.csv ../inputs/id-audiolink-triples.csv ../inputs/id-audioscreen-clips.csv
```
