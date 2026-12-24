# The earlier four-name gallery recovers zero complete pairs by shape

[Plan f25c4ac07](id-pairroster-plan.md) · [Code](id_pairroster.py) · [Decisions](id-pairroster-decisions.csv) · [Day and panel counts](id-pairroster-summary.csv)

**Holding the original squared cost fixed, shape falls from 12/12 to 0/12 complete pairs** when the two true names are withheld. On the six pairs with separate click windows it falls from 6/6 to 0/6. The primary sum of ordinary distances falls from 11/12 to 0/12 and from 5/6 to 0/6. The two costs differ even when the names are given.

Every date has four earlier F 1+1+3 templates, 5130, 5560, 5561 and 5727. The true two names are always available. Summing ordinary shape distances over distinct assignments gets 8 of 24 individual calls right. Of 16 errors, 13 select someone outside the true pair. This happens at least once on every pair. On February 3 all seven assignments choose 5130 and 5560 in some order instead of 5560 and 5561.

| Four-name rule | Both right /12 | Right / wrong / withheld calls | Both right /6 clear | Clear right / wrong / withheld |
|---|---:|---:|---:|---:|
| Shape, separate |0|7 / 17 / 0|0|3 / 9 / 0|
| Shape, distinct |0|8 / 16 / 0|0|3 / 9 / 0|
| Shape, distinct with gate |0|2 / 2 / 20|0|0 / 2 / 10|
| Duration, separate |1|4 / 20 / 0|1|2 / 10 / 0|
| Duration, distinct |1|8 / 16 / 0|1|4 / 8 / 0|
| Duration, distinct with gate |1|4 / 1 / 19|1|2 / 1 / 9|

The #2333 gate requires the proposed name to be uniquely nearest and strictly within half its nearest rival distance from that template. Each call may abstain independently. No assignment is retried. The gated totals also hold for separate choice. Duration has eight tied distinct assignments by absolute distance, four on the clear subset. Results average over all minimizers within 1e−12. Squared duration has no ties and gives 11 right and 13 wrong with one complete pair. Shape has no ties. Equal-date individual accuracy on all pairs is 29.46% for distinct shape and 37.50% for distinct absolute duration.

## Scope

The [S01](../SOURCES.md#s01-dominica-dialogues) earlier daily mean templates use unmasked normalized gap shares or duration, with equal day weights. Compare individual [S07](../SOURCES.md) calls on one mono channel, holding the two-call selection fixed. Unlike [Duet](../theories/failed/duet.md) the test does not group calls by speaker or limit the gallery to 30 days. Unlike contextpairs #2510 no test names enter the expanded scoring. Rebuild the pairday support and verify each original oracle squared and separate score.

Calls overlap in time. Clear means no overlapping 441-sample mark windows across the tied detection sets. The 12 components represent four dates and three recurring name pairs, connected through shared histories. The six clear components represent only three dates and two pairs. Selection still supplies the unit, type and existence of two known distinct labels. This cannot establish independent identity, field error rates or an ability to reject unseen names.

Run with paircoverage, [mark sets](id-pairday.md) and pairday f628fbd32.

```sh
python3 -IB experiments/id_pairroster.py ../inputs experiments/id_paircoverage.py ../inputs/id-markambiguity-sets.csv experiments/id-pairday-historical.csv
git diff --exit-code -- 'experiments/id-pairroster-*.csv'
```
