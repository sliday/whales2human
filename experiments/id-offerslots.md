# Stable answers concentrate on 5562 calls across three dates

[Plan 30cb56cc9](id-offerslots-plan.md) · [Code](id_offerslots.py) · [Cells](id-offerslots-cells.csv) · [Exact tails and omissions](id-offerslots-summary.csv) · [Recorded and proposed names](id-offerslots-contributions.csv)

**Choosing where to answer explains the contrast.** Offerprior
(e1f587376) found that keeping the 73 accepted slots fixed makes
55 hits inevitable under within-cell reassignment of names. Moving
the 2,603 refusals as well gives **55 hits vs 38.30 expected**.
Only four of 255 date/unit/type/count cells permit hit variation.
They contain 143 queries and 36 offers. Each of these four cells
issues only one distinct name.

| Date | Unit and type | Issued label | Queries | Offers | Hits | Expected |
|---|---|---|---:|---:|---:|---:|
| 2010-01-24 | U 5R1 | 5562 | 35 | 14 | 14 | 8.400 |
| 2010-02-01 | U 5R1 | 5562 | 16 | 1 | 1 | 0.375 |
| 2010-02-11 | U 5R1 | 5562 | 49 | 20 | 19 | 9.388 |
| 2010-03-04 | F 1+1+3 | 5561 | 43 | 1 | 1 | 0.140 |

Among 23 cells with any answer, the remaining 19 contribute 20
fixed hits. Across all dates the exact inclusive upper tail is
399/14872440471140912 (about 2.68 × 10⁻¹⁴). Removing February 11
leaves the smallest excess, 7.09 hits. The three U dates account
for 15.84 of the 16.70 excess. Without the 75 recorded 5562 queries
and their outputs, 39 offers remain with 21 hits against 20.14
expected. Only March 4 can vary, with upper tail 6/43. Converting
all suggestions of 5562 to refusals instead leaves 37 offers and
the same hit distribution.

## Missing-template errors cannot vary

All five errors on queries lacking a template are fixed across
every allocation, including after excluding true 5562. Suppressing
5562 suggestions leaves four such errors, also fixed. The inclusive
lower tail is one in each case. There is no within-cell test of
preferential rejection of unknown names here.

The calculation preserves output multisets within cells and
convolves integer counts of possible allocations. It holds historical
forecasts fixed. Related calls, reused reference dates, the prior
selection of this panel and unverified exchangeability prevent
interpreting the small conditional tail as independent evidence
of caller recognition. The result concerns [S01](../SOURCES.md#s01-dominica-dialogues)
labels from Gero and colleagues. It gives no evidence that the rule
distinguishes between two issued names within a cell.

Run with offerstable 97fd94db4.

```sh
python3 -IB experiments/id_offerslots.py experiments/id-offerstable-queries.csv
```
