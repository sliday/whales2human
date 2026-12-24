# Exact supplied quartets survive the 13-peak search in ten of twenty seconds

[Plan](id-namechain-plan.md) · [Mark trace](id-namechain-marks.csv) · [Decisions](id-namechain-decisions.csv) · [Breakdowns](id-namechain-results.txt)

Exploratory supplement to nameref and namedaypool. The frozen search
found 55 of 80 preselected anchors. Only **10 of 20 seconds from
eight components** retained all four. This falls below the planned
ten-component minimum. Both names and both correct memberships
are still supplied. Matching the chosen annotations to peaks uses
the annotations themselves. No identification accuracy follows.

## Support and paired outcomes

Of the 21 namefour past-supported seconds, nameref excluded 226:1
because one pair spanned two clips. It was among the thirteen with
any two hits per name at depth 13. Among the remaining 20, twelve
have some qualifying quartet but only ten retain the first two
clean marks of each label. Three seconds preserved three chosen
marks, one preserved two, four preserved one and two preserved none.
All 25 missing marks lacked a peak within 88 frames. No ambiguous
assignment or unavailable cut caused an additional loss.

For all ten shared seconds the original two-mark lag rule gave
six strict correct orders and four ties. Re-centering just these
same marks on the matched peaks gave **six correct, three ties
and one reversed order**. Mean credit with half ties moved from
0.80 to 0.75. Eight of the original 14 strict successes and two
of the original six ties lack complete detected inputs and abstain.
Missing inputs do not enter either paired score.

|February 2005|Available / total|Original correct / ties / reversed|Shifted correct / ties / reversed|
|---|---:|---|---|
|2|1 / 2|1 / 0 / 0|1 / 0 / 0|
|3|5 / 14|2 / 3 / 0|2 / 2 / 1|
|7|3 / 3|3 / 0 / 0|3 / 0 / 0|
|17|1 / 1|0 / 1 / 0|0 / 1 / 0|

The sole decision change was 211:1. Clip 211 shifted by −7 and
−26 frames, changing its selected lag from 106 to 150. Clip 224
shifted by −10 and −8 frames, retaining 144. With fixed prior
medians 147 and 150 the two assignment costs changed from 47/47
to 9/3. Only one of five recovered 5560/5561 cases was strictly
correct. All four 5560/5727 and the one 5130/5561 case retained
strict success. Group composition and repeated dates limit inference.

## Replay

Use the original S07 audio, [#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
and the namefour, nameref and namedaypool outputs in the same
experiments directory. Original inputs derive from Paradise et al.
and DSWP [S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues). Python 3.11.6 with
NumPy 2.3.5. All inputs are digest checked. The verifier independently
recalculates shifted lags with full correlations. From repository root

```bash
set -eo pipefail
tmp=$(mktemp -d)
e=experiments
a="$tmp/anchors.csv"
curl -fsSL "https://raw.githubusercontent.com/alitsvin/whales2human/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$a"
q=$e/id-nameref-decisions.csv
p=$e/id-namedaypool-peaks.csv
python3 -IB "$e/id_namechain.py" ../inputs "$a" "$e/id-namefour-seconds.csv" "$q" "$p" "$e/id-namedaypool-decisions.csv" | cmp - "$e/id-namechain-results.txt"
python3 -IB "$e/id_namechain_check.py" ../inputs "$a" "$q" "$p"
git diff --exit-code -- experiments/id-namechain-*.csv
```
