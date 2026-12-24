# Disjoint review keeps its Remote gain under an audio-duration cap

This [planned addendum](id-audiocost-plan.md) to the
[peak-cost comparison](id-reviewtime.md) charges for the audio between
peaks as well. On Remote, disjoint review covers **52 episodes versus
45 by file and 47 globally**. March still fails the omission check.
Duration is a property of the selected audio. It excludes playback
speed, repeat listening, switching costs and time spent interpreting
a sequence.

## What the original alert quotas cost

Each cell gives the duration in seconds of the union of selected
intervals. Each alert spans its first through fourth filtered peak
inclusive with a 3 ms margin on both sides, the cut margin in
[#1472](id-bootstrap.md). Never merge across files or merged March
segments. The first column uses every alert. The other three use
the same count, 238 on Remote and 111 on March forward.

| Search | All | Disjoint | Local rank | Global rank |
|---|---:|---:|---:|---:|
| Remote | 96.164 | 70.595 | 55.503 | 56.605 |
| March | 44.192 | 28.767 | 29.081 | 27.585 |

## Reallocate the disjoint duration

For every prefix of the disjoint list take its union duration as
the budget. In descending score order, accept a complete interval
if the newly covered portion fits, continuing after a rejection.
Local quotas inherit the disjoint duration in each file or segment.
The global rule uses their sum. Credit every fully covered alert
at the end. Mean coverage gives equal weight to each disjoint prefix,
rather than each second. Choices can change between caps.

| Search and policy | Cap (s) | Used (s) | Alerts | Exact hits | Episodes | Mean episodes |
|---|---:|---:|---:|---:|---:|---:|
| Remote disjoint | 70.595 | 70.595 | 238 | 58 | 52 | 27.945 |
| Remote local | 70.595 | 69.194 | 310 | 98 | 45 | 23.273 |
| Remote global | 70.595 | 70.591 | 308 | 102 | 47 | 22.630 |
| March disjoint | 28.767 | 28.767 | 111 | 30 | 26 | 16.225 |
| March local | 28.767 | 28.013 | 123 | 28 | 24 | 14.793 |
| March global | 28.767 | 28.732 | 126 | 36 | 20 | 14.405 |

After each Remote group omission, disjoint review covers 3–7 more
episodes than local and 2–6 more than global. Its exact window count
is much lower. On March, omitting cluster 0 yields a tie with local
ranking. Without margins the endpoint episode counts are 52/45/46
on Remote and 26/24/19 on March, with the same pass/fail conclusions.
These are repeated sensitivity checks on selected recordings and
worksheet agreement. There is no independent caller attribution.

## Replay

Follow [#2202 inputs and credits](id-reviewtime.md#replay) for the
four prior CSVs. The [interval table](id-audiocost-intervals.csv)
stores p1–p4 as zero-based sample positions on 96 kHz analysis clocks.
The padded interval includes left and excludes right. The score-only
replay uses Python 3.11 standard library, verifies digests and checks
the original alert selection flags. An independent interval merging
implementation reproduced all 2,214 [curve rows](id-audiocost-curves.csv),
including the group omissions. The [summary](id-audiocost-results.txt)
also gives unpadded durations and mean counts.

```sh
python3 -IB experiments/id_audiocost.py ../inputs > ../audiocost.txt
cmp ../audiocost.txt experiments/id-audiocost-results.txt
git diff --exit-code -- experiments/id-audiocost-curves.csv
```

For raw reconstruction add the [#1508 inputs](id-transfer.md#replay-and-run-log)
and dependencies. Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1,
SoundFile 0.13.1 and xlrd 2.0.2. The [extractor](id_audiocost_raw.py)
replays #1480 on Remote and #1508 forward on the resampled first
channel of the March segments. All 661 alert keys, patterns, exact
target links and scores matched the saved tables.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_audiocost_raw.py ../inputs
git diff --exit-code -- experiments/id-audiocost-intervals.csv
```
