# A one-hit edge over normalized distance comes from one date

[Post hoc plan 3cb14f22f](id-offermargin-plan.md) · [Code](id_offermargin.py) ·
[Quotas](id-offermargin-summary.csv) · [Contributions](id-offermargin-details.csv) ·
[Exchanges](id-offermargin-exchanges.csv) · [Omissions](id-offermargin-omit.csv) ·
[Past thresholds](id-offermargin-days.csv) · [Chronological scores](id-offermargin-prior.csv)

The lead fails the date omission screen. Of the 129 offerstable
support survivors, 73 pass every reference-day deletion with 55
hits, 13 wrong known and five wrong open. Matching daily quotas
reproduces the preliminary counts. Matching type and click count
as well reduces the advantage over distance/radius to **one hit**.
No distance-based rule has a split tie at any quota boundary.

| Quota | Stable | Distance / radius | Distance | Radius − distance | Random expected |
|---|---:|---:|---:|---:|---:|
| Date | 55 | 52 | 51 | 52 | 49.94 |
| Date and type/count | 55 | 54 | 54 | 53 | 53.00 |
| Also unit | 55 | 54 | 53 | 53 | 52.50 |
| Date and type/count excluding true 5562 | 21 | 20 | 21 | 19 | 19.45 |

The last row uses 39 offers chosen from 88. Excluding suggestions
of 5562 instead gives 21 vs 20 normalized hits among 37 retained
from 83. Both are evaluation exclusions with frozen predictions.

## The decisive exchange

Under daily normalized ranking the three extra stable hits come
from February 11 and March 4, 2010. With type quotas 68 offers
overlap. Four of the five exchanges trade equal outcomes. Only
February 11 remains decisive. On two 4D queries labelled 5722,
normalized ranking keeps query 1012 suggesting 5130 (0.5590) over
1003 suggesting 5722 (0.5759). In the offerstable trace removing
February 15, 2005 leaves 5130 nearest but outside the new radius
(0.009657 vs 0.009126). Stability keeps the correct 1003 instead.
Both methods retain five open errors. Dropping February 11 erases
the lead. This is a retrospective batch comparison.

## No current-day quota

A threshold imitating the previous stable acceptance count among
all earlier support offers issues 70 answers, 46 correct, 19 wrong
known and five wrong open. Stability issues 73 with 55 correct.
The first five queries lack calibration and both methods withhold.
All six later-era threshold offers and both late stable offers are
wrong. Excluding true 5562 only in scoring gives 16/40 threshold
vs 21/39 stable. The threshold uses earlier stability decisions
without correctness labels. It still requires earlier refits.
Results on reused [S01](../SOURCES.md#s01-dominica-dialogues) records
from Gero and colleagues cannot establish prospective performance.

Run against offerstable 97fd94db4.

```sh
python3 -IB experiments/id_offermargin.py experiments/id-offerstable-queries.csv
```
