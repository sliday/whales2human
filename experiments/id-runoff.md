# Direct reranking improved one pair, with fewer hits on matched dates than all prior dates

T-2221 · @alitsvin with Codex · [Plan 177b153f6](id-runoff-plan.md) · [Code](id_runoff.py) · [Newton check](id_runoff_check.py) · [Decisions](id-runoff-decisions.csv) · [Subgroups](id-runoff-summary.csv) · [Replay](id-runoff-results.txt)

**Restricting pair training to shared dates failed its comparison.**
Among 132 enrolled queries the original first choice hit 73, the shared
date fit 88 and the all-prior fit 92. Every gain and loss came from
the same two candidates, 5560 and 5561. Fourteen of the 15 net gains
for shared dates came on February 1. This exploratory result concerns
review order on a reused panel.

## Where the answers changed

The two candidates come from the original #2218 ranking, including
15 enrolled queries where both were wrong and 12 new arrivals. No
label selects a rival. Score a forced choice at clip completion.
There are 44 chances to repair the first choice.

| All 144 queries | Preserved hits | Lost hits | Recovered | Enrolled errors | Switched on two wrong candidates | Switched on new arrival |
|---|---:|---:|---:|---:|---:|---:|
| Shared dates | 60 | 13 | 28 | 44 | 9/15 | 5/12 |
| All prior dates | 67 | 6 | 25 | 40 | 7/15 | 7/12 |

Shared support covered 139 queries. All five fallbacks were already
correct. On supported examples the original had 68 hits, shared
training 83 and all prior training 87. The last comparison favored
all prior dates after each test date omission. Omitting February 1
leaves 73, 74 and 78 hits respectively on all remaining queries.
Omissions affect evaluation only.

| Shared support by date | Queries | Original | Shared | All prior |
|---|---:|---:|---:|---:|
| Feb 1 | 29 | 0 | 14 | 14 |
| Feb 2 | 11 | 1 | 1 | 2 |
| Feb 3 | 46 | 28 | 27 | 29 |
| Feb 7 | 9 | 4 | 7 | 7 |
| Feb 17 | 16 | 8 | 6 | 7 |
| Feb 18 | 27 | 27 | 27 | 27 |
| Mar 2 | 1 | 0 | 1 | 1 |

Freeze the original .80 call mask and only 43 queries receive names.
Correct calls change from 32 to 31 or 34 respectively. All eight
new-name calls remain wrong. The larger gain occurs among original
abstentions, where forced hits change from 41 to 57 or 58. There is
no independent evidence that a replacement is safe to issue.

## Support and sensitivity

Of 139 supported queries 106 have a single common training date,
32 have two and one has three. All 44 repair opportunities involve
January 23 as a shared reference. It is the only one for 39 of them.
The 5560/5561 pair accounts for 88 queries and 40 original hits,
rising to 55 or 59. Other pairs supply no repair opportunities.

Give each query PCM component one unit across its clips. Total hits
become 57.57, 68.57 and 71.07 out of 108 units including new arrivals.
Excluding mixed-label components from direct training alone leaves
139 supported queries and 86 versus 87 total hits. The original leaders
remain frozen. Histories overlap and recordings recur. A shared date
can still contain different channels or contexts. Neither catalogue
labels nor these predictions establish a localized source.

## Replay

For each date and candidate pair fit weighted standardized binary
logistic regression on the earlier #2198 feature vectors. Equalize
name, date within name, PCM component within name and date, then clip
within cell, with total weight equal to training count. Thus changing
eligible dates also changes effective regularization. The independent
check reconstructs components and fits by explicit Newton steps for all
36 date, pair and sensitivity groups.

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [#2218 lists](https://github.com/alitsvin/whales2human/blob/e41d4ef3b6be9907feedd8596a596f01308e4bcc/experiments/id-shortlist-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_runoff.py ../inputs | cmp - experiments/id-runoff-results.txt
python3 -IB experiments/id_runoff_check.py ../inputs
git diff --exit-code -- 'experiments/id-runoff-*.csv'
```

[Post hoc masked trials and agreement checks](id-runoffmask.md)

## Sensitivity to shared recordings

[Removing non-isolated crops before both fits](id-callerblind.md)
left 75 enrolled queries on the original schedule. Reranking improved
45 to 52 correct choices. Omitting queries labelled 5560 reversed
the comparison to 34 versus 33. Only one natural newcomer query
survived isolation, and the agreement rule falsely accepted it.
The labels cannot independently confirm a human-assigned identity.
