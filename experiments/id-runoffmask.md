# Pair agreement missed 13 hidden issues, the same count as both controls

Post hoc after the [natural analysis](id-runoff.md) · [Plan 19455d299](id-runoffmask-plan.md) · [Code](id_runoffmask.py) · [Checks](id_runoffmask_check.py) · [Decisions](id-runoffmask-decisions.csv) · [Subgroups](id-runoffmask-summary.csv) · [Replay](id-runoffmask-results.txt)

**Agreement barely screened missing names.** Requiring the direct
all-prior classifier to confirm the historical winner removed only
one of 14 hidden errors. At equal workload the original score and
margin removed just as many. All three kept ten hidden errors on
February 3 alone. One extra enrolled hit for agreement came on that
date and vanished when excluding 5560/5561.

## Reused chronological trials

On 305 masked trials remove every earlier component containing the
hidden name before fitting the verifier or direct classifier. Keep
the original first two candidates for the second fit. Rank without
the test labels. The 161 enrolled, 132 hidden and 12 naturally absent
trials repeat the same natural clips under different masks.

| Masked rule | Hits | Wrong enrolled | Hidden issues | Natural issues | Withheld |
|---|---:|---:|---:|---:|---:|
| Forced original | 112 | 49 | 132 | 12 | 0 |
| Forced direct | 124 | 37 | 132 | 12 | 0 |
| Original .80 | 38 | 2 | 14 | 6 | 245 |
| Replace at .80 | 40 | 0 | 14 | 6 | 245 |
| Require agreement | 38 | 0 | 13 | 3 | 251 |
| Matched score | 37 | 1 | 13 | 3 | 251 |
| Matched gap | 37 | 1 | 13 | 3 | 251 |

Forced replacement gained 21, lost nine and changed 41 wrong names
to other wrong names. Outside the 5560/5561 pair it gained eight and
lost two on 106 enrolled trials, including three gains on 5130/5560.
The forced net gain spans February 2 (+2), 3 (+1), 7 (+5) and 17 (+4).
Keeping the original .80 call mask gained two hits and switched four
wrong names. Neither replacement rule can remove an absent-name issue.

| Natural rule | Hits | Wrong enrolled | Natural issues | Withheld |
|---|---:|---:|---:|---:|
| Original .80 | 32 | 3 | 8 | 101 |
| Replace at .80 | 34 | 1 | 8 | 101 |
| Require agreement | 31 | 0 | 3 | 110 |
| Matched score | 31 | 0 | 3 | 110 |
| Matched gap | 30 | 2 | 2 | 110 |

All naturally absent queries share one name and date. Matched controls
select among original .80 calls within each date and mask. No cutoff
ties occurred. Pair and date summaries subset the original choices
without rematching. The comparison needs whole batches. These repeated
observations cannot establish transfer or identify a source.

## Replay

Use the [main dependencies and source credits](id-runoff.md#replay).
Additionally save [#2215 witnesses](https://github.com/alitsvin/whales2human/blob/a3c25f5d521f5e34dd14b06fddde851e611c240d/experiments/id-frontier-witnesses.csv)
under ../inputs. Reproduce the main tables first. The check independently
refits all binary classifiers via Newton steps and verifies matched
selections. The original winners, scores and gaps match #2215.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_runoffmask.py ../inputs | cmp - experiments/id-runoffmask-results.txt
python3 -IB experiments/id_runoffmask_check.py ../inputs
git diff --exit-code -- 'experiments/id-runoffmask-*.csv'
```
