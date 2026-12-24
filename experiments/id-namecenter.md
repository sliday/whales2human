# Local peak refinement preserved fourteen strict orders but reversed one tie

[Plan](id-namecenter-plan.md) · [Window positions](id-namecenter-marks.csv) · [Pair decisions](id-namecenter-decisions.csv) · [Date and pair results](id-namecenter-results.txt)

Post hoc supplement to namebias. The annotations, both groups and
both names were supplied. Every original query cut could be moved
independently to the largest absolute filtered sample within ±88
frames. **All 14 strict lag successes remained.** Five ties remained
ties. The sixth, 211:1, reversed as in #2296. No level decision changed.

|Set|Seconds|Lag before, correct / tie / reversed|Lag after|Higher RMS after|
|---|---:|---|---|---|
|All|20|14 / 6 / 0|14 / 5 / 1|13 / 0 / 7|
|Previously detected in full|10|6 / 4 / 0|6 / 3 / 1|8 / 0 / 2|
|Previously incomplete|10|8 / 2 / 0|8 / 2 / 0|5 / 0 / 5|
|5560 / 5561|14|8 / 6 / 0|8 / 5 / 1|8 / 0 / 6|
|5130 / 5561|2|2 / 0 / 0|2 / 0 / 0|2 / 0 / 0|
|5560 / 5727|4|4 / 0 / 0|4 / 0 / 0|3 / 0 / 1|

Lag credit with half ties moved from 85% to 82.5%, RMS stayed at
65%. With equal weight per component lag moved from 84.7% to 81.9%
and RMS stayed at 61.1%. On the ten fully detected inputs, refined
lag scored 75% against 80% for RMS. Only February 3 changed.
All eight strict successes on previously incomplete inputs rely
on supplied anchors. Removing the rank condition does not solve
the detection problem.

## Position check

All 80 cuts were available in their original contributing clips.
There were no ties, boundary truncations or abstentions. Displacements
ranged from −88 to +69 frames, median absolute displacement seven.
One cut reached the search edge (component 240, clip 259).
Of 55 previously detected marks, 54 retained the same position.
The exception was in an incomplete quartet, 218:1 clip 236.
Its rank-free choice at local frame 57239 differed from 57321.
All 40 previously complete positions and all ten decisions matched.

## Replay

The input grid and gallery come from [#2296](https://github.com/DenisSergeevitch/whales2human/pull/2296),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).
The same earlier reference medians as namebias stay fixed. These
are annotation-guided shifts on reused crops with unknown physical
sources. Python 3.11.6 with NumPy 2.3.5 and SciPy 1.17.1. Put the
S07 directory under INPUT. All inputs are digest checked.

```sh
set -eu
d=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
a="$d/anchors.csv"
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$a"
for key in nameref-decisions namedaypool-peaks namechain-decisions namechain-marks
do
  curl -fsSL "$base/7eec8b9a7271ecbbabbf53e8c1600e4131c33bc6/experiments/id-$key.csv" -o "$d/id-$key.csv"
done
python -IB experiments/id_namecenter.py INPUT "$a" "$d" experiments/id-namebias-decisions.csv | cmp - experiments/id-namecenter-results.txt
python -IB experiments/id_namecenter_check.py INPUT "$a"
git diff --exit-code -- experiments/id-namecenter-*.csv
```

The check independently splices PCM bytes, chooses scalar maxima
and recalculates both group features with direct dot products.
