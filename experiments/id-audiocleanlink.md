# Six disjoint links remain and every maximum set needs 5560

The [planned](id-audiocleanlink-plan.md) strict #2539 check fails. Profile gets at least five of six raw decisions correct and never loses to level on unweighted counts. **Balancing by query date and label can reverse the lead.** The exact profile minus level range is −18.75 to +50 percentage points. All maximum solutions reuse some of the same evidence, including query clip 216 (5561 on February 3). The 623,808 sets are combinatorial alternatives on one dataset, with no frequency or significance interpretation.

## How much information remains?

The archive-wide 2 ms screen leaves 2,656 of 2,955 triples. Requiring one recorded label throughout each original PCM component leaves 109 triples using 31 clips and components, 12 queries, five query dates and four query labels. The #2144 cross-label window veto removes no further triple. Screening mixed components alone had left 139. These guards only concern known annotations. Unassigned sounds and uncertain labels can remain.

At maximum size, 108 of the 109 triples occur in at least one set. Each set uses 18 components with 3–5 query dates and 3–4 query labels. All use January 23 references, February 1 and 3 queries and all four labels somewhere. Label 5130 is a query in only 122,256 sets.

| Contrast | Raw range, extra hits out of six | Balanced range in percentage points | Balanced losses / ties / wins |
|---|---:|---:|---:|
| Profile minus level |0 to 3|−18.75 to 50|6,696 / 31,560 / 585,552|
| Profile minus shape |0 to 5|0 to 90|0 / 14,484 / 609,324|
| Profile minus duration |1 to 6|10 to 100|0 / 0 / 623,808|

## Repacking after removal from all roles

| Omitted | Maximum size | Query dates | Query labels | Balanced profile minus level, points |
|---|---:|---:|---:|---:|
| 5560 |1|1|1|0|
| 5561 |5|3–5|2–3|−12.50 to 62.50|
| 5727 or January 23, separately |2|1–2|2|0 to 50|
| 5130 |4|3–4|2|0 to 50|
| February 1 |4|3|3|−16.67 to 16.67|
| February 2 |5|3–4|2|−12.50 to 50|
| February 3 |5|4|3|25 to 37.50|
| February 7 or 18, separately |6|3–4|3–4|8.33 to 50|

Without 5560 only six candidate triples survive, all using query 216 and tying profile with level. The key missing support is a second set of reference dates and label pairs that can supply disjoint comparisons without 5560. This test assumes one matching catalogue label is offered. Neither source attribution nor independent biological replication follows.

## Verification

[Code](id_audiocleanlink.py) · [Screens](id-audiocleanlink-support.csv) · [Capacity](id-audiocleanlink-capacity.csv) · [Role counts](id-audiocleanlink-roles.csv) · [Coverage](id-audiocleanlink-coverage.csv) · [Exact fractions and extremal witnesses](id-audiocleanlink-extremes.csv). Lines include the header of audiolink 10b8baa60. The script reuses fixed scores, checks audioscreen d85428cce flags and audioindependence components, enumerates by query, and independently verifies sizes and solution counts by deleting or taking each vertex of the conflict graph. Integer weights average queries equally within date and name, names within date, then dates equally.

```sh
python3 -IB experiments/id_audiocleanlink.py experiments/id-audiolink-triples.csv experiments/id-audioscreen-clips.csv ../inputs/id-audioindependence-components.csv
```
