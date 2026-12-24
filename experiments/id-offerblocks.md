# Repeated participants leave just four consistent assignments

[Plan 151791d3e](id-offerblocks-plan.md) · [Code](id_offerblocks.py) · [Ten ID-day blocks](id-offerblocks-blocks.csv) · [Permutations](id-offerblocks-assignments.csv) · [Tails and omissions](id-offerblocks-summary.csv)

The four informative offerslots cells contain 143 calls, ten ID-day
blocks and **five distinct recorded IDs**. There are two disjoint
sets of participants. U reuses 5562 and 6058 on three dates plus
6035 on the last two. F contributes 5561 and 5727 on one date.
Only two labels receive suggestions, 5562 and 5561. Physical caller
independence cannot be established from these data.

We kept all events, offers and refusals fixed. For each permutation
of enrolled name blocks present on a date, subtract the expected
hits after moving outputs including blanks uniformly in that cell.
This expectation is the sum over suggested labels of offer count
times reassigned true count divided by cell size. No within-day
sequence or receiver assumption enters.

| Panel | Hits | Mobile expectation | Excess | Separate date upper tail | Consistent upper tail |
|---|---:|---:|---:|---:|---:|
| U 5R1 | 34 | 18.163 | 15.837 | 4/72 | 1/2 |
| F 1+1+3 | 1 | 0.140 | 0.860 | 1/2 | 1/2 |
| Combined | 35 | 18.302 | 16.698 | 4/144 | 1/4 |

Separate dates allow 2 × 6 × 6 × 2 assignments yielding 36
different excesses. The same inclusive ranks hold for equal-date
mean excess per query. Deleting any one date leaves a positive
excess with separate-date upper tails from 4/72 to 2/24.

## Preserve one mapping across dates

The January 24 roster contains only 5562 and 6058. Thus the sole
nonidentity U exchange swaps these two on every date, leaving
6035 fixed. F independently allows the exchange of 5561 with 5727.
With both original mappings there are 35 hits. Swapping F alone
gives 34, U alone one, and both zero. The observed centered statistic
is maximal, but just one of four assignments can occupy that rank.
Only two binary exchanges exist, with no basis to claim statistically
independent animals. On U the constrained mean excess itself is
+1.93 because 6035 cannot exchange with the repeated pair.

The very small individual-slot tail from offerslots measures
concentration of suggestions on selected calls. Repeated labels
sharply limit evidence for transfer. #1275 used whole blocks in
a different classification task. This test reuses the four cells
selected after observing offerslots, with fixed historical forecasts
and [S01](../SOURCES.md#s01-dominica-dialogues) catalogue labels
from Gero and colleagues. It cannot verify the acoustic source.

Run with offerstable 97fd94db4 and offerslots d9226c8d3.

```sh
python3 -IB experiments/id_offerblocks.py experiments/id-offerstable-queries.csv experiments/id-offerslots-cells.csv
```
