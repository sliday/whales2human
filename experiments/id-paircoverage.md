# Only J 1+1+3 supplies two repeat names on four different dates

[Inventory plan 61c0020b7](id-paircoverage-plan.md) · [Code](id_paircoverage.py) · [Filter counts](id-paircoverage-filters.csv) · [Types](id-paircoverage-types.csv) · [Units](id-paircoverage-units.csv) · [Names and dates](id-paircoverage-names.csv) · [Pairs](id-paircoverage-pairs.csv)

Of 3,789 late S01 calls, 3,760 survive timing checks, 3,598 remain
after day copies, 1,286 have four-digit IDs, 1,240 have a single
unit and 1,168 are typed. The early screen retains 1,508/4,388.
No eligible score was computed in this inventory.

[Frozen test](id-paircoverage-test.md) · [Removing the correct name](id-pairabsence.md) · [Source checks](id-pairjlabels.md)

| Late filter | Unit/type/count/name combinations | Calls |
|---|---:|---:|
| Eligible | 73 | 1168 |
| Name already enrolled | 19 | 347 |
| With earlier rival | 17 | 321 |
| Two late dates | 6 | 150 |
| Second repeat name | 2 | 67 |
| Four distinct dates available | 2 | 67 |

Across 23 eligible type/count strata and 79 unit cells, only J
1+1+3 survives. ID 5981 supplies 39 calls on 2015-04-10 and
2016-05-13. ID 5987 supplies 28 on 2014-04-24 and 2016-05-12.
No common day separates date from name. Two dates are adjacent.
ID 5979 contributes 37 more on 2015-04-10 only. Every late J
1+1+3 name is in the earlier four-name gallery.

[#1275](../theories/current/caller-by-type.md) included the 19 calls
of 5987 on 2014-04-24. The 710 calls on its five dates across
types precede its extra near-duplicate rule. [#1360](../theories/failed/duration-shape.md)
tested historical 5R1 and interval windows on overlapping archive
material. Later dates include previously used views. This is a
support audit of [S01](../SOURCES.md#s01-dominica-dialogues) from
Gero and colleagues, without new recordings or caller verification.

[Shorter history](id-pairearly.md) uses earlier years and different names. On three competitive dates the shape lead depends on weighting. There are 77 shape hits versus 79 duration hits in 141 calls.

[Common receiver](id-pairday.md) finds no strict same-channel contrast with disjoint spans. Twelve historical pairs overlap in time. Their two-way matching scores require a supplied pair of names.

[Outside J](id-pairreplicate.md) only F and U supply simultaneous returns for 1+1+3. Shape scores 29.91% by date versus 26.15% under label permutation. Removing F leaves one U date below expectation.

[Masking intervals](id-pairoverlap.md) next to possible shared clicks leaves one correct pairing, one error and four abstentions among six affected cases. All eight scored pairs share a name.

[Re-pairing](id-pairshuffle.md) within each date and pair of supplied names leaves all 12 shape matches unchanged under all 20,160 assignments. There is no contrast for actual pairing.

[Withholding the two names](id-pairroster.md) and choosing from all four earlier templates reduces exact shape matches from 12/12 to 0/12 at the same squared cost. The gate retains two right answers and two errors on 24 calls.

[Removing a shared shift](id-paircenter.md) lowers complete assignment accuracy from 24.30% to 14.39% across nine other dates. Both methods have to select two different names from at least three.

## Replay

Run the scripts from the repository root. Both the inventory and frozen test use `../inputs/S01/DominicaCodas.csv` from Sharma et al. and the Dominica Sperm Whale Project. The source checks also use S19A and S58B as listed in the script and the S1663B photo workbook at `../inputs/independentset/photo.xlsx`.

Run `python3 -IB experiments/id_paircoverage.py ../inputs`.
