# Ranking local peaks failed to recover the quieter row

T-2180 · @alitsvin with Codex · [Plan 6993a12e8](id-clickrank-plan.md) · [Code](id_clickrank.py) · [Decisions](id-clickrank-decisions.csv) · [Fit and date omissions](id-clickrank-results.txt)

**Retire this ranking rule.** On 35 two-row windows, mean recovery
in the quieter row increased by 0.10 percentage point over raw height.
Local peak-to-background ratio alone beat the fit by 3.14 points.
The louder row lost 5.24 points versus height. The fit preserved four
complete doubles, one fewer than height. The planned gains failed.

| Rank before suppression | Marks / 469 | All seven / 67 | Complete doubles / 35 | Quieter | Louder | S04 correct / issued | Remote correct / issued |
|---|---:|---:|---:|---:|---:|---:|---:|
| Height |318|17|5|44.19%|73.81%|4/29|3/23|
| Local ratio |302|13|4|47.43%|67.86%|3/30|2/25|
| Trained |300|17|4|44.29%|68.57%|4/33|3/28|

On January 23 the model improved quieter-row recovery from 18.47%
to 29.44% across 12 doubles while louder-row recovery dropped from
61.11% to 46.53%. Omitting that date left quieter-row rates of
57.61% for height, 56.52% for local ratio and 52.03% for the fit.
February 3 alone showed the reverse pattern, from 63.19% to 52.78%
for the quieter row and 67.36% to 72.92% for the louder one.

## What was ranked

Apply the [#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175)
bounds on the same 67 mono intervals in 2005. Every rule sees the same
local maxima of the absolute 3–20 kHz filtered waveform. Take the
highest-ranked peak first, suppress within 441 samples inclusive,
and repeat until seven picks. Every height pick reproduced #2175.
Reference matches are within 88 samples. Quieter and louder refer to
the lower and higher median demeaned raw RMS of reference cuts after
scoring, averaged separately over pairs. A correct #2167 proposal
requires the complete set and exact two-row partition. Both gates
received the original raw samples at the selected peaks.

Fit a class-balanced logistic model with standardized local log ratios
of peak, short-window and background amplitude. The eight feature
definitions and weighting are in the plan. Signal labels come from
S04 and Remote only. Among 27 and 33 files, 25 and 31 supplied 298
and 391 eligible training intervals respectively. Each interval
contributed seven positive peaks and 200 other peaks, including hard
negatives chosen by height. Non-target peaks may include real clicks.
Unlike [#1480](id-clutter.md), ranking happens before suppressing close
peaks and the budget is fixed per interval. Unknown click counts,
unbounded detection, emitter identity and physical sources remain
untested. Previous work already exposed these intervals and aligned
the references using acoustic detections.

## The effect even changes direction between the training corpora

[Control plan 336c727ab](id-clickrank-control-plan.md) · [Code](id_clickrank_control.py) · [File omissions](id-clickrank-control.txt).
Refit on each corpus alone and evaluate on the other with the same
native-rate timing rules. The two directions disagree.

| Test | Training | Quieter recovery, height → fitted | Complete doubles, height → fitted | All seven, height → fitted |
|---|---|---:|---:|---:|
| Remote |S04|70.76% → 57.38%|99 → 40 of 282|138 → 55 of 391|
| S04 |Remote|63.41% → 76.51%|67 → 82 of 198|145 → 145 of 298|

After dropping each test file in turn the quieter-row change remained
negative on Remote (−15.54 to −12.26 points) and positive on S04
(+11.31 to +14.66). Even on its own training intervals, the pooled
model recovered 69 complete sets on Remote and 124 on S04, below
height on both. Fitting individual peak labels does not ensure full-set
retrieval. Equipment, annotations and selected intervals vary together.

## Replay

Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1 and xlrd
2.0.2. The optimizer uses BFGS with a Newton correction if the gradient
remains above tolerance. Training uses Project CETI, DSWP and University
of Haifa [S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Testing uses Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) and Paradise et al. and
DSWP [S07](../SOURCES.md#s07-wham-clips). Use pinned
[#2175 code and decisions](https://github.com/alitsvin/whales2human/tree/9ed763a6e2335ceb5fbc5f98d492003c69e3ca56/experiments),
[#2172 files](https://github.com/alitsvin/whales2human/tree/9fc34e28d83dadafe42cc740570a792a81a4836a/experiments),
[#2167 table](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv)
and [#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv).

```sh
set -eo pipefail
anchors=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
ref=../research-id-partitionrisk/experiments/id-partitionrisk-decisions.csv
mono=../research-id-riskmono/experiments
seven=../research-id-sevensearch/experiments
python3 -IB experiments/id_clickrank.py ../inputs "$ref" "$anchors" "$mono" "$seven" | cmp - experiments/id-clickrank-results.txt
python3 -IB experiments/id_clickrank_control.py ../inputs | cmp - experiments/id-clickrank-control.txt
git diff --exit-code -- experiments/id-clickrank-decisions.csv
```
