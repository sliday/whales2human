# S24G repeats the early encounters in offerstable

**No independent replication is available.** All 78 workbook dates and all 15 four-digit IDs occur in S01. All 4,116 workbook calls have timing keys in S01 with the same multiplicity. There are 4,112 one-to-one links and two keys with two rows each in both catalogues. Those four rows are excluded from paired attribution. No new date or name remains after eligibility screening either. The workbook ends April 17, 2010 and cannot address the later failures.

## Refit within each catalogue

Use only strictly earlier dates, with the original #2333 gate. Delete each template date across all names in turn and recompute means and radii. Support requires two winner dates and at least one rival after every deletion. Stability requires the same issued name every time. Each table entry under a gate gives hits / wrong offers. The last column gives expected hits from uniformly selecting the same stable count per date among support survivors.

| Panel | Calls | Original | Two dates | Support | Stable | Expected |
|---|---:|---:|---:|---:|---:|---:|
| S01 full |2676|164 / 247|105 / 95|82 / 47|55 / 18|49.94|
| S01 through 2010 |1508|141 / 91|83 / 47|79 / 35|55 / 16|49.60|
| S24G full |1453|143 / 85|87 / 43|83 / 36|56 / 15|50.44|
| Common queries, S01 |1406|136 / 87|82 / 46|78 / 35|54 / 16|48.99|
| Common queries, S24G |1406|140 / 84|86 / 42|82 / 35|55 / 15|50.29|

S24G gives 71 stable offers across 16 of 38 query dates. Of 373 calls missing a template for the recorded name, 25 originally receive a wrong name and three survive. Seven dates permit different hit counts under daily allocation. Exact convolution gives an inclusive upper tail of 0.00294. This describes allocation on fixed, dependent calls. It does not measure transfer. Of 56 hits, 34 are on 5562 and 16 on 5722. Removing 5562 from evaluation leaves 22 versus 20.34 expected (tail 0.217). Removing February 11, 2010 leaves 36 versus 34.51 (0.253). These are the smallest gains across single ID and day omissions with fits held fixed.

## Which records change?

Of 4,112 unique links, 230 differ in ID field and 729 in uppercase type, including 35 differing in both. All mapped units agree. The 102 eligible only in S01 and 47 eligible only in S24G account for the difference in early query counts. All 1,406 common queries agree on ID. Of those, 159 change type and none of these produces a stable offer in either catalogue.

Among 1,247 unchanged queries with native histories, 69 get the same stable name in both. Two change eligibility for a stable offer. These post hoc traces explain how historical annotations matter.

* On February 9, 2009, row 1109 for 5561 falls outside the S01 gate and becomes a stable workbook hit. Earlier 1+1+3 examples of 5561 rise from 49 to 75 across the same five dates. The gallery grows from four to five names.
* On March 4, 2010, row 1486 for 5727 loses a stable wrong offer of 5560. Row 861 on February 3, 2005, the only earlier 5561 example of 5R2, becomes NOISE. Omitting February 12, 2010 then leaves 5560 without a rival.

Two more stable hits change with query inclusion itself. On March 4, 2010 row 1654 enters as 1+1+3 instead of 5-NOISE and row 1678 drops as NOISE instead of 6I. Row numbers include the header and are for lookup only. Links use timing. The change in labels and support is a sensitivity check on shared recordings. Catalogue agreement cannot verify emitters.

## Local reproduction

[Plan](id-offerexternal-plan.md) · [Code](id_offerexternal.py) · [Overlap](id-offerexternal.txt) · [Matched row locators and change flags](id-offerexternal-links.csv) · [Changed histories](id-offerexternal-changes.csv) · [S01](id-offerexternal-S01.csv) · [S24G](id-offerexternal-S24G.csv) · [1,140 deletion refits](id-offerexternal-trace.csv) · [Counts](id-offerexternal-summary.csv) · [Exact allocation](id-offerexternal-comparisons.csv)

Use the S01 input in [the main report](id-offerage.md), openpyxl and the [S24G](../SOURCES.md#s24g-identity-cues) workbook at `../inputs/S24G/gero2016_identity_cues_ici.xlsx`. The last check compares every original query field to offerstable 97fd94db4.

```sh
python3 -IB experiments/id_offerexternal.py ../inputs | diff - experiments/id-offerexternal.txt
git diff --exit-code -- 'experiments/id-offerexternal-*.csv'
cut -d, -f2- experiments/id-offerexternal-S01.csv | diff - experiments/id-offerstable-queries.csv
```
