# A global gallery gives 22 stable hits and 23 errors without unit or type

The inferred type matches 2,286 of 2,676 S01 queries (85.4%, or 82.79% with equal dates). On the 56 query dates, **all 22 stable hits and 21 stable errors from supplied types survive**, with two additional errors on April 16, 2014. The planned no-extra-errors condition fails. No tag information enters.

| Type | Gate | Hits | Errors | Other unit / errors | Missing template errors | Withheld |
|---|---|---:|---:|---:|---:|---:|
| Supplied | #2333 |65|173|118 / 173|76|2438|
| Inferred | #2333 |62|179|125 / 179|90|2435|
| Supplied | Support |41|85|52 / 85|26|2550|
| Inferred | Support |40|83|51 / 83|25|2553|
| Supplied | Stable |22|21|7 / 21|9|2633|
| Inferred | Stable |22|23|9 / 23|11|2631|

Original precision falls from 27.3% to 25.7% and stable precision from 51.2% to 48.9%. Of 241 inferred offers, 138 have at least two winner dates and 123 also retain a rival on every deletion. The selected gallery lacks the recorded name on 1,161 queries. Another 32 lack any earlier type for the click count. Using the fixed 1,066 queries missing templates under supplied type, inferred errors number 82 originally and nine stable. Among all inferred offers, 125/241 (51.9%) originally and 9/45 (20%) after stability cross a unit boundary. Earlier unit histories are unambiguous. Units are checked only after selection.

## Date and name contributions

The 358 incorrect routes produce 26 original offers, all wrong with missing templates. Two survive. Both are calls labelled 5720 on April 16, 2014 (rows 8102 and 8110). Routing 4R2 to 4R1 leads to 6035. Excluding that date leaves identical stable offers. On the other hand, three supplied original hits disappear. There are no added hits.

Across 1,168 late queries on 13 dates, original hits/errors are 5/64 supplied and 5/62 inferred. Inferred support leaves 5/24. Stable results are 2/1 supplied and 2/3 inferred. Both hits are 5151 on 5R2, March 26 and 31, 2015. The shared error assigns 5561 to a March 19 call labelled 5151. The 333 calls labelled 5586 on March 2 yield eight errors in both modes and none survives. Early stable results are 20/20 for both modes. One label, 5722, supplies 15 of the 22 total stable hits. Full date contributions appear under day in the [summary](id-offerglobal-summary.csv).

## Comparison and scope

Reproduced pairnovel [report](https://github.com/alitsvin/whales2human/blob/119df213417d42345279e6de1d3d971e640bcc30/experiments/id-pairnovel.md)'s supplied-type global 5R1 result of one hit and 16 cross-unit errors on 200 late calls. Calfunit tested related S24G routing. This extends both to S01 date-deletion stability across types. With unit supplied, offerblindtype 2dee1acd6 had 55/18 stable hits/errors using supplied type and 56/18 using unit-specific prediction. Removing unit changes the competitors, radii and, for inferred type, routing.

Use strictly earlier daily centroids by count across units, with unnamed calls included for type. Only prior named calls train the global gallery. The route stays fixed during date deletions. The frozen evaluation panel conditions on catalogue unit availability, known labels, non-noise screening and day-level deduplication. Reused calls do not verify biological sources or live performance.

[Plan](id-offerglobal-plan.md) · [Code](id_offerglobal.py) · [Queries](id-offerglobal-queries.csv) · [Checks](id-offerglobal.txt)

```sh
python3 -IB experiments/id_offerglobal.py ../inputs | diff - experiments/id-offerglobal.txt
git diff --exit-code -- 'experiments/id-offerglobal-*.csv'
```
