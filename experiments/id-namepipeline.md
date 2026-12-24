# The first four peaks yielded no exact assignments on the full grid

Post hoc [plan](id-namepipeline-plan.md) · [Code](id_namepipeline.py) · [Before matching](id-namepipeline-predictions.csv) · [Outcomes](id-namepipeline-decisions.csv) · [Dates and failure stages](id-namepipeline-summary.csv)

**Only three of 257 seconds could support an exact historical
assignment.** Both methods abstained twice and split the four
marks incorrectly once. The result is descriptive. These recordings
cannot support a reliable comparison of assignment accuracy.

Unlike [namefree](id-namefree.md), no quartet was supplied. Use the
first four peaks by frozen filtered height on each full second of
[#2296](https://github.com/alitsvin/whales2human/blob/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-namedaypool.md).
The grid itself comes from labelled crops. Inclusion in that archive
does not establish complete annotation or the number of sources.

## Where the opportunities disappeared

In each row, issues count decisions proposing two distinct names.
Only the final row can support a correct assignment under this test.

| First limiting stage | Seconds | Joint issues | RMS issues |
|---|---:|---:|---:|
| One original catalogue label |190|53|63|
| More than two labels |4|0|1|
| Two labels without two clean anchors each |25|7|13|
| Missing or ambiguous clean matches |28|7|9|
| Four matched but not two per label |4|0|2|
| Balanced without both earlier labels |3|1|1|
| Balanced with both earlier labels |3|1|1|

All 190 single-label seconds had one contributing crop row. There
were no empty seconds. Of those 190, 66 had no gallery. Among the
remaining 124 single-row seconds, joint search offered two names
53 times and RMS 63 times. The recorded reference provides no
support for those proposals. Unmarked peaks can include real clicks.

The three supported seconds came from three components. Both methods
tied at 232:0 on February 3 and 277:0 on February 7. At 276:1
on February 7 both selected the correct set of names but assigned
5560, 5727, 5560, 5727 to height ranks 1–4, whose matched labels
were 5727, 5727, 5560, 5560. Only exact ordered recovery counts.

| 2005 date | Seconds | Joint issues | RMS issues | Balanced | Both prior |
|---|---:|---:|---:|---:|---:|
| Jan 23 |86|0|0|1|0|
| Jan 26 |9|7|7|0|0|
| Feb 1 |36|10|17|2|0|
| Feb 2 |17|7|10|0|0|
| Feb 3 |50|22|29|1|1|
| Feb 7 |13|2|5|2|2|
| Feb 17 |16|9|10|0|0|
| Feb 18 |29|12|11|0|0|
| Mar 2 |1|0|0|0|0|
| Total |257|69|90|6|3|

All 1028 peak cuts fit the reconstructed recordings. On January 23
there were no earlier labels. The other 171 seconds gave 102 tied
joint minima and 81 tied RMS minima. Joint had 68 unsupported issues
and one wrong split, RMS had 89 unsupported and one wrong split.

## Method and replay

Merge PCM exactly at #2144 offsets and require real [-88,353) samples
per peak. Rebuild #1399 lag medians using only earlier reference
components and excluding clips with repeated windows. Predict before
reading the #2296 assignment sheet. Compare joint minimum over three
partitions and ordered distinct names with an RMS split followed by
the same search. Require unique minima. Check the original two-label
requirement and distinct clean nearest matches within 88 frames.
A second enumeration via six oriented partitions and unordered names
reproduced all three CSVs exactly.

Python 3.11+, NumPy 2.3.5 and S07 mono WAV files 1–362. The script
checks all source hashes.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for table in id-namedaypool-peaks id-namedaypool-decisions
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/$table.csv" -o "$tmp/$table.csv"
done
python3 -IB experiments/id_namepipeline.py ../inputs "$tmp/anchors.csv" "$tmp"
git diff --exit-code -- experiments/id-namepipeline-*.csv
```
