# The U 5R1 result survives two noise edits but gains no new date pair

[Plan aa95acb62](id-paircross-plan.md) · [Code](id_paircross.py) ·
[Links](id-paircross-links.csv) · [Annotation differences and matches](id-paircross-annotations.csv) ·
[Names by day](id-paircross-days.csv) · [Shared dates](id-paircross-support.csv) ·
[Cells](id-paircross-cells.csv) · [Summary](id-paircross-summary.csv)

The same eight #2510 cells survive on every panel. Paired assignment
uses one later call from each known name. Separate choices allow the
same template twice. Both average cells within later date then weight
the three later dates equally. Only unit U supports the comparison.

| U 5R1 history | Eligible / used calls | Paired shape | Paired duration | Separate shape | Separate duration |
|---|---:|---:|---:|---:|---:|
| Identical calls in either release | 121 / 111 | 94.35% | 46.10% | 89.00% | 47.53% |
| Full S01 | 123 / 111 | 94.35% | 46.10% | 89.00% | 47.53% |
| Full S24G | 123 / 113 | 94.02% | 45.88% | 88.87% | 47.50% |

Of 141 raw U 5R1 calls in [S24G](../SOURCES.md#s24g-identity-cues),
139 link uniquely to [S01](../SOURCES.md#s01-dominica-dialogues).
Unit and ID agree on all 139, including unassigned labels. Type
agrees on 136. From S01, 136/165 link uniquely with full agreement,
27 have no match and two have ambiguous keys. The strict eligible
overlap is 121/123 (98.4%) in either direction. On 2010-02-11
one S24G call each from 6035 and 6058 retains its ID but becomes
5-NOISE in S01. Two additional S01 calls from 5151 on 2015-03-31
have no second eligible U name that day.

## No independent pair

Across units all 250 eligible S24G calls link with matching IDs,
248 with matching type. Of 488 eligible S01 calls, 288 link uniquely,
including 40 named calls labelled zero in S24G. Every linked
eligible S01 call keeps unit and type. No pair in A, D, F, J, S
or V shares two dates in the entire S01 release.

Removing the 5562/6058 pair leaves 5562/6035 and 6035/6058 on
2010-02-01 → 2010-02-11 only. Paired shape agreement is 82.61%
on S01 and 79.63% on S24G. Removing both names leaves zero cells.
The difference tests annotation sensitivity in shared Dominica Sperm
Whale Project material from Gero and colleagues. It supplies no new
evidence of physical caller identification. [#1201](id-verification.md)
used pooled targets. Calftransfer tested a cumulative rejection rule.

Run `python3 -IB experiments/id_paircross.py ../inputs`.
