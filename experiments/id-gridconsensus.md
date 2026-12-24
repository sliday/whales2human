# Agreement across two grids loses worksheet matches at the same volume

[Plan 7809d111f](id-gridconsensus-plan.md) · [Frozen choices 500b87c4d](id-gridconsensus-frozen.csv)
· [File counts](id-gridconsensus-files.csv) · [Days and omissions](id-gridconsensus-summary.csv).

**The prediction failed against both height controls in both panels.**
At the same pick count in each file, retaining the strongest original
peaks matched 246 more Remote and 149 more S04 worksheet entries than
retaining exact sample agreement between one-second grids offset by
0.5 s. Using the shifted grid as the starting point gave height
advantages of 303 and 138 matches.

## An agreement rate depends on what is counted

[#2268](https://github.com/DenisSergeevitch/whales2human/pull/2268)
started from marks with 1–12 entries on both grids. Almost every mark
recovered twice used the identical sample. Here start with selected
peaks, including those in unmarked and dense intervals. A stable peak
can recur regardless of worksheet coverage. A peak without a matching
entry may be a genuine sound. This test measures correspondence to
the worksheet, without inferring click source or identity.

| Panel | Selection | Picks | Matched | Matched / picks | Matched / marks |
|---|---|---:|---:|---:|---:|
| Remote | Original |14,591|4,768|32.68%|82.32%|
| | Shifted |14,768|4,841|32.78%|83.58%|
| | Both grids |11,443|4,490|39.24%|77.52%|
| | Original height |11,443|4,736|41.39%|81.77%|
| | Shifted height |11,443|4,793|41.89%|82.75%|
| S04 | Original |13,289|3,519|26.48%|79.92%|
| | Shifted |13,207|3,508|26.56%|79.67%|
| | Both grids |9,819|3,366|34.28%|76.45%|
| | Original height |9,819|3,515|35.80%|79.83%|
| | Shifted height |9,819|3,504|35.69%|79.58%|

Agreement raised matched fraction versus each full grid while losing
278 and 351 Remote matches and 153 and 142 S04 matches respectively.
The matched-volume original height rule lost only 32 Remote and four
S04 matches from its full selection. The shifted height rule lost
48 and four. All methods use a 2 ms inclusive one-to-one assignment
on each file's common interval, including across grid boundaries.
The quotas require whole-file access.

## Scope and robustness

All 33 Remote and 27 S04 files contribute positive quotas. Requiring
20 ms real filtering margins on both grids leaves 3,639 s with
5,792 of 5,820 Remote entries and 3,678.5 s with 4,403 of 4,421 S04
entries. The [pre-label stage](id-gridconsensus-frozen.txt) includes
every valid second before intersecting sample domains. Each provided
13 peaks for the rank-gap rule. The two sample columns list selected
positions in descending filtered amplitude order. The first quota
entries are the height controls, and intersection gives agreement.

Equal file means of matched fraction for agreement, original height
and shifted height are 36.57%, 38.82%, 39.83% on Remote and 35.88%,
38.76%, 37.13% on S04. Dropping each of 23 Remote date groups leaves
agreement behind original height by 208–246 matches and shifted height
by 216–303. Dropping either S04 date leaves deficits of 61–88 and
29–109 respectively. Filename proxies can split or combine dates.
Both grids reuse audio and the files recur in previous work. This
is a sensitivity comparison on existing recordings.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Use the pinned audio and
worksheets under ../inputs. Python 3.11, NumPy 2.3.5, SciPy 1.17.1,
SoundFile 0.13.1 and xlrd 2.0.2. The first stage uses audio alone.
The second checks the frozen digest before reading worksheet times.
A separate sparse bipartite maximum matching check reproduces all
per-file counts and verifies the date summaries.

```sh
set -eo pipefail
python3 -IB experiments/id_gridconsensus_freeze.py ../inputs | cmp - experiments/id-gridconsensus-frozen.txt
python3 -IB experiments/id_gridconsensus.py ../inputs | cmp - experiments/id-gridconsensus-results.txt
python3 -IB experiments/id_gridconsensus_check.py ../inputs
git diff --exit-code -- 'experiments/id-gridconsensus-*.csv'
```
