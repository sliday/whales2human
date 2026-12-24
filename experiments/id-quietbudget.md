# Pooling extra peak reviews within a recording favored absolute height

[Plan 1d8dfb1a1](id-quietbudget-plan.md) · [Code](id_quietbudget.py) · [Selected ranks](id-quietbudget-seconds.csv) · [Files, days and omissions](id-quietbudget-summary.csv)

**Relative height failed the planned test.** At the same total
review count in every file, sorting unused peaks by absolute height
recovered more worksheet marks on both panels. Relative height
also lost quiet-row credit against even allocation on the Remote
external subset. The advantage for absolute height on that subset
was small and depended on a file.

## Same budget, different concentration

Keep the original k peaks of [#2262](https://github.com/alitsvin/whales2human/blob/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount.md).
Uniform adds rank k+1 each second as in #2286. Within each file,
relative and absolute pool ranks k+1 through 13 and take the same
total number of extra candidates by h_i/h_k or h_i respectively.
In the seconds table the ranks fields contain space-separated
one-based additions, blank when none. Each addition matching a
worksheet mark within ±2 ms earns a unit split over nearest ties.

| Panel and rule | Extra picks | Seconds with zero / multiple extra | New hits | Unmatched extra | Newly complete | All covered after | Excess after | Exact after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Remote uniform |1510|0 / 0|106|1404|11|1210|4155|7|
| Remote relative |1510|1044 / 298|272|1238|40|1239|3989|493|
| Remote absolute |1510|1130 / 273|336|1174|60|1259|3925|438|
| S04 uniform |1147|0 / 0|59|1088|11|914|1905|10|
| S04 relative |1147|715 / 274|120|1027|26|929|1844|532|
| S04 absolute |1147|771 / 270|170|977|44|947|1794|514|

Before adding candidates, 1199 / 903 seconds had all marks covered
and 603 / 713 had exact sets without excess. Uniform addition always
destroys a previously exact set if all picks are retained. The other
rules leave many seconds unchanged. Most additional peaks remained
unmatched even with absolute ordering. Unmatched peaks could include
real clicks. These are inspection counts, with no measured review
time or guarantee that a human would accept the right candidates.

## Added credit for the quieter / louder row

| Level definition | Seconds | Uniform | Relative | Absolute |
|---|---:|---:|---:|---:|
| Remote inside |316|53.5 / 11.5|111 / 38|172 / 37|
| S04 inside |257|50 / 0|104 / 0|152 / 0|
| Remote outside |107|17 / 0|4 / 0|19 / 0|
| S04 outside |131|21 / 0|37 / 0|43 / 0|

Internal order uses #2283 within-second levels. External order uses
#2285 isolated marks outside the second on a smaller subset, so
the change in totals also reflects different support. Neither order
enters candidate selection. Absolute led on internal quiet credit,
added matches and newly complete sets after dropping each date group.
On Remote external quiet credit, dropping CETI23-037 left absolute
at 15 against uniform at 16, and dropping CETI23-203 tied them at 12.
On S04 each remaining date favored absolute on external quiet credit.
Remote includes filename proxies, S04 has only two dates. These are
reused recordings with known outcomes and a privileged grid containing
1–12 annotations per second. Deployment on unfiltered recordings
remains untested. Rows do not establish identities.

## Replay

Use Python 3.11+, NumPy 2.3.5 and xlrd 2.0.2 with original Remote
and S04 worksheets under ../inputs as for #2262. The script checks
sheet and input table digests, rebuilds worksheet rows and reuses
archived peak times and heights. A separate heap merge recovered
the same rank sets and a direct interval check reproduced both pooled
hit counts. The uniform baseline matched #2286 across all 2657 seconds.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-decisions.csv" -o "$tmp/count.csv"
curl -fsSL "$base/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-seconds.csv" -o "$tmp/inside.csv"
curl -fsSL "$base/c41f277d47331b6ac858751dd0aee79e785abc69/experiments/id-heldlevel-seconds.csv" -o "$tmp/outside.csv"
python3 -IB experiments/id_quietbudget.py ../inputs "$tmp/count.csv" "$tmp/inside.csv" "$tmp/outside.csv"
git diff --exit-code -- experiments/id-quietbudget-*.csv
```
