# Seven-mark ranking transferred, but both rules exceeded 10% proposal error

T-2172 · @alitsvin with Codex · [Plan 621c35e2c](id-riskmono-plan.md) · [Code](id_riskmono.py) · [Decisions](id-riskmono-decisions.csv) · [All date results](id-riskmono-results.txt)

**Both frozen rules failed the primary screen.** On 67 mono windows
from 2005, the S04-trained model made three errors in 26 proposals
(11.54%) and the Remote-trained model made two in 18 (11.11%).
Remote also fell below the 20-proposal minimum. These are observed
proportions on a small, repeatedly studied sample. Neither model
predicts an animal's name.

| Training | Issued / 67 | Correct / 35 two-row cases | False splits / 31 single rows | Calls on 3+ | Raw spectrum / level correct | Within-date spectrum / level correct |
|---|---:|---:|---:|---:|---:|---:|
| S04 |26|23|2|1/1|13 / 9|19 / 11|
| Remote |18|16|1|1/1|10 / 7|14 / 10|

All issued two-row splits were correct. The last two columns match
proposal volumes globally and separately on each date, using the raw
fraction of variance explained by a spectral or log RMS partition.
These retrospective rankings use the test budget. Both models beat
both rankings by more than five precision points at each budget
definition. The global lead remained positive under every date omission.

## Cross-date sensitivity

| 2005 date | One / two / more rows | S04 correct / issued | Remote correct / issued |
|---|---:|---:|---:|
| Jan 23 |14 / 12 / 0|6/6|4/4|
| Feb 1 |0 / 6 / 0|5/5|5/5|
| Feb 2 |0 / 2 / 0|1/1|0/0|
| Feb 3 |0 / 12 / 1|10/11|6/7|
| Feb 7 |5 / 2 / 0|0/0|0/0|
| Feb 17 |3 / 1 / 0|1/2|1/2|
| Feb 18 |9 / 0 / 0|0/1|0/0|

Zero proposals give undefined precision. Dropping one date at a time
left S04 proposal error at 8.00–15.00% and Remote at 6.25–15.38%.
Removing Jan 23 raised S04 single-row false splits to 2/17 (11.76%).
On just the three dates with both single and double rows, S04
recovered 7/15 doubles with eight proposals, Remote 5/15 with six.
One of 22 single rows was split by each rule. Restricting to 62 trials
entirely available in a single crop gave 22/24 and 15/16 correct.
The date imbalance and small denominators limit any generalization.

## Row labels and catalogue labels sometimes disagree

In component 59 two rows shared one catalogue label. The raw spectral
split matched the rows but neither model issued it. Component 226
contained three rows carrying two labels. Both models issued the grouping
that matched the two labels. This counted as a primary error. Replacing
rows by catalogue labels gives 24/26 and 17/18 correct with 2/32 and
1/32 single-label calls. A single case changes the pooled verdict on the
10% error criterion. This does not resolve who produced the sounds.

[Control plan e49d4ed34](id-riskmono-control-plan.md) · [Code](id_riskmono_control.py) · [Results](id-riskmono-control.txt).
Removing both discrepant cases gave 23/25 and 16/17 correct. Separately,
dropping all 11 components touching any repeated anchor window anywhere
left 56 trials across six dates. S04 got 15/17 right versus 7 and 6
for the raw rankings, Remote 12/13 versus 6 and 5. This stricter check
retains a ranking gain but loses substantial coverage.

## Method and limits

Use [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
transitive clocks and matched marks. The [support script](id_riskmono_support.py)
checks continuous coverage and exact PCM agreement across all overlapping
crops on each candidate span. Of 173 components, 101 lacked seven
isolated marks after excluding repeated cuts and marks within 10 ms
of another. Keep the first qualifying sequence per component before
excluding five clipped cases. [Support CSV](id-riskmono-support.csv)
times use the component clock, whose origin can fall after some marks.
[Counts](id-riskmono-support.txt) show how many components could
supply each row count with arbitrary starting positions. Shifted,
partial or transformed copies could escape these checks.

Apply both full [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
models with their original scaling, coefficients and inclusive thresholds
(0.6386461593711293 S04, 0.7195215232941661 Remote). The code first
reproduces all 537 cross-corpus probabilities to 1e-12 and exact decisions.
Use 441 samples at 44.1 kHz from 88 before each anchor, demean, Hann
taper, then unit-normalized 3–20 kHz FFT magnitudes. Minimize within-group
squared deviations over 63 unordered nonempty splits. The model sees
only explained spectral fraction, centroid distance, gap to the second
minimum and agreement with the unique log RMS split. Input reversal
checks feature and partition invariance. Masks in the decisions CSV
are chronological with first mark set to 1. Crop IDs locate the cuts.
No ID, time, order or date is a model input. Selection still depends
on annotations and an existing acoustic alignment.

## Replay

Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. and DSWP [S07](../SOURCES.md#s07-wham-clips). Use the
[pinned anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
and [frozen model table](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv).
Python 3.11 with NumPy and SciPy.

```sh
set -eo pipefail
anchors=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
ref=../research-id-partitionrisk/experiments/id-partitionrisk-decisions.csv
python3 -IB experiments/id_riskmono_support.py ../inputs "$anchors" | cmp - experiments/id-riskmono-support.txt
python3 -IB experiments/id_riskmono.py ../inputs "$ref" "$anchors" | cmp - experiments/id-riskmono-results.txt
python3 -IB experiments/id_riskmono_control.py "$anchors" | cmp - experiments/id-riskmono-control.txt
git diff --exit-code -- experiments/id-riskmono-support.csv experiments/id-riskmono-decisions.csv
```
