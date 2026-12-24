# Qualifying the two sides independently left 14 false links in 36 missing-partner queries

T-2227 · @alitsvin with Codex · [Plan 1480dd8fc](id-ipiprospect-plan.md) · [Code](id_ipiprospect.py) · [Independent check](id_ipiprospect_check.py) · [Decisions](id-ipiprospect-decisions.csv) · [Groups and omissions](id-ipiprospect-summary.csv) · [Replay](id-ipiprospect-results.txt)

**A single match within 0.25 ms had only 57.5% precision.** On the
same 107 queries, filtering references by quality on both sides gave
27 correct singleton links. Admitting references on their own quality
alone left 23. The number of singleton decisions stayed at 40, but
14 decisions changed. False links on missing-partner queries rose
from 11 to 14.

## What changes from the earlier test

[#2225](https://github.com/DenisSergeevitch/whales2human/pull/2225)
required two qualified measurements, looked from early to late and
allowed other dates in the future. Here query each qualifying late
file against the early files already recorded by the same AMAR at the
same site and season. Rank only by absolute inter-pulse interval (IPI)
difference. The target is its designated earlier recording. The same
animal could occur on other days and a single day could contain
several animals.

Exclude 20 DEV station-days from @rskvazh's [#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222).
Of 229 remaining, 107 have a late joint score at least 4.5. Their own
earlier file meets 4.5 in 71 cases. Of 36 missing that reference,
three have no eligible candidates and 33 still have other dates.
All start timestamps match published offsets. An independent check
gets identical pools using calendar dates.

## Link and abstention counts

| Rule | Correct | Wrong with partner | Issued missing | Withheld |
|---|---:|---:|---:|---:|
| Nearest IPI, fractional ties | 44.5 | 26.5 | 33 | 3 |
| Uniform candidate expectation | 16.86 | 54.14 | 33 | 3 |
| Most recent | 71 | 0 | 33 | 3 |
| Same UTC date only | 71 | 0 | 0 | 36 |
| Singleton within radius | 23 | 3 | 14 | 67 |
| Time at 40 calls | 38 | 0 | 2 | 67 |
| Random at 40 calls | 6.82 | 19.37 | 13.81 | 67 |
| Unique nearest within radius | 42 | 22 | 26 | 17 |
| Time at 90 calls | 71 | 0 | 19 | 17 |
| Random at 90 calls | 14.50 | 47.77 | 27.73 | 17 |

Same-date success is built into this sampling scheme. The target
brackets the same selected primary file and the table samples one
primary per station-day. These temporal controls expose that shortcut.
For equal workload, select the shortest elapsed gaps to the most
recent candidate or average over random nonempty queries and random
candidates within each site, AMAR and season. Rematch each summary
subset. These controls need whole batches. No time feature enters
the acoustic score. Reported values use 0.0001 ms units internally.

Singleton coverage was 23/71 (32.4%), with 14/36 false links (38.9%).
The precision and false-link criteria both failed. With three or more
candidates, singleton calls gave 12 correct, three wrong and ten issued
missing in 88 queries (60 present, 28 missing). All three criteria
failed there. Removing each site or season left missing-partner error
rates of 27.8–45.0%. Excluding BLIND_PEEKED and rebuilding pools gave
20 correct, three wrong and 12 false links among 35 missing.

## Reference selection changes the available rivals

Requiring both sides of each reference to qualify is a retrospective
control. Comparing it with independent eligibility on the same query
set isolates the reference filter. Changing direction, chronology and
eligibility together would conflate those effects. Independent filtering
adds 261 candidate comparisons and 53 cross-day collisions in radius,
bringing totals to 826 comparisons and 177 collisions. Unique nearest
links change on 13 queries, from 44 correct, 19 wrong with partner and
20 issued missing to 42, 22 and 26 respectively. Both views reuse
files and selected encounter days. This is a retrospective audit
of file linkage without independently measured biological identity.

## Replay

Credit UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and @rskvazh for extraction. Use only the [pinned table](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon-wideband-ipi-days.csv)
saved as ../inputs/adeon-wideband-ipi-days.csv. Python 3.11 standard
library. The decisions table holds full-panel matching weights.
The summary rematches for every subset.

```sh
set -eo pipefail
python3 -IB experiments/id_ipiprospect.py ../inputs | cmp - experiments/id-ipiprospect-results.txt
python3 -IB experiments/id_ipiprospect_check.py ../inputs
git diff --exit-code -- 'experiments/id-ipiprospect-*.csv'
```
