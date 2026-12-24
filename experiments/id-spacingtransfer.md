# A planted cutoff improved agreement between recorders but left missing-link errors

T-2235 · @alitsvin with Codex · [Plan 3ea434536](id-spacingtransfer-plan.md) · [Code](id_spacingtransfer.py) · [Checks](id_spacingtransfer_check.py) · [Queries](id-spacingtransfer-decisions.csv) · [Subgroups](id-spacingtransfer-summary.csv) · [Replay](id-spacingtransfer-results.txt)

**Real measurements agreed more closely after screening, without a
consistent advantage against unlinked calls.** With the linked
candidate unavailable, 11/34 retained queries issued an unlinked row.
At identical query volume, preferring more clicks also gave 11 and
random retention expected 10.31. On the 37 primary competitive probes,
all 14 errors after masking survived the screen.

## Transferring a frozen rule

Take 0.0530 ms, the largest disagreement retained at 100/125 simulated
trains in [#2231](https://github.com/DenisSergeevitch/whales2human/pull/2231).
Keep queries with published consensus spacing and a program difference
at most this large on BLE3 alone. Leave every BLE4 candidate intact
in the paired recording. Use [#2226](https://github.com/DenisSergeevitch/whales2human/pull/2226)
automatic links and its fixed rule issuing only a single candidate
within 0.15 ms. Check every original call, masked call and nearest
credit before applying the screen.

Of 408 distinct BLE3 queries, 296 lack spacing. The screen retains
87/112 measured queries (77.7%), including 39/47 with competition,
8/9 with only their linked candidate, 34/45 without a measured linked
candidate despite alternatives and 6/11 with no candidate.

## Agreement and workload

Of 57 both-measured edges, 51 agree within 0.15 ms. The retained
edges have 44/47 tight matches. Every original edge agrees within
0.30 ms. One query has two measured edges. Count each query once,
dividing credit across its measured links. Controls match retained
query count within each panel and date, splitting click-count ties.

| Paired queries | Retained | Tight credit | Mean absolute difference, ms | Nearest credit | Linked calls | Unlinked calls |
|---|---:|---:|---:|---:|---:|---:|
| Original | 56 | 50.5 | 0.063 | 36 | 17 | 1 |
| Gap | 47 | 44 | 0.054 | 30 | 14 | 1 |
| Click count | 47 | 41.5 | 0.067 | 29 | 12 | 1 |
| Random expectation | 47 | 42.17 | 0.064 | 30.30 | 14.28 | 0.83 |

Gap retained more tight credit after each date omission. However,
on all 112 measured queries the original 17 linked and 15 unlinked
calls fell to 14 and 12. Match the 26 issued calls among the original
32 by date. Click count also gives 14 and 12, random selection expects
14.33 and 11.67. The joint criterion failed.

Among the 37 one-to-one queries with competition, gap kept 33.
Nearest credit went from 19 to 17 and linked calls from eight to six.
Removing every direct partner still resulted in 14 unlinked calls
versus 13 for click count and 12.87 expected at random on 33 queries.

## Reused backgrounds

Nineteen real files also hosted agreed synthetic examples. Excluding
either-side overlaps leaves 89 measured queries. Of 42 paired queries
the screen kept 35 with tight credit 32, versus 31 and 30.69 expected
for the controls. Among 37 naturally missing queries with alternatives,
gap kept 28 and made eight unlinked calls, versus seven and 8.11.
The two recorders sampled a single encounter. Repeated tracks and
daily omissions cannot establish generalization. Automatic links
cannot verify source identity. Agreement between recorders can also
reflect common bias or geometry.

## Replay

Credit @yesetsissenov for [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857)
and UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90)
for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Save [spacing.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-spacing/spacing.csv),
[pairs.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-spacing/pairs.csv),
[#2226 queries](https://github.com/alitsvin/whales2human/blob/dc4b09a1f9d041441bebde5e1e3ae9256f4d7ddb/experiments/id-echoretrieve-decisions.csv)
and [#2231 decisions](https://github.com/alitsvin/whales2human/blob/257fe156719df5cd6c32ac1c8ec0de419f045937/experiments/id-plantedrisk-decisions.csv)
in ../inputs/transfer under their original names. Python 3.11 standard
library. Summary mode query matches retained rows, issued and masked
match existing calls. Absolute differences are summed in mad and
averaged in mean_abs_ms for fully paired sets.

```sh
set -eo pipefail
python3 -IB experiments/id_spacingtransfer.py ../inputs/transfer | cmp - experiments/id-spacingtransfer-results.txt
python3 -IB experiments/id_spacingtransfer_check.py ../inputs/transfer
git diff --exit-code -- 'experiments/id-spacingtransfer-*.csv'
```
