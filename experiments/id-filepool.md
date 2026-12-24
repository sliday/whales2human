# Absolute height recovered more worksheet marks on the full grid

[Plan 79abc209a](id-filepool-plan.md) · [Code](id_filepool.py) · [Extra ranks](id-filepool-seconds.csv) · [Strata, files, days and omissions](id-filepool-summary.csv)

**The planned comparison passed on these reused recordings.**
With all full seconds competing, absolute height recovered more
marks than either comparator and retained its quieter-row advantage.
It still spent 30.3% of Remote and 18.3% of S04 extra slots on
seconds without worksheet marks. Even among marked seconds, a
candidate can miss every annotation.

Keep k original peaks per second from the largest height gap as in
#2262. Spend one additional slot per complete second in total within
each file. Uniform takes rank k+1 per second. Absolute pools the
remaining ranks through 13 by height, relative by height divided by
the kth height of the same second. No worksheet gate or presence
prediction. Ranks are one-based additions separated by spaces.
Nearest marks within ±2 ms earn one credit split over ties.

| Panel, rule | Slots by mark count 0 / 1–12 / >12 | Added hits 1–12 / >12 | All hits added | Extra unmatched | Newly complete | All covered after | Exact after |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote uniform |2179 / 1510 / 13|106 / 10|116|3586|11|1210|7|
| Remote relative |2958 / 696 / 48|165 / 44|209|3493|24|1223|571|
| Remote absolute |1122 / 2492 / 88|472 / 71|543|3159|82|1281|367|
| S04 uniform |2549 / 1147 / 16|59 / 14|73|3639|11|914|10|
| S04 relative |3620 / 2 / 90|1 / 84|85|3627|0|903|712|
| S04 absolute |679 / 2909 / 124|240 / 115|355|3357|57|960|264|

Before addition, 1199 / 1523 Remote and 903 / 1163 S04 marked
seconds had all marks covered and 603 / 713 had no excess as well.
Exact sets penalize extra proposals if all are kept. Uniform loses
every previously exact set, while relative mostly bypasses ordinary
S04 seconds. Inspecting candidates and accepting all of them have
different costs. These totals count proposals without any reviewer
accuracy or timing assumptions.

## Extra slots and credit on paired seconds

| Panel, level definition | Seconds | Uniform slots, quiet / loud | Relative slots, quiet / loud | Absolute slots, quiet / loud |
|---|---:|---:|---:|---:|
| Remote internal |316|316, 53.5 / 11.5|156, 50.5 / 30.5|662, 243.5 / 56.5|
| S04 internal |257|257, 50 / 0|0, 0 / 0|998, 219 / 0|
| Remote external |107|107, 17 / 0|10, 1 / 0|98, 26 / 0|
| S04 external |131|131, 21 / 0|0, 0 / 0|415, 64 / 0|

Internal levels use #2283 within-second order, external levels the
smaller #2285 subset measured outside the second. Gains can come
from allocating more slots to those seconds. On the common 1–12
subset the absolute advantage over uniform grew from 230 / 111
to 366 / 181 additional hits versus [#2287](https://github.com/alitsvin/whales2human/blob/9c924012f736783c8d4d262f99debf165f61591f/experiments/id-quietbudget.md).
Internal quiet gains rose from 118.5 / 102 to 190 / 169 and external
from 2 / 22 to 9 / 43. The file budgets increased from 1510 / 1147
to 3702 / 3712 across the two panels, so these changes do not
establish an efficiency gain over the earlier experiment.

Dropping each day group left absolute ahead of both alternatives
by at least 267 / 50 hits, 148 / 30 internal quiet units and 5 / 11
external units. Remote includes filename proxies and S04 spans just
two dates. Adjacent seconds share filter context. Unmarked signals
may include real clicks. No assumption of identity or independent
validation on new encounters.

## Replay

Use the #2266 Remote and S04 audio and worksheets with Python 3.11+,
NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2.
The script checks file and table hashes and each #2266 log gap.
Iterative peak removal reproduced both CSVs byte-for-byte. Uniform
hits and quiet credits matched #2287 on every shared second.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-decisions.csv" -o "$tmp/count.csv"
curl -fsSL "$base/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-seconds.csv" -o "$tmp/inside.csv"
curl -fsSL "$base/c41f277d47331b6ac858751dd0aee79e785abc69/experiments/id-heldlevel-seconds.csv" -o "$tmp/outside.csv"
python3 -IB experiments/id_filepool.py ../inputs "$tmp/count.csv" "$tmp/inside.csv" "$tmp/outside.csv"
git diff --exit-code -- experiments/id-filepool-*.csv
```

## Supplemental transfer

[Separate tag plan](id-tagpool-plan.md) · [Frozen choices](id-tagpool-budget.csv) · [Results and replay](id-tagpool.md)

The same allocation rules added 44 versus 20 matches on channel
one and 50 versus 23 on channel two compared with uniform allocation.
This supplemental analysis used 139 eligible seconds from one tag,
pooled across selected crops. The 1–12 mark eligibility filter
remains in this test. It does not replicate the full-grid design.
