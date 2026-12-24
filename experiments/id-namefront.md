# Earlier frontiers retained five correct pairs in two confidence patterns

Post hoc [plan](id-namefront-plan.md) · [Code](id_namefront.py) · [Decisions](id-namefront-decisions.csv) · [Summary](id-namefront-summary.csv)

**The [hindsight ceiling](id-nameambiguity.md) did not transfer
in full.** With only earlier outcomes, five of the eight retrospectively
safe successes were retained. Two had no earlier query dates. Of the
six later eligible successes, one was lost. None of the 31 wrong
deletion winners or five wrong intact winners passed. This is a
low-coverage replay after seeing the examples.

| Cases | Trials | Earlier frontier right / false / refused | Fixed radius right / false / refused |
|---|---:|---:|---:|
| Intact |20|5 / 0 / 15|10 / 2 / 8|
| First removed |20|0 / 0 / 20|0 / 3 / 17|
| Second removed |20|0 / 0 / 20|0 / 4 / 16|
| Both removed |20|0 / 0 / 20|0 / 0 / 20|
| Intact after first date |18|5 / 0 / 13|8 / 2 / 8|
| Single removals after first date |36|0 / 0 / 36|0 / 5 / 31|
| Both removed after first date |18|0 / 0 / 18|0 / 0 / 18|

Use all earlier correct intact winners with no earlier incorrect
winner at least as favorable on all three axes. Accept only current
unique winners at least as favorable as one such vector. Favor
lower total distance, higher gap and lower worst residual. A tied
minimum always abstains. Compare the #2173 rule of at most 4.41
samples per residual without retrying another assignment.

## Dependence and support

| February date | Earlier query seconds | Intact successes retained / hindsight-safe | Unique winners over all masks | Winners with triple seen on an earlier date |
|---|---:|---:|---:|---:|
|2|0|0 / 2|6|0|
|3|2|4 / 5|26|0|
|7|16|1 / 1|10|1|
|17|19|0 / 0|4|0|

Of 46 unique winners 45 had a triple unseen on an earlier date,
including same-day repeats. There were 34 distinct triples and
38 distinct unordered lag plus gallery inputs. No lag pair recurred
across dates. Purging previous seconds sharing either lag pair or
any unique triple across masks left all decisions unchanged.
This diagnostic consults all masks of the test input, unlike the
primary rule.

Four successes on February 3 shared lags 148 and 150 and the
same (cost, gap, worst) triple (1, 4, 1). The February 7 success
had a new lag pair but reused (1, 2, 1). Restricting to seconds
with no earlier match keeps 4 / 19 intact. Retrospectively dropping
all repeated lag pairs, even within date, keeps 1 / 14. Dropping
all seconds sharing either lags or any winner triple with another
second leaves **zero accepted out of 12** intact cases. Excluding
those repeats from training as well still yields zero. These
filters concern numerical duplicates, without implying identical
audio. This small, repeatedly examined sample with known grouping
cannot validate a prospective false-issue rate or a caller identity.

## Replay

Run [nameblind](id-nameblind.md) and [nameambiguity](id-nameambiguity.md)
first. Python 3.11 standard library only. Input hashes are checked.
Direct scalar comparisons reproduced the 46 winner decisions.

```bash
python3 -IB experiments/id_namefront.py experiments/id-nameblind-decisions.csv experiments/id-nameambiguity-winners.csv
git diff --exit-code -- experiments/id-namefront-*.csv
```
