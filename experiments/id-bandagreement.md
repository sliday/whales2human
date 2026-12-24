# Agreement across two frequency bands still splits single rows

[Plan 3b50977e3](id-bandagreement-plan.md) · [Code](id_bandagreement.py) · [Decisions](id-bandagreement-decisions.csv) · [Matched comparisons](id-bandagreement-comparisons.csv)

**Negative result.** Keeping only the partitions reproduced by both
frequency bands split 20 of 97 Remote single rows. At the same 169
proposals, the frozen confidence ranking split four. It also recovered
16 more exact doubles. S04 and both S07 rankings gave the same direction.
The primary support screen also failed on S04 (two date groups) and S07
(18 proposals). The two S07 rows below reuse the same 67 windows.

| Panel and training | Single / double / 3+ available | Calls | False single | Exact double | Double abstentions | Wrong double | Calls on 3+ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote, S04 |97 / 281 / 13|169|20 / 4|138 / 154|135 / 119|8 / 8|3 / 3|
| S04, Remote |60 / 83 / 3|54|9 / 1|45 / 53|38 / 30|0 / 0|0 / 0|
| S07, Remote |31 / 35 / 1|18|6 / 1|12 / 16|23 / 19|0 / 0|0 / 1|
| S07, S04 |same|18|6 / 2|12 / 15|23 / 20|0 / 0|0 / 1|

Paired entries give **band agreement / confidence**. Ranking by level
alone while keeping the same full-spectrum answers gave 15, 8 and 5
false splits on Remote, S04 and S07 with 130, 40 and 11 exact doubles.
Matching confidence quotas separately for windows where level and
spectrum did or did not agree gave 8, 4, 3 and 2 false splits and 147,
48, 15 and 16 exact doubles in table order. Further matching within
file (S07 date) gave 10, 6, 5 and 5 false splits and 143, 47, 13 and
13 exact doubles. Level is one contributor to the frozen confidence
score. The controls cannot remove all shared recording effects.

## Concentration and the secondary veto

Matching confidence within date groups alone produced 8, 1, 6 and 4
false splits and 147, 53, 11 and 14 exact doubles. Thus S07 Remote
training lost one exact double to bands under this allocation, without
a reduction in false splits from using bands. Dropping one group at a
time and rematching globally gave these ranges for **extra false
splits / lost exact doubles** under the band rule.

| Panel and training | Date or proxy omissions | File or S07 component omissions |
|---|---:|---:|
| Remote, S04 |9–17 / 8–18|9–17 / 8–18|
| S04, Remote |0–8 / 0–8|4–8 / 4–8|
| S07, Remote |3–5 / 2–4|4–5 / 3–4|
| S07, S04 |2–5 / 2–4|3–5 / 2–4|

Among already-issued proposals, agreement retained 128/221, 38/60,
8/18 and 11/26. It kept 5, 1, 0 and 0 false singles versus confidence's
2, 0, 1 and 0 at equal counts. On S07, the eight and eleven retained
were all exact, losing eight and twelve correct proposals respectively.
The one apparent gain disappears with same-date quotas.

## Scope and replay

Reuse the unclipped selections of [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
and [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172).
Restore each seven-mark window in time order for inspection. Enumerate
all 63 partitions up to swapping sides by maximizing between-group
variation. Require the unique full-spectrum split to recur in 3–11.4
and 11.6–20 kHz after separate mean removal and normalization within
each mark and band. No ties or zero norms. Direct centroid residuals
reproduced every saved mask. Labels and order never score partitions.
The script checks full-spectrum scores, level scores, agreement and
worksheet recovery against the pinned decisions. No training. The
CSV includes 67 S07 components twice for the two rankings. In S07
`file` denotes the shared PCM component. Each subset rematches its
own budget. All equal-budget comparisons require the test batch.

Date groups include filename proxies on Remote. The same recordings,
gain variation, broadband impulses and annotation choices affect both
bands. These repeatedly analyzed panels measure worksheet agreement
conditional on mark selection. A split need not correspond to separate
animals.

Use the original S04, Remote and S07 files from the linked experiments
with the repository SHA-256 manifests. Tested with Python 3, NumPy
2.3.5, xlrd 2.0.2 and SoundFile 0.13.1. Only CSVs are fetched below.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/2171-id-sharedmarks-anchors.csv"
curl -fsSL "$base/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv" -o "$tmp/2173-id-partitionrisk-decisions.csv"
for kind in support decisions; do
  curl -fsSL "$base/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments/id-riskmono-$kind.csv" -o "$tmp/2173-id-riskmono-$kind.csv"
done
python3 -IB experiments/id_bandagreement.py ../inputs "$tmp"
git diff --exit-code -- experiments/id-bandagreement-*.csv
```
