# The shorter exclusion lost clean marks on S04 and at both smaller budgets

Post hoc [plan](id-rowguard-plan.md) · [Code](id_rowguard.py) · [Peak positions and counts](id-rowguard-seconds.csv) · [Files, dates and omissions](id-rowguard-summary.csv)

**The planned transfer failed.** At 13 picks the S07 gain from
[nameguard](id-nameguard.md) extended to Remote but reversed on
S04. At four picks and at the adaptive gap cutoff both panels lost
marks. The shorter exclusion reduced coverage of quieter rows under
the within-second definition even where total matches increased.

## Gains and losses

Change only greedy exclusion from 10 to 4 ms. Keep reference
isolation strictly above 10 ms throughout each file. Every arrow
compares 10 to 4 ms. Gains and losses compare the actual marks.
The last column counts seconds with at least two recovered marks
on each of two distinct rows. At depth four this requires exact
2+2 membership.

| Panel | Depth | Clean matches | Gained / lost | Unmatched picks | Two per row |
|---|---|---:|---:|---:|---:|
| Remote |13|5309 → 5353|100 / 56|42817 → 42773|215 → 212|
| Remote |4|3879 → 3826|30 / 83|10929 → 10982|45 → 42|
| Remote |k|4715 → 4527|68 / 256|10063 → 10434|146 → 118|
| S04 |13|3915 → 3904|50 / 61|44341 → 44352|131 → 118|
| S04 |4|3043 → 3014|17 / 46|11805 → 11834|15 → 9|
| S04 |k|3512 → 3468|28 / 72|9885 → 10127|69 → 60|

There are 5618 / 4382 isolated marks. Recomputing k at the first
largest log height drop changed 1139 / 897 seconds and increased
the total volume from 14778 to 14961 and 13397 to 13595. At 13,
10822 / 13900 new-rule picks fell within 10 ms of an earlier
admission, with 10708 / 13846 lacking a clean match. Unmatched
picks may be real clicks. No inference of physical source follows.

For Remote, dropping individual date groups left net changes of
+10 to +55 at 13, −57 to −26 at four and −188 to −146 at k.
On S04 May 20 and May 23 separately the changes were −12 and +1
at 13, −22 and −7 at four and −43 and −1 at k. Remote groups include
filename proxies. The data are reused and S04 has only two dates.

## Quieter and louder rows

Count only clean marks on #2283 untied internal seconds and #2285
externally ordered subsets. Values are hits, quiet / loud.
The different support prevents direct comparison of levels.

| Panel and order | Available | 13 picks | 4 picks | k picks |
|---|---:|---:|---:|---:|
| Remote internal |932 / 937|873 / 897 → 842 / 909|297 / 749 → 280 / 743|597 / 842 → 486 / 841|
| Remote external |221 / 212|204 / 204 → 208 / 207|148 / 195 → 147 / 195|168 / 204 → 139 / 202|
| S04 internal |686 / 754|582 / 704 → 541 / 711|221 / 616 → 189 / 618|345 / 704 → 293 / 706|
| S04 external |277 / 294|241 / 272 → 238 / 278|149 / 252 → 129 / 255|170 / 272 → 145 / 274|

## Replay

As in [#2302](https://github.com/alitsvin/whales2human/blob/6afcead5d0785a5e258dff33d173e27264583fd3/experiments/id-rowquartets.md)
use all 7414 full seconds, including clips and unmarked intervals.
The script verifies source hashes, baseline first-four positions,
labels and k. Separate descending-sort and iterative maximum
implementations produced identical tables. Python 3.11+, NumPy
2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/6afcead5d0785a5e258dff33d173e27264583fd3/experiments/id-rowquartets-support.csv" -o "$tmp/support.csv"
curl -fsSL "$base/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-seconds.csv" -o "$tmp/inside.csv"
curl -fsSL "$base/c41f277d47331b6ac858751dd0aee79e785abc69/experiments/id-heldlevel-seconds.csv" -o "$tmp/outside.csv"
python3 -IB experiments/id_rowguard.py ../inputs "$tmp/support.csv" "$tmp/inside.csv" "$tmp/outside.csv"
git diff --exit-code -- experiments/id-rowguard-*.csv
```
