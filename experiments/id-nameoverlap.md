# The whole-component pool loses half the available overlaps

[Plan](id-nameoverlap-plan.md) · [Frozen peaks](id-nameoverlap-peaks.csv) · [Components](id-nameoverlap-decisions.csv) · [Dates, pairs and omissions](id-nameoverlap-summary.csv)

Of the [19 components with two earlier labels](id-namewindow.md),
18 allow two clean marks from each of two overlapping rows.
Only 211 forces a sequential quartet. Searching 13 peaks across
the entire component leaves **nine** with overlap. Eight more
can no longer supply two matches each. Component 197 retains
a balanced quartet but only in sequence, joining 211.

| Row test | Balanced | Sequential only | Overlap | ABAB possible | ABBA possible | Both possible |
|---|---:|---:|---:|---:|---:|---:|
| Clean references | 42 | 8 | 34 | 32 | 31 | 29 |
| Top 13 | 23 | 5 | 18 | 14 | 16 | 12 |
| Clean, both earlier | 19 | 1 | 18 | 18 | 16 | 16 |
| Top 13, both earlier | 11 | 2 | 9 | 8 | 8 | 7 |

Each component can contribute at most one quartet. Either orientation
is allowed. Of the nine retained overlaps, only 217 requires nesting
for an overlap and only 304 requires alternation. All 19 original
cases also allow a sequential choice. Even a component with overlap
may therefore yield four marks in sequence.

| Earlier labels | Overlap before | Overlap after |
|---|---:|---:|
| 5130 / 5561 | 2 | 0 |
| 5560 / 5561 | 13 | 6 |
| 5560 / 5727 | 3 | 3 |

Six retained overlaps are from February 3. Dropping that day leaves
three. The 2005 date groups and clips are reused. Component 98 gains
one apparent overlap if separate clips of the same label are joined
before testing time ranges. It lacks past support. The main test
requires both marks for each label in the same clip.

Each interval spans the first and last retained clean mark of its
row. The code checks strict overlap against exhaustive two-by-two
orders. These are hindsight ceilings. They require selecting marks
by their annotations. They do not measure success at separating or
identifying callers, and temporal overlap alone cannot demonstrate
interaction.

## Replay

Run [namewindow](id-namewindow.md) first. Reuse the same Python
environment, source WAV files and anchor table, with both supplements
under experiments. Input hashes include the namewindow decision file.
Two peak implementations agree at depth 13 for all 173 components.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
python3 -IB experiments/id_nameoverlap.py ../inputs "$tmp/anchors.csv" experiments
git diff --exit-code -- experiments/id-nameoverlap-*.csv
```
