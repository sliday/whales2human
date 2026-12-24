# Single calls retain the U 5R1 advantage on three later dates

[Plan 5eff1e1b8](id-pairblind-plan.md) · [Code](id_pairblind.py) ·
[Cells and recalls](id-pairblind-cells.csv) · [Names](id-pairblind-names.csv) ·
[Dates, units, types and omissions](id-pairblind-summary.csv)

U 5R1 shape accuracy falls from **94.02% to 88.87%** when each
later call can independently choose either known name. Duration
moves from 45.88% to 47.50%. All eight cells favor shape. Six
reuse 5562 against 6058. Equal pair weights give 78.13% vs 46.02%.
Omitting any date in either role leaves a 34.14–44.94 point lead.
Omitting 5562 leaves one cell at 63.54% vs 40.63%, omitting 6058
one at 79.17% vs 47.83%. Omitting 6035 leaves 91.72% vs 48.77%.

| Unit and type | Cells | Distinct later calls | Shape | Duration | Shape preferred share | Shape same name |
|---|---:|---:|---:|---:|---:|---:|
| F 1+1+3 | 15 | 161 | 59.11% | 67.53% | 86.41% | 76.03% |
| J 1+1+3 | 16 | 203 | 48.07% | 44.55% | 78.62% | 63.75% |
| U 5R1 | 8 | 96 | 88.87% | 47.50% | 60.02% | 21.01% |
| F 7I | 1 | 2 | 100% | 100% | 50% | 0% |
| U 6D | 1 | 7 | 62.50% | 75% | 87.50% | 75% |
| U 9I | 1 | 3 | 0% | 25% | 50% | 0% |
| All | 42 | 472 | 63.00% | 55.21% | 75.97% | 55.63% |

Each cell balances the two recalls. Average cells by later date,
then dates equally. Preferred share measures how often the more
popular template wins with equal name weights within a cell. Same
name counts cross-name combinations assigned one label twice.
U 5R1 shape recall is 97.22% for 5562, 82.74% for 6058 and 70.83%
for 6035 on just one later date for the last name. Across 1+1+3
shape trails duration 54.20% to 57.32%.

Overall forced scores reproduce contextpairs (a697c1e91) at
70.19% vs 62.65%. Independent choices lead by 7.79 points, ranging
from +3.30 to +10.94 after date omissions and −2.04 (remove 5562)
to +13.29 after ID omissions. The aggregate advantage still depends
on 5562. The same [S24G](../SOURCES.md#s24g-identity-cues) records
from Gero and colleagues recur across comparisons. Unit and type
are confounded for 5R1. Supplying the type, unit and both candidate
names precludes claims about unrestricted identification, biological
source or listener behavior.

Run `python3 -IB experiments/id_pairblind.py ../inputs`.
