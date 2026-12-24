# The five lost successes failed detection after surviving center shifts

Post hoc [plan](id-nameattrition-plan.md) · [Code](id_nameattrition.py) · [Mark trace](id-nameattrition-marks.csv) · [Decisions](id-nameattrition-decisions.csv) · [Transitions](id-nameattrition-results.txt)

All six original exact assignments under both methods remained exact
after shifting the four supplied centers independently. **Only one
of the six had all four peaks detected.** Extending the rank list
past 13 while keeping the exclusion interval would not restore a
single missing quartet. This tests the same four positions each time.
The [selection ceiling](id-nameceiling.md) separately allows other
combinations.

## Two decompositions of the same observations

Each cell gives exact / wrong / refused on available inputs. The
ten missing quartets after requiring detection are separate losses.

| Input | Seconds | Joint | RMS-first |
|---|---:|---:|---:|
| Original |20|6 / 3 / 11|6 / 7 / 7|
| Locally refined |20|7 / 2 / 11|6 / 7 / 7|
| Original on complete detections |10|1 / 2 / 7|1 / 5 / 4|
| Refined on complete detections |10|1 / 1 / 8|1 / 5 / 4|

The six original successes were the same under both methods.
Component 197 second 1 on February 2 survived. Component 200
second 1 on February 2 and 218, 219, 238 and 239 second 1 on
February 3 lacked complete detections. On the full panel, 240:1
changed from refusal to exact for joint after recentering but
also lacked all four detections. Among complete cases two joint
errors became refusals on February 3, while one February 17 refusal
became wrong. RMS-first retained every outcome category. These
are paired changes on reused cases, without causal attribution.

## Why 25 of 80 specified marks went missing

The ±88-frame search around each anchor found a local maximum
in all 80 cases. For 24 marks, greedy suppression within 441 frames
removed **every** peak inside that tolerance. One more, 238:1 clip
238 anchor 67780, had a survivor at rank 15. Other required marks
in that second remained suppressed. The first 13 hits recovered
55 specified marks, and 54 matched the independent refinement at
the exact same sample. Clip 236 in incomplete 218:1 matched at
57321 instead of the local choice 57239. All four marks agreed
in every fully detected second.

Use [#2298](https://github.com/alitsvin/whales2human/blob/f132a3f1353f97452b9de91f1ee48c1558720fb1/experiments/id-namecenter.md)
annotation-guided centers, [#2299](https://github.com/alitsvin/whales2human/blob/810dab587807a9b5a89d00f16a27b741ff3a1be1/experiments/id-namefree.md)
anonymous grouping and naming with the same earlier medians. Verify
the original and ten recentered decisions. A separate iterative
maximum removal reproduced the complete rank trace. The shift-only
case uses supplied anchors and cannot be treated as an automatic
detector. No assumptions about individual identity or whether a
suppressed peak is a distinct click.

## Replay

Python 3.11+, NumPy 2.3.5, SciPy 1.17.1 and S07 mono WAV 1–362.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
for table in id-namedaypool-peaks id-nameref-decisions
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/$table.csv" -o "$tmp/$table.csv"
done
curl -fsSL "$base/f132a3f1353f97452b9de91f1ee48c1558720fb1/experiments/id-namecenter-marks.csv" -o "$tmp/centers.csv"
curl -fsSL "$base/5e17ff217a6cc90cbe95e9b33d4283aaab3114e1/experiments/id-nameblind-decisions.csv" -o "$tmp/blind.csv"
curl -fsSL "$base/810dab587807a9b5a89d00f16a27b741ff3a1be1/experiments/id-namefree-decisions.csv" -o "$tmp/free.csv"
python3 -IB experiments/id_nameattrition.py ../inputs "$tmp/anchors.csv" "$tmp" "$tmp/centers.csv" "$tmp/blind.csv" "$tmp/free.csv" | cmp - experiments/id-nameattrition-results.txt
git diff --exit-code -- experiments/id-nameattrition-*.csv
```
