# A forced seven-peak search proposes splits in 162 of 388 unmarked Remote intervals

[Matching plan 0d4472309](id-emptysearch-support-plan.md) ·
[Scoring plan 71994e586](id-emptysearch-plan.md) (two source URLs
corrected at 4a1ad72b7 before scoring) · [Support](id-emptysearch-support.csv) ·
[Decisions](id-emptysearch-decisions.csv) · [Breakdowns](id-emptysearch-summary.csv).

**The control exceeded the planned 10% proposal tolerance on both panels.**
On the same files at the same window lengths, forcing seven peaks gave
fewer splits outside worksheet marks than around them. However, the
search frequently produced above-threshold splits even in the absence
of annotations. An unmarked interval could contain clicks or echoes.
The rate describes the specificity of this grouping procedure to the
annotated regions. It cannot measure incorrect animal attribution.

## Paired decisions

| Panel | Pairs | Original calls | Control calls | Both | Original only | Control only | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote |388|234 (60.3%)|162 (41.8%)|103|131|59|95|
| S04 |146|57 (39.0%)|22 (15.1%)|8|49|14|75|

Reproduce each [#2247](https://github.com/DenisSergeevitch/whales2human/pull/2247)
search and compare it with the closest available same-length grid
translation in the same file. Check the entire click worksheet, including
nonisolated marks. No control intersects any original context or any
other control, even in the filtering margins. All windows use inclusive
native sample endpoints in the tables. Three overlapping Remote
originals were removed before pairing. All three had issued, explaining
234 vs the original 237. All retained originals found a control.

All 534 pairs produced seven picks and finite grouping scores on both
sides. One S04 original and no controls had clipped feature cuts. Of
issued Remote proposals 33 original and 48 control masks isolated a
single peak. S04 had 13 and four. Thus singleton splits account for
only part of the unmarked proposals.

| Original worksheet rows | Remote original / control | S04 original / control |
|---|---:|---:|
| One |21 / 38 of 96|1 / 9 of 60|
| Two |206 / 120 of 279|55 / 13 of 83|
| Three or more |7 / 4 of 13|1 / 0 of 3|

The direction reverses for one-row originals. These comparisons concern
proposal rates only. The original worksheet row count gives no label
for the control, and selected peaks can reflect unrelated signals even
in the annotated windows. Distant control intervals may differ in
activity and channel conditions. Date groups and files overlap previous
analyses. There are no independent caller or listener labels here.

## Concentration

Equal file weighting gives original vs control rates of 53.6% vs 41.5%
on 31 Remote files, 31.0% vs 11.0% on 15 S04 files. Leaving out each
of 23 Remote date groups gives control rates from 38.5% to 44.6%,
always below originals. Some groups are filename proxies. S04 May 20
alone contributes 22/141 control calls and 56/141 originals. May 23
has only five pairs, zero control and one original call. A second
well-supported S04 date is needed before generalizing.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Use their pinned worksheets
and recordings under ../inputs with the repository manifests. Save
[#2167 decisions](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv)
as ../inputs/2173-id-partitionrisk-decisions.csv and
[#2247 decisions](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-decisions.csv)
as ../inputs/id-detecttransfer-decisions.csv. Python 3.11, NumPy 2.3.5,
SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2. The check independently
blocks forbidden translations then iteratively masks picked peaks. The
main replay checks all 537 #2247 search picks, scores and masks.

```sh
set -eo pipefail
table=../inputs/id-detecttransfer-decisions.csv
python3 -IB experiments/id_emptysearch_support.py ../inputs "$table" | cmp - experiments/id-emptysearch-support.txt
python3 -IB experiments/id_emptysearch.py ../inputs "$table" | cmp - experiments/id-emptysearch-results.txt
python3 -IB experiments/id_emptysearch_check.py ../inputs "$table"
git diff --exit-code -- 'experiments/id-emptysearch-*.csv'
```
