# The weakest peak screens out unmarked intervals but retains more incomplete sets

[Plan c3f31b7fa](id-controlgate-plan.md) · [Decisions](id-controlgate-decisions.csv) ·
[Breakdowns](id-controlgate-summary.csv).

**The joint criterion failed.** At the same daily volume on Remote,
ranking by the weakest peak retained 47.5 fewer unmarked proposals and
7.5 more exact worksheet groups than ranking by grouping score.
The remaining difference was 40 more inexact worksheet proposals.
On S04 the ratio kept ten fewer unmarked proposals, two fewer exact
groups and 12 more inexact ones.

## Comparing the same proposals

Use the paired [#2250 searches](https://github.com/DenisSergeevitch/whales2human/pull/2250)
unchanged. For each of the seven picks measure absolute 3–20 kHz
filtered amplitude and divide the smallest by the median absolute
filtered amplitude of the entire inclusive context. All 1,068
intervals had positive medians and reproduced their picks. Rank issued
originals and controls together at half the issued volume per day,
using fractional retention for ties and odd counts. Uniform retention
is the expectation for random selection. This is a batch comparison.

| Panel | Selection | Kept | Unmarked | Exact original | Incomplete original | Other inexact original |
|---|---|---:|---:|---:|---:|---:|
| Remote | Before |396|162|84|144|6|
| | Uniform |198|81|42|72|3|
| | Grouping score |198|69.5|56|70.5|2|
| | Weakest peak ratio |198|22|63.5|107.5|5|
| S04 | Before |79|22|21|36|0|
| | Uniform |39.5|11|10.5|18|0|
| | Grouping score |39.5|11|17|11.5|0|
| | Weakest peak ratio |39.5|1|15|23.5|0|

Of 388 Remote pairs, 154 original and 226 control intervals were
already withheld. For 146 S04 pairs the corresponding counts are
89 and 124. They remain withheld. Remote loses 20.5 of the original
84 exact groups by ratio and 28 by grouping score. S04 loses six
of 21 and four respectively. Among retained **originals only**, exact
recovery on Remote is 63.5/176 (36.1%) by ratio versus 56/128.5 (43.6%)
by grouping score. S04 gives 15/38.5 (39.0%) versus 17/28.5 (59.6%).
The odds of retaining an annotated interval and of matching all its
marks and grouping are distinct issues.

The [#2247 worksheet target](https://github.com/DenisSergeevitch/whales2human/pull/2247)
requires all seven peaks within 2 ms and the exact two-row partition.
Incomplete means at least one mark missed. Other inexact sets have all
seven marks but fail the grouping target. Unmarked intervals may contain
genuine sounds. They have no accuracy label. Nothing establishes animal
identity, biological sources or false attribution rates.

## Concentration

Across 23 Remote date-group omissions the ratio keeps 30.5–47.5 fewer
unmarked proposals, 3.5–8.5 more exact and 24–40 more inexact originals
than grouping score. Some groups are filename proxies. Repeating the
half-budget within each file gives Remote 22 unmarked, 63.5 exact and
112.5 inexact against 70.5, 55.5 and 72. S04 gives 4, 15.5 and 20
against 11, 17.5 and 11. May 20 contributes every daily selection
difference on S04. May 23 has one issued proposal. Reuse of recordings
and date dependence limit generalization. Activity or duration may
explain the selection pattern. A fresh test could require evidence for
all seven intended peaks before evaluating partition quality.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Use the pinned audio under
../inputs. Save [#2250 pairs](https://github.com/alitsvin/whales2human/blob/e2c82a3e93ff47d822f1b5714f639b2a309c0853/experiments/id-emptysearch-decisions.csv)
and [#2247 search](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv)
there with original filenames. Python 3.11, NumPy 2.3.5, SciPy 1.17.1,
SoundFile 0.13.1. A separate check verifies digests, measures the ratio
from published picks, and uses pairwise ranks to recount each budget.

```sh
set -eo pipefail
pairs=../inputs/id-emptysearch-decisions.csv
search=../inputs/id-detecttransfer-decisions.csv
python3 -IB experiments/id_controlgate.py ../inputs "$pairs" "$search" | cmp - experiments/id-controlgate-results.txt
python3 -IB experiments/id_controlgate_check.py ../inputs "$pairs" "$search"
git diff --exit-code -- 'experiments/id-controlgate-*.csv'
```
