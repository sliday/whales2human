# Historical frequency gets 56 hits on the same calls where shape gets 55

[Plan de79d2f55](id-offerprior-plan.md) · [Code](id_offerprior.py) · [Queries](id-offerprior-queries.csv) · [Cell contrasts](id-offerprior-cells.csv) · [Names](id-offerprior-names.csv) · [Scores and omissions](id-offerprior-summary.csv) · [Slot selection](id-offerprior-selection.csv)

**No stable cell can test which query gets which name.** All 1,600
distinct reallocations of the issued name multisets within date,
unit, type and click count give 55 hits. Only one of 23 cells has
two enrolled true names among accepted calls. On February 11, 2010
in U 5R1 the same name is offered 20 times and matches 19 labels.
This is compatible with a strong majority among selected calls.

| Same accepted queries | Shape | Most prior calls | Most prior dates | Most recent | Shuffled output |
|---|---:|---:|---:|---:|---:|
| Support, 129 | 82 | 89 | 88.25 | 51.83 | 80.90 |
| Stable, 73 | 55 | 56 | 55.50 | 31.17 | 55 |
| Stable, equal weight per date | 54.17% | 57.97% | 58.26% | 48.79% | 54.17% |

All controls keep the identical abstentions and split tied modes
equally. Nine support and five stable queries have no eligible
template. Both shape and frequency get all 34 stable 5562 queries
right. On 5722 they get 15 and 20 of 24. Gains on 5560, 5561 and
5703 offset four of those five losses.

## Two informative cells before the final veto

Four of 37 support cells have two enrolled test names. Of these
only two yield variable hit counts. On February 3, 2005 F 1+1+3
gets three of five vs 2.4 expected. On February 1, 2010 U 5R1 gets
one of two vs 0.5 expected. Jointly two of ten distinct allocations
in these cells attain four hits. The full conditional upper tail
is also 0.20. The other cells add no variation. Removing either
informative date leaves only the other. The 1.10-hit gain over
the matched shuffle cannot offset a less successful name mix
(80.90 vs 89 frequency hits). Among enrolled calls only, these
hit totals and informative cells are unchanged.

## Selection and assignment

Keeping as many support calls at random within each cell as the
stable rule keeps yields 52.50 expected shape hits vs 55 observed.
Frequency gives 56.05 expected vs 56 observed. Thus the stable
screen enriches for shape hits within cells, while the accepted
calls alone give no evidence of query-specific assignment beyond
the output mix. These comparisons condition on retrospective
[S01](../SOURCES.md#s01-dominica-dialogues) catalogue labels and
selected calls from Gero and colleagues. They cannot validate
caller identity or standalone performance on rejected calls.

Run with offerstable 97fd94db4.

```sh
python3 -IB experiments/id_offerprior.py ../inputs experiments/id-offerstable-queries.csv
```
