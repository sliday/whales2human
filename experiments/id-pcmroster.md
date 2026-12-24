# Minimum collision exclusions preserve every historical support class

[Plan](id-pcmroster-plan.md) · [Cells](id-pcmroster-cells.csv) · [Imbalances](id-pcmroster-imbalance.csv) · [History](id-pcmroster-history.csv) · [Queries](id-pcmroster-queries.csv) · [Checks](id-pcmroster-results.txt)

Across every one of the 8,192 distinct minimum 13-clip exclusions,
all 20 occupied label-by-day cells survive. For each of the 144
natural #2221 query slots, its own label retains its original
enrollment, two-date and robust two-date status. This reproduces
[markcoverage](../../research-id-markcoverage/experiments/id-markcoverage.md)
on the intact panel and checks every admissible reduced history.
One historical component can remove at most one date because none
crosses dates. The worst remaining date count varies for 5727 on
Feb 7, 17 and 18, always staying at or above two.

| Queries counted | Total | New | Enrolled | Two prior dates | Two after any one block loss |
|---|---:|---:|---:|---:|---:|
| Fixed original slots |144|12|132|104|77|
| Also omit excluded queries |132|10–12|120–122|96|69|

One exclusion falls on Jan 23 before testing. The others always
remove two queries on Feb 1, two on Feb 2 and eight on Feb 3.
All seven test dates and all five labels remain represented.

**5703 always depends on component 161.** On Feb 18 all 27 queries
have 22 earlier clips in 16 original blocks on two dates. Removing
161 leaves 21 clips in 15 blocks on Jan 23 and loses Jan 26.
The per-name composition can still change appreciably.

| Label | Total clips left | Queries left | Robust queries left |
|---|---:|---:|---:|
| 5130 |12–16|12–16|0|
| 5560 |73–84|52–62|37–45|
| 5561 |42–52|24–33|19–26|
| 5703 |49|27|0|
| 5727 |29–30|5–6|5–6|

Extremes in different rows need not coincide. Jointly the excess
of 5560 clips over 5561 ranges from 21 to 42 around the intact 32.
5561 can go from three more clips than 5703 to seven fewer.

## Method and replay

Reconstruct [minimum exclusions](id-pcmexclusive.md)
by increasing subset size until any complete tied assignment on the
remaining clips avoids exact cross-label sample collisions on #2144
clocks. Combine feasible local subsets without weighting by timing
multiplicity. Compute #2141 components **before** exclusions, keeping
all connections through withheld clips. Use strictly earlier dates
for history. Feasibility uses supplied labels retrospectively. These
ranges do not test model accuracy, attribution or independent animals.

Python 3.11 with NumPy 2.3.5. Input checksums are embedded for #2144,
markambiguity, #2141, #2221 and id-pooledlag-features.csv.

```sh
python -IB experiments/id_pcmroster.py \
  ../inputs/id-sharedmarks-anchors.csv \
  ../research-id-markambiguity/experiments/id-markambiguity-sets.csv \
  ../inputs/id-pcmfolds-edges.csv \
  ../research-id-runoff/experiments/id-runoff-decisions.csv \
  | cmp - experiments/id-pcmroster-results.txt
git diff --exit-code -- 'experiments/id-pcmroster-*.csv'
```
