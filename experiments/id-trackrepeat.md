# A delayed consistency check kept all S07 errors with an eighth mark

T-2196 · @alitsvin with Codex · [Plan e61b8f605](id-trackrepeat-plan.md) · [Support code](id_trackrepeat_support.py) · [Coverage](id-trackrepeat-support.txt) · [Code](id_trackrepeat.py) · [Decisions](id-trackrepeat-decisions.csv) · [All blocks](id-trackrepeat-results.txt)

**Waiting for another mark failed the planned screen.** S07 lost every
previously split single row at the availability step. Among supported
cases the check never changed a decision, including the same wrong
three-row case on February 3 for both models. S04 looked perfect after
the veto, but the first seven marks alone reproduced every retained
decision. The small Remote gain depended on one recording.

## Where the losses arise

Keep the original [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
gate only if the spectral partitions of 1–7 and 2–8 assign marks 2–7
identically up to label exchange, with both groups present. Evaluate only
the original seven. Compare at the retained count against first-window
confidence and an early control ranking by the same confidence after
requiring both proposed groups to be present in marks 2–7. No true
labels enter the check.

| Panel / training | Eligible | First correct / issued | Delayed correct / issued | Confidence correct | Early correct | Block-matched confidence / early correct |
|---|---:|---:|---:|---:|---:|---:|
| S07 / S04 |53/67|23/24|23/24|23|23|23 / 23|
| S07 / Remote |53/67|16/17|16/17|16|16|16 / 16|
| Remote / S04 |293/391|173/189|172/186|171|171|171 / 171|
| S04 / Remote |97/146|52/54|51/51|49|51|50 / 51|

- **S07** retained 17/31 single rows and all 35 doubles plus one
  three-row example. All 14 losses were single rows with no remaining
  isolated mark. The two and one single-row errors in
  [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172)
  therefore cannot measure the veto's value. Median delay was 72 ms.
- **Remote** kept both single-row errors out of 30 singles and ten
  wrong doubles out of 254. It removed two three-row errors from
  CETI23-203, retained two other multirow errors and lost one correct
  double in CETI23-223. Excluding CETI23-203 erased the gain over
  confidence. Restricting to disjoint cuts kept a one-hit advantage
  (169 vs 168 of 183). First per file tied at 13 of 14. Median delay
  was 124 ms.
- **S04** removed both errors out of 20 singles and one correct
  double. All three initial masks isolated mark one. No shared split
  could exist. All 51 retained proposals were on May 20. First per
  file gave 9/9 vs confidence 8/9 and early 9/9. Median delay was
  119 ms.

The eighth mark introduced a new annotation row on 5 S07, 33 Remote
and 7 S04 trials. No veto changed a decision there. The shared six
marks reuse exactly the same cuts. Even perfect agreement can preserve
an error. Block and file checks do not establish independent trials.
The comparisons assume supplied isolated marks, known retrospective
budgets and row-level annotations. They do not identify callers.

## Replay

Python 3.11.6 with NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1 and
xlrd 2.0.2. Use [#1472](id-bootstrap.md) paths for Project CETI,
DSWP and University of Haifa [S62R](../SOURCES.md#s62r-remote-codas)
and Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings).
Use original numbered mono files in ../inputs/S07 as in #2172,
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. and DSWP [S07](../SOURCES.md#s07-wham-clips). Save these CSVs
with original filenames under ../inputs.
[Anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv),
[support](https://github.com/alitsvin/whales2human/blob/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments/id-riskmono-support.csv),
[model inputs](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv),
[S07 predictions](https://github.com/alitsvin/whales2human/blob/58254559ff3ec6ef9db010c6d859515704c1fbb1/experiments/id-riskmono-decisions.csv)
and [other masks](https://github.com/alitsvin/whales2human/blob/e886449dc63e0fc80cdbd5cdf3222a8679b276f8/experiments/id-intruder-original.csv).
The scorer verifies first masks, probabilities, gates and credit.

```sh
set -eo pipefail
set -- ../inputs ../inputs/id-sharedmarks-anchors.csv \
  ../inputs/id-riskmono-support.csv ../inputs/id-partitionrisk-decisions.csv
python3 -IB experiments/id_trackrepeat_support.py "$@" | cmp - experiments/id-trackrepeat-support.txt
python3 -IB experiments/id_trackrepeat.py "$@" ../inputs/id-riskmono-decisions.csv \
  ../inputs/id-intruder-original.csv | cmp - experiments/id-trackrepeat-results.txt
git diff --exit-code -- experiments/id-trackrepeat-decisions.csv
```
