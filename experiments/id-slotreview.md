# A contrast-ranked extra peak recovered more quiet marks on only one S04 date

[Plan 377933df0](id-slotreview-plan.md) · [Code](id_slotreview.py) · [Per second](id-slotreview-seconds.csv) · [Files, dates and omissions](id-slotreview-summary.csv)

**The planned comparison failed.** Keeping the original selection
and inspecting one additional peak, preceding RMS contrast recovered
six fewer units of quiet-row credit than next height on Remote.
It recovered 34 more on S04, entirely on May 20. The external
level definition gave the same directions.

| Panel and level measurement | Eligible seconds | Quiet, height / contrast | Loud, height / contrast | Quiet wins / losses for contrast |
|---|---:|---:|---:|---:|
| Remote internal |316|53.5 / 47.5|11.5 / 12.5|9 / 15|
| Remote external |107|17 / 13|0 / 0|0 / 4|
| S04 internal |257|50 / 84|0 / 0|39 / 5|
| S04 external |131|21 / 33|0 / 0|14 / 2|

Ties in distance to worksheet marks split one unit equally.
External levels are measured only on other isolated marks outside
the scored second and its filtering context. The two definitions
have different eligibility. Neither labels an animal.
Dropping any of 23 Remote date groups left a loss of 4–7 units
internally and 3–4 externally. Some groups are filename proxies.
S04 May 20 gave 32 vs 66 internally and 9 vs 21 externally.
May 23 gave 18 vs 18 and 12 vs 12. These panels were reused.

## Coverage versus excess picks

| Panel, extra candidate | Budget | New hits | Unmatched extra | Newly complete | All covered after | Excess picks after | Exact sets after |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote, height |1510|106|1404|11|1210|4155|7|
| Remote, contrast |1510|95|1415|5|1204|4166|3|
| S04, height |1147|59|1088|11|914|1905|10|
| S04, contrast |1147|92|1055|16|919|1872|15|

Before appending, 1,199 Remote and 903 S04 seconds already covered
all worksheet times, including cases with excess picks. Their
original selections contained 2,751 and 817 unmatched picks across
all seconds. Adding a candidate everywhere forces an excess on
every previously exact set. Full coverage allows this, exact sets
do not. These are candidate counts at fixed inspection volume.
No reviewer accuracy is assumed, and an unmatched peak can still
represent a real click.

The two rules chose the same peak on 702 Remote and 219 S04 seconds.
Use all the original #2262 seconds containing one through twelve
worksheet entries. Keep the first k peaks selected by its largest
height gap, then append rank k+1 or the single highest contrast
among remaining ranks through 13. Contrast divides filtered height
by direct RMS in [-15,-5) ms. No denominator was zero. No additional
label is consulted for choosing a peak. Evaluating with supplied
row levels and marks is retrospective. The results cannot support
automatic addition without inspection.

## Replay

The script checks worksheet and table digests. Iterative maximum
removal reproduced every #2262 timing and height. Independent
nearest-time checks confirmed hit and coverage counts. Audio reads
are limited to eligible seconds with filter context. Use the #2262
audio and sheets with Python 3.11+, NumPy 2.3.5, SoundFile 0.13.1,
SciPy 1.17.1 and xlrd 2.0.2.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-decisions.csv" -o "$tmp/count.csv"
curl -fsSL "$base/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-seconds.csv" -o "$tmp/inside.csv"
curl -fsSL "$base/c41f277d47331b6ac858751dd0aee79e785abc69/experiments/id-heldlevel-seconds.csv" -o "$tmp/outside.csv"
python3 -IB experiments/id_slotreview.py ../inputs "$tmp/count.csv" "$tmp/inside.csv" "$tmp/outside.csv"
git diff --exit-code -- experiments/id-slotreview-*.csv
```
