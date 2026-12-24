# Separate reference dates add two U comparisons and no other unit

[Plan ce1f009d0](id-pairhistory-plan.md) · [Code](id_pairhistory.py) ·
[All shared target days](id-pairhistory-support.csv) · [Reference dates and scores](id-pairhistory-cells.csv) · [Summary](id-pairhistory-summary.csv)

**Transfer remains untested.** In [S01](../SOURCES.md#s01-dominica-dialogues)
six 5R1 pair-days outside U have concurrent names. Neither name
has earlier qualifying calls in four cases (A, D, S, V). Only one
has history in the other two (J and S). In [S24G](../SOURCES.md#s24g-identity-cues)
the only non-U pair-day is that same J case. No usable target
excludes both 5562 and 6058.

## Two added targets in both releases

On 2010-02-01 the six calls from 6035 are compared first with six
from 5562 and then with four from 6058. The 6035 template uses
three calls from 2009-02-18. The other templates use 21 and 14
calls from 2010-01-24. The 340-day separation confounds reference
conditions with name. Both comparisons reuse the same 6035 calls
and template. The same recordings occur in both releases.

| Pair | Paired shape | Paired duration | Separate shape | Separate duration |
|---|---:|---:|---:|---:|
| 5562 / 6035 | 36/36 | 12/36 | 100% | 58.33% |
| 6035 / 6058 | 10/24 | 9/24 | 54.17% | 58.33% |

The combinations share calls. The average 70.83% paired shape score
hides a below-half result without 5562. Neither comparison adds an
ID pair or a target date to the original panel.

## Same five pair-days as #2510

With prior shared support the latest references always coincide.
Differences from the original are due to using fewer reference days
and changing their weights. The balanced row first averages earlier
references per target. Each column gives paired shape / duration,
averaging within later date then across three dates.

| Reference selection | S24G | S01 |
|---|---:|---:|
| Original eight cells | 94.02 / 45.88% | 94.35 / 46.10% |
| Original balanced by target | 92.60 / 43.79% | 93.23 / 43.88% |
| Latest shared or individual | 91.95 / 38.64% | 92.53 / 39.00% |
| Latest individual including two added targets | 85.46 / 39.10% | 86.05 / 39.46% |

The comparison supplies both names, unit and type. These catalogue
matches on Dominica Sperm Whale Project data from Gero and colleagues
cannot establish biological identity.

Run `python3 -IB experiments/id_pairhistory.py ../inputs`.
