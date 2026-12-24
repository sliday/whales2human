# Disjoint alerts retain a smaller Remote gain when repeated peaks are free

Under the [planned peak budget](id-reviewtime-plan.md), disjoint
selection covers 52 Remote episodes against 47 by file and 48 by
global score. Its earlier gain of 16 episodes at equal alert counts
falls to **five and four**. The stricter Remote comparison still
passes. March S07 again fails the segment comparison after one
cluster omission. Unique peaks are a hypothetical cost unit. Human
review time and the cost of checking relationships remain unknown.

## Original alert budgets

Each cell gives unique filtered peaks / recovered episodes. The full
lists contain 426 Remote alerts and 235 March forward alerts. Selected
lists contain 238 and 111 respectively. These counts give no credit
for other alerts using the same peaks.

| Search | Full list | Disjoint | By file or segment | Global ranking |
|---|---:|---:|---:|---:|
| Remote | 1,168 / 56 | 952 / 52 | 693 / 36 | 689 / 36 |
| March | 563 / 26 | 444 / 26 | 407 / 25 | 319 / 19 |

## Equal peak caps

For each cap 4k up to four times the original disjoint count, compare
the first k disjoint alerts against the full descending score order.
For local ranking restrict each file to four times its count in that
disjoint prefix. This allocation inherits the disjoint ordering.
For global ranking use a single cap. Skip unaffordable alerts and
continue down the order. Reused peaks have zero incremental cost.
Finally credit every alert whose four peaks were inspected. A free
alert consumes no new peaks, even when it was originally skipped.

| Search and policy | Cap | Spent | Alerts (free) | Exact hits | Episodes | Mean episodes over caps |
|---|---:|---:|---:|---:|---:|---:|
| Remote disjoint | 952 | 952 | 259 (21) | 66 | 52 | 27.945 |
| Remote local | 952 | 945 | 344 (38) | 107 | 47 | 24.399 |
| Remote global | 952 | 952 | 350 (41) | 112 | 48 | 24.366 |
| March disjoint | 444 | 444 | 145 (34) | 34 | 26 | 16.225 |
| March local | 444 | 441 | 154 (24) | 34 | 25 | 15.009 |
| March global | 444 | 444 | 184 (36) | 42 | 21 | 15.279 |

Equal caps need not imply equal spend. Seven local Remote slots and
three local March slots remained unusable. More exact windows can
cover fewer distinct episodes because repeated hits count only once
per worksheet episode. The local and global controls rank alerts by
score. This does not establish optimality against other budget rules.

Across 238 Remote caps, disjoint review beats local ranking 215 times
and global ranking 213 times, tying otherwise. Leaving out each group
at its surviving cap gives +2 to +5 episodes over local and +1 to +4
over global. On 111 March caps, disjoint beats local 94 times and ties
17 times. It beats global 44 times, ties 48 and loses 19. Without
cluster 0 the endpoint is 12 versus 12 locally and 10 globally.
These cumulative caps are dependent. March uses selected crops from
one day. Neither worksheet row pairs nor these episode counts verify
animal identity.

## Counting audio duration

A [follow-up using the union of audio intervals](id-audiocost.md)
confirmed the direction on Remote. At a 70.595 second limit, disjoint
selection covered 52 episodes against 45 by file and 47 globally.
On March the segment advantage again disappeared without cluster 0.
Neither budget measures the time a human spends reviewing proposals.

## Replay

Credit Project CETI, DSWP and University of Haifa annotators shared
by Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) and
[S62R](../SOURCES.md#s62r-remote-codas), DSWP and Paradise et al.
[S07](../SOURCES.md#s07-wham-clips), and Assayag et al.
[S19A](../SOURCES.md#s19a-retagged-deployment). Put both alerts
and targets CSVs from [#2199](https://github.com/alitsvin/whales2human/tree/1b5d65977d309f5b90fb8bb4fd9ffbb0d5edc21c/experiments)
(id-alertruns) and [#2201](https://github.com/alitsvin/whales2human/tree/f8f7cbea4b7cff7bbd6ceabf62d7f0269a593327/experiments)
(id-runtransfer) in ../inputs. Use Python 3.11 standard library.
The [script](id_reviewtime.py) checks SHA-256, reconstructs all
original selections and links exact target indices to gap3 episodes.
Peaks are keyed by file and filtered index within one search. The
[curves](id-reviewtime-curves.csv) use omit=all for the complete
panel and name the excluded group otherwise. A separate bit-mask
implementation checked all 1,107 rows against the source tables.

```sh
python3 -IB experiments/id_reviewtime.py ../inputs > ../reviewtime.txt
cmp ../reviewtime.txt experiments/id-reviewtime-results.txt
git diff --exit-code -- experiments/id-reviewtime-curves.csv
```
