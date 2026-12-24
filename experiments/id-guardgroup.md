# The shorter guard added one assisted success and no blind successes

[Post hoc plan](id-guardgroup-plan.md) · [Frozen proposals](id-guardgroup-predictions.csv) · [Decisions](id-guardgroup-decisions.csv) · [Transitions and date omissions](id-guardgroup-summary.csv)

Change only the greedy exclusion radius from 441 to 176 samples
in [the search](id-nameguard.md). Reuse #2299's balanced joint
assignment and RMS grouping followed by lag assignment. Both
require a unique minimum cost. The planning criterion for blind
improvement failed.

## Supplied positions

Take exactly the four specified anchors if each appears within 88
samples among the first 13. Recenter the original clip cuts on the
matched peaks. No true partition is supplied. The following counts
are exact / wrong / refused among supported seconds. Missing quartets
are separate, 10 at 441 and 6 at 176 out of the original 20.

| Candidates | Method | 441, n=10 | 176, n=14 |
|---|---|---|---|
| Supplied pair | Joint | 3 / 1 / 6 | 4 / 1 / 9 |
| Supplied pair | RMS then lag | 3 / 3 / 4 | 4 / 5 / 5 |
| All earlier | Joint | 1 / 1 / 8 | 2 / 1 / 11 |
| All earlier | RMS then lag | 1 / 5 / 4 | 2 / 7 / 5 |

No shared decision changed. All four settings gained 200:1 on
February 2. Removing this date erases the entire gain. On February
3 joint refused all three additions. RMS grouping split 217:1
and 237:0 incorrectly and refused 230:0. These tests require
annotations to select the peaks even when all earlier names compete.

## Blind search

Take the strongest four peaks in each of 257 seconds with no
query labels. Six still had two clean matches per name. The same
three had both earlier references. Both methods tied on 232:0 and
277:0 and split 276:1 incorrectly at both radii. All date omissions
leave zero exact decisions. The 86 seconds with fewer than two
earlier candidates remain unavailable.

| Method | Issued 441 → 176 | Newly issued / lost | Unsupported 441 → 176 | Ties 441 → 176 |
|---|---|---|---|---|
| Joint | 69 → 61 | 5 / 13 | 68 → 60 | 102 → 110 |
| RMS then lag | 90 → 77 | 4 / 17 | 89 → 76 | 81 → 94 |

Unmatched peaks may be real. Unsupported offers lack the required
reference set and cannot be counted as verified wrong assignments.
The catalogue labels are reused and do not verify physical sources.
The summary's changed field compares ordered guesses including
abstentions, even when peak positions changed. Transition counts
refer to the same wide-to-narrow change on both rows. Supplied
positions use clip coordinates and grid positions use merged samples.

## Reproduce

From repository root use Python 3.11+, NumPy 2.3.5, S07 mono WAV
1–362 and the two local id-nameguard input tables in experiments.
SHA256 checks cover the audio, input tables and pooledlag features.
The program verifies #2299 decisions at 441 before reporting counts.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
get_table() {
  curl -fsSL "$base/$1/experiments/id-$2.csv" -o "$tmp/id-$2.csv"
}
get_table 5147a3601437b1c708afe6a9a44d919919b4a486 sharedmarks-anchors
get_table 7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6 namechain-marks
get_table 5e17ff217a6cc90cbe95e9b33d4283aaab3114e1 nameblind-decisions
get_table 810dab587807a9b5a89d00f16a27b741ff3a1be1 namefree-decisions
get_table 810dab587807a9b5a89d00f16a27b741ff3a1be1 namepipeline-decisions
python3 -IB experiments/id_guardgroup.py ../inputs "$tmp/id-sharedmarks-anchors.csv" "$tmp" experiments
git diff --exit-code -- experiments/id-guardgroup-*.csv
```
