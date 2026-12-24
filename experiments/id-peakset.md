# Exact joint peak selection recovered the same five double-row sets

T-2183 · @alitsvin with Codex · [Plan 9ce61fdcf](id-peakset-plan.md) · [Code](id_peakset.py) · [Decisions](id-peakset-decisions.csv) · [Dates and omissions](id-peakset-results.txt)

**No gain.** Every method recovered all seven marks on 17 of 67
intervals, including five of 35 doubles. Mean recovery in the quieter
row was 44.19% throughout. Neither the full-set counts nor the
quieter-row rates improved after any date omission. All gates
exceeded the planned 10% proposal error limit.

| Choice | Nonempty / 67 | Mark hits / 469 | Louder row | S04 correct / issued | Remote correct / issued |
|---|---:|---:|---:|---:|---:|
| Past penalty, 14 candidates |65|304|71.90%|4/28|3/23|
| Log height, 14 |65|304|71.90%|4/28|3/23|
| Future penalty, 14 |65|304|71.90%|4/28|3/23|
| Exact log height, all maxima |67|316|71.90%|4/28|3/23|
| Greedy height |67|318|73.81%|4/29|3/23|

Each gate split two of the 31 single rows under every rule. A
correct proposal requires seven matched peaks and the exact two-row
partition. These error counts concern a specific reference selection.
Extra peaks may be real sounds. Quieter and louder refer to median
demeaned raw RMS of reference cuts in each pair, measured after scoring.

## Is the objective different enough?

Reuse the 67 bounded intervals from
[#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175),
including knowledge of seven target marks and approximate endpoints.
Start from all local maxima of the absolute 3–20 kHz filtered waveform.
For bounded rules take the 14 strongest separated by >88 samples.
All methods require final separation >441 samples. Choose seven
jointly to maximize summed log height. For the past penalty, add
log of peak height divided by the greater of itself and the strongest
absolute sample 89–441 samples earlier. Reverse time for the future
penalty. Use the same frozen #2167 gates on raw cuts and #2175
matching within 88 samples. Two bounded cases on Jan 23 lacked any
feasible seven, earning zero hits.

[Diagnostic plan ddbc46fa6](id-peakset-control-plan.md) · [Code](id_peakset_control.py) · [Ranks](id-peakset-control.csv) · [Counts](id-peakset-control.txt).
The past penalty affected 323/938 candidates but just two of 455
selected peaks. It changed no selected set relative to bounded log
height. Reversing the penalty changed one set. Exact optimization over
all maxima differed from greedy in just one interval. Direct enumeration
verified every bounded optimum. Reversing time preserved every
unrestricted log-height optimal value.

## Coverage limits

[Per-component ceilings](id-peakset-coverage.csv). The following
counts use the correct answer to check feasibility. They were known
from an earlier local audit before scoring. Each candidate pool uses
height order with its own initial separation. Each cell gives the
number of feasible sets among 67 cases and among 35 doubles.

| Initial separation | 7 peaks | 10 | 14 | 21 | 35 |
|---|---:|---:|---:|---:|---:|
| >441 |17 / 5|30 / 12|30 / 12|32 / 13|32 / 13|
| >88 |11 / 3|26 / 10|38 / 17|46 / 20|61 / 31|
| None |0 / 0|4 / 3|8 / 4|16 / 6|25 / 11|

In the 14-candidate pool, the first fully matching set appeared in
the top 1, 3, 10 and 100 past-penalized solutions on 17, 21, 28 and
37 cases respectively. For doubles the counts were 5, 7, 11 and 16.
Among 17 feasible doubles the median first correct rank was five,
maximum 110. This diagnostic assumes a perfect chooser. Only the
first proposal was actually tested downstream. No conclusion follows
about detection with unknown counts, individual identity or source.

## Replay

Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1. Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and
DSWP [S07](../SOURCES.md#s07-wham-clips). Use pinned
[#2175 script and decisions](https://github.com/alitsvin/whales2human/tree/9ed763a6e2335ceb5fbc5f98d492003c69e3ca56/experiments),
[#2172 files](https://github.com/alitsvin/whales2human/tree/9fc34e28d83dadafe42cc740570a792a81a4836a/experiments),
[#2167 table](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments)
and [#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv).

```sh
set -eo pipefail
anchors=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
ref=../research-id-partitionrisk/experiments/id-partitionrisk-decisions.csv
mono=../research-id-riskmono/experiments
seven=../research-id-sevensearch/experiments
python3 -IB experiments/id_peakset.py ../inputs "$ref" "$anchors" "$mono" "$seven" | cmp - experiments/id-peakset-results.txt
python3 -IB experiments/id_peakset_control.py ../inputs "$ref" "$anchors" "$mono" "$seven" | cmp - experiments/id-peakset-control.txt
git diff --exit-code -- 'experiments/id-peakset-*.csv'
```
