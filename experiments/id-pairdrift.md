# The late 5R1 forced-choice loss disappears on three shared names

[Plan 706d494c1](id-pairdrift-plan.md) · [Code](id_pairdrift.py) ·
[Name-days](id-pairdrift-daily.csv) · [Frozen comparisons](id-pairdrift-matched.csv) ·
[End-2010 galleries](id-pairdrift-end2010.csv) · [Summary and omissions](id-pairdrift-summary.csv)

In [S01](../SOURCES.md#s01-dominica-dialogues) the daily supplied-unit
gallery falls from 141/194 to 38/86 forced hits on known labels.
Early dates include 45 automatic singleton hits. Late dates include
7/31 hits for 5759, absent before 2011. No early competitive U name
returns with an eligible known 5R1 in 2014–16. In particular these
data cannot test deterioration in the #2510 pair 5562/6058.

| Daily panel | Through 2010 | After 2010 |
|---|---:|---:|
| All known | 72.68% | 44.19% |
| At least two candidates | 96/149 | 38/86 |
| Also same IDs in both periods | 24/41 | 31/55 |
| Same IDs, equal dates within each ID, equal IDs | 63.23% | 64.02% |

## Freeze before both tests

Use each early competitive ID-day as a separate test, freezing all
templates before it. Reuse that gallery on each late day of the
same ID. Average date combinations per ID then weight IDs equally.
The 143 late exposures reuse 55 calls from four dates.

| Unit and ID | Early / late dates | Early forced | Late frozen | Late daily |
|---|---:|---:|---:|---:|
| F 5560 | 4 / 1 | 80.95% | 83.33% | 52.38% |
| J 5979 | 1 / 1 | 90.00% | 88.89% | 88.89% |
| J 5987 | 2 / 2 | 18.75% | 32.54% | 50.79% |
| Mean | | 63.23% | 68.25% | 64.02% |

The fixed change spans +0.63 to +8.09 points after omitting one
name. Directions vary by ID. With the #2333 gate correct answers
per query decline from 24.31% to 17.06% under identical galleries.
Wrong answers move from 4.46% to 4.89%. Daily updating yields 8.99%
correct and zero wrong under these weights. Correct answers per
query include refusals in the denominator.

## Isolate template updates and additional competitors

| Late forced accuracy, equal ID weights | Frozen | Update incumbents | Add new names | Both |
|---|---:|---:|---:|---:|
| Early anchors, supplied unit | 68.25% | 71.16% | 55.56% | 64.02% |
| Early anchors, global | 26.45% | 31.40% | 6.56% | 12.17% |
| End 2010, supplied unit | 62.17% | 64.02% | 62.17% | 64.02% |
| End 2010, global | 19.58% | 19.58% | 12.17% | 12.17% |

Locally only 5560 loses forced hits to adding competitors after
early anchors. Expansion after 2010 alone has zero net local cost.
Updating the end-2010 templates adds two hits (29 to 31 of 55).
The global roster changes support and includes earlier singleton
unit days. Its early matched score was 21.35%. End-2010 references
are evaluated only on later calls.

Composition, sparse overlap and changes to the roster limit any
interpretation as drift. These descriptive comparisons reuse Gero
and colleagues' Dominica recordings and known pairnovel results.
They cannot isolate physical caller changes from recording conditions.

Run `python3 -IB experiments/id_pairdrift.py ../inputs`.
