# None of ten label pairs repeats a shared type after both crop screens

[Plan](id-markatlas-plan.md) · [Pair coverage](id-markatlas-pairs.csv) · [Shared cells](id-markatlas-cells.csv) · [Inventory](id-markatlas-inventory.csv) · [Totals](id-markatlas-results.txt)

All figures are for the existing #2221 S07 mono feature panel, including all original type strings. The five labels are 5130, 5560, 5561, 5703 and 5727. [#1399](id-pulse.md) scored delay retrieval on held dates. #1414 and marktwins examined two adults. Callerblind removed known overlaps. This audit asks if **any** pair can support a new day with both labels on the same coda type after requiring unique marks as well.

| Cumulative requirement | Clips | Pairs sharing a day | Pairs sharing a type that day | Pairs repeating a shared type on another day |
|---|---:|---:|---:|---:|
| Original panel | 231 | 8 | 7 | 3 |
| No identical marked window shared across clips | 201 | 8 | 7 | 3 |
| Singleton among labelled crops under both PCM graphs | 126 | 8 | 6 | 1 |
| Exactly one optimal detection list | 93 | 8 | 5 | 0 |

Initially 5560/5561, 5560/5727 and 5561/5727 repeat 1+1+3. Only 5560/5561 survives component screening. Requiring unique detections reduces that pair to one date. Even 5703 and 5727, retaining 35 and 20 clips on three common dates, have no common type on those dates. The prespecified delay-versus-duration test cannot run. No acoustic scores were inspected.

## What is missing

The five remaining shared cells are below. Each lacks at least one further shared date. The last column identifies an example missing archive cell where the other label already has at least one eligible clip of the specified type. These are inventory gaps, not evidence that the missing recording exists.

| Labels | Type | Shared day in 2005 | Counts | One additional cell needed for a second date |
|---|---|---|---|---|
| 5130 / 5560 | 1+1+3 | Feb 1 | 1 / 2 | 5560 on Feb 2 |
| 5130 / 5561 | 1+1+3 | Feb 2 | 2 / 5 | 5561 on Feb 1 |
| 5560 / 5561 | 1+1+3 | Feb 3 | 1 / 3 | 5561 on Feb 17 |
| 5560 / 5703 | 7i | Jan 23 | 1 / 4 | 5560 on Feb 18 |
| 5561 / 5727 | 1+1+3 | Jan 23 | 1 / 11 | 5727 on Feb 3 |

The other five pairs require at least two additional shared day-type cells per pair. A minimally scoreable comparison could still consist of just one clip per label on a single test date. Multiple new dates with several clips per label and type are needed for robustness. For independent emitter validation, recover original continuous recording and time identifiers and verify sources independently of the pulse features. [#1011](s07-join-audit/README.md) documents the crop linkage limits. No overlap detected among labelled crops guarantees neither an independent recording nor correct source attribution.

## Replay

Python standard library with S01 under ../inputs/S01, #2141 edges and #2144 anchors in ../inputs, plus [markambiguity](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity-sets.csv). The script checks input hashes. All ten pairs are retained including zero cells.

```
python3 -IB experiments/id_markatlas.py ../inputs ../research-id-markambiguity/experiments/id-markambiguity-sets.csv | cmp - experiments/id-markatlas-results.txt
git diff --exit-code -- 'experiments/id-markatlas-*.csv'
```
