# A first-day bundle still misses nine of eleven supported units

Even with all eligible calls of each new label grouped together, the joint click-count and duration histogram matches **2 of 11** units with prior history and competitors. The same number match by historical date frequency or a vote of individual shape predictions. A random single call's shape gives 24.63% expected accuracy on these 11 labels, above the full joint score of 18.18%. Dropping any one evaluation date leaves the joint score 2.09–17.09 percentage points below single shape. The planned test fails.

## Coverage

All 859 unitfirst queries are included across 30 first-ID dates grouped by label on 20 calendar days. Seventeen IDs have no earlier named examples from their unit. On ten of them the joint rule issues a wrong unit and on seven it abstains. Two more have only their own unit available. Eleven have both their unit and a rival across click counts, one more than in unitfirst's count-specific test. Each supported ID has its own date, so equal-ID and equal-date accuracies coincide there.

| Full bundle rule | Right / wrong / withheld, all 30 | Equal date, all 20 dates | Right / wrong / withheld, supported 11 |
|---|---:|---:|---:|
| Joint count and duration |2 / 19 / 9|10.0%|2 / 9 / 0|
| Count histogram |4 / 17 / 9|20.0%|4 / 7 / 0|
| Duration quartile histogram |3 / 18 / 9|15.0%|3 / 8 / 0|
| Historical active dates |2 / 19 / 9|7.5%|2 / 9 / 0|
| Vote by individual call shape |2 / 14 / 14|10.0%|2 / 7 / 2|
| Vote by individual call duration |5 / 14 / 11|22.5%|5 / 4 / 2|

The two joint hits are 6058 and 5563. All four later supported IDs miss, including 5586 with 370 calls. Both first-time labels on the only mixed first-ID date, March 19, 2015, miss. One of them, 6070, has earlier pooled mentions excluded from training. Removing single dates changes the joint advantage over frequency and full shape votes from −10 to +10 points. The relatively high duration vote score comes from just five matches including one late hit.

## Matched bundle sizes

Exclude 6059 with two calls for this comparison. Accuracy on ten supported IDs counts abstentions as misses. A single call uses its own vote. Every classifier sees the same sampled calls.

| Rule | One random call | Three random calls | Whole bundle |
|---|---:|---:|---:|
| Joint |21.59%|18.40%|20%|
| Count |12.13%|24.11%|30%|
| Duration quartiles |31.48%|29.13%|30%|
| Historical dates |20%|20%|20%|
| Shape vote |22.09%|16.40%|20%|
| Duration vote |39.16%|39.64%|50%|

Single-call expectations are exact. Triples use exhaustive enumeration except five IDs with over 4,096 possible triples, including three supported IDs (5979, 5586 and 5726). Those averages use 4,096 seeded draws per ID without replacement within draws. These repeated draws add no independent observations.

## Scope and replay

Unlike #1016's paired unit-day folds and calfcomposition's mixed peers, the oracle groups one label's first raw day before evaluating. This privileged grouping may be unavailable even retrospectively for unknown callers. It is an optimistic information setting, without a guarantee that aggregating improves any particular rule. Inputs exclude identity, type, unit, tags and call order. Earlier named non-noise history supplies duration cutpoints and equal-date unit profiles. All individual votes were checked against unitfirst a0f896b2e. Group membership and emitter labels have no independent verification here.

[Plan](id-unitbag-plan.md) · [Code](id_unitbag.py) · [Per-ID forecasts](id-unitbag-ids.csv) · [Dates and controls](id-unitbag-summary.csv) · [Omission ranges](id-unitbag.txt)

```sh
python3 -IB experiments/id_unitbag.py ../inputs experiments/id-unitfirst-queries.csv | diff - experiments/id-unitbag.txt
git diff --exit-code -- 'experiments/id-unitbag-*.csv'
```
