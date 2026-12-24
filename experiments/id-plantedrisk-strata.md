# The small screening advantage came from quiet hosts

Post hoc after [#2231](id-plantedrisk.md) · [Plan ec11f93a2](id-plantedrisk-strata-plan.md) · [Code](id_plantedrisk_strata.py) · [Trains](id-plantedrisk-strata-decisions.csv) · [Subgroups](id-plantedrisk-strata-summary.csv) · [Replay](id-plantedrisk-strata-results.txt)

**Matching the recorder and background composition narrowed the gap.**
At 80% retention in each recorder and host-kind cell, disagreement
left 5.8 large sound errors versus 6.8 by click count and 6.4 in
expectation at random. The unrestricted comparison was 5 versus 7
and 6.4. Within busy hosts, disagreement retained all three large
errors and click count retained two.

| Cell | Trains | Dates | Hosts | Sources | Large sound errors | Kept by gap | Kept by count |
|---|---:|---:|---:|---:|---:|---:|---:|
| BLE3 busy | 38 | 12 | 26 | 37 | 2 | 2 | 1 |
| BLE3 quiet | 16 | 9 | 12 | 16 | 1 | 0 | 1 |
| BLE4 busy | 21 | 10 | 20 | 20 | 1 | 1 | 1 |
| BLE4 quiet | 48 | 23 | 34 | 46 | 3 | 2 | 3 |
| SAV4 busy | 1 | 1 | 1 | 1 | 0 | 0 | 0 |
| SAV4 quiet | 1 | 1 | 1 | 1 | 1 | 0.8 | 0.8 |

Fractional entries reflect boundary weights. No ordering is possible
in either SAV4 cell. Both ranked methods discarded the single-pulse
detection. At total weight 100 the gap ranking retained 94.2 accurate
sound estimates and 93.2 accurate axis estimates, versus 93.2 and
92.2 by click count.

Omitting BLE4 tied both methods at 2.8 sound errors. Dropping either
July 6, 2019 or July 31, 2020 and recomputing budgets left 5.8 under
each method versus 5.6 expected at random. The earlier conclusion of
a consistent advantage under date omissions depends on unrestricted
allocation. These are the same eight large simulated sound errors.
This analysis cannot establish a dependable quality screen on new data.

Use the [main dependencies and source credits](id-plantedrisk.md#replay).
The check verifies 94 stratified totals independently of the ranking
implementation.

```sh
set -eo pipefail
python3 -IB experiments/id_plantedrisk_strata.py ../inputs/pr1857 | cmp - experiments/id-plantedrisk-strata-results.txt
python3 -IB experiments/id_plantedrisk_check.py ../inputs/pr1857
git diff --exit-code -- 'experiments/id-plantedrisk-strata-*.csv'
```
