# The paired recording still wins against nearby dates, less often than against distant dates

Post hoc after [#2225](id-ipilink.md) · [Plan d333f8b28](id-ipilink-calendar-plan.md) · [Code](id_ipilink_calendar.py) · [Rivals](id-ipilink-calendar-decisions.csv) · [Date gaps](id-ipilink-calendar-gaps.csv) · [Groups](id-ipilink-calendar-summary.csv) · [Replay](id-ipilink-calendar-results.txt)

For each of the same 68 early recordings, compare its actual partner
with one other later file in the same site, season and AMAR group.
The same-day IPI difference was smaller **53/68 times (77.9%) against
the closest other date**, versus 61/68 (89.7%) against the farthest.
The paired decline of 11.8 percentage points is consistent with a
calendar contribution. Slow drift, persistent encounters and other
shared conditions remain possible. This is a two-choice diagnostic.
Retrieval among all dates was harder.

| Other date | Min / median / max gap in days | Mean extra distance | Within 0.25 ms | Wins / ties / losses for true pair |
|---|---|---:|---:|---:|
| Closest | 1 / 8 / 108 | 0.401 ms | 25/68 | 53 / 0 / 15 |
| Farthest | 34 / 158 / 285 | 0.633 ms | 17/68 | 61 / 0 / 7 |

Calendar ties for two nearest queries received equal weights. There
were no ties in IPI differences. Only 51 distinct closest rivals and
16 distinct farthest rivals served 68 queries. Adjacent dates can share
an encounter. The descriptive comparison cannot establish identity.

| Subset | Queries | Wins vs closest | Wins vs farthest |
|---|---:|---:|---:|
| Closest gap one day | 12 | 9 | 11 |
| Two through seven days | 22 | 16 | 18 |
| At least eight days | 34 | 28 | 32 |
| One track ID | 9 | 8 | 9 |
| Multiple track IDs | 59 | 45 | 52 |

The track count is for the primary recording. It is neither the number
of concurrent animals nor a count of the sources in the wideband files.
The nine single-track cases cannot support a group comparison. Closest
rival credit was 79.6% giving equal weight to each group and 74.1–88.5%
after excluding each site or season. The advantage over a single rival
survived those checks. Half the nearest dates were eight or more days
away. Even a one-day separation greatly exceeds the bracket interval.

Use the [same pinned data and credits](id-ipilink.md#replay) and run
the main replay first. Summary entries for wins, ties, losses and
calendar ties are query fractions. Distance units in decisions are
0.0001 ms. The summary converts mean extra distance to milliseconds.

```sh
set -eo pipefail
python3 -IB experiments/id_ipilink_calendar.py ../inputs | cmp - experiments/id-ipilink-calendar-results.txt
git diff --exit-code -- 'experiments/id-ipilink-calendar-*.csv'
```
