# The seven strongest separated peaks preserved only five of 35 two-row sets

T-2175 · @alitsvin with Codex · [Plan 6b9ae9d39](id-sevensearch-plan.md) · [Code](id_sevensearch.py) · [Decisions](id-sevensearch-decisions.csv) · [Dates and omissions](id-sevensearch-results.txt)

**Both gates failed.** Of 67 preselected intervals, only 17 retained
all seven reference marks within 88 samples (about 2 ms), including
five of 35 two-row trials. Every lost correct proposal lacked at least
one reference mark. No complete set lost a previously correct proposal
through timing alone. This classification gives composition priority
when both mechanisms could matter.

| Frozen training | Given marks, correct / issued | Search, correct / issued | Original hits retained | Lost to incomplete set | Matched timing only, correct / issued |
|---|---:|---:|---:|---:|---:|
| S04 |23/26|4/29|17.39%|19|22/25|
| Remote |16/18|3/23|18.75%|13|14/16|

No new correct proposals appeared. Each gate split two of the 31
single-row trials. A search proposal counts as correct only if both
the full seven-mark set and its two-row partition match. Unlinked
peaks may be real sounds. The last column moves matched marks to
their detected positions, returning missing marks to their original
times. This retrospective diagnostic isolates timing with membership
fixed. Neither gate reached 80% retention or at most 10% proposal error.

## What was supplied

Reuse [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172)'s
67 windows. The number seven and rough endpoints are known. Round
the first and last time outward on a 50 ms grid, add 1,102 samples
at each end and 882 further samples for filtering. Use a single
continuous 44.1 kHz PCM array, checking coverage and identical bytes
on intersections across the #2144 component. The search sees only
audio. Filter forward and backward with a fourth-order 3–20 kHz
Butterworth bandpass, then greedily take the largest absolute local
maxima separated by more than 441 samples. All trials returned seven
picks without clipping. Score unfiltered 441-sample cuts at those
locations with both frozen #2167 gates. The script replays #2172
in a temporary directory, verifies decisions and probabilities
and checks that extracting from common PCM gives the original masks.

| Tolerance, samples | Marks / 469 | Complete / 67 | Complete two-row / 35 |
|---|---:|---:|---:|
|44|298|16|4|
|88|318|17|5|
|176|345|19|6|

At 88 samples, only 11 of the 151 extra picks matched other known
anchors. The 62 trials covered by a single crop retained 17 complete
sets and gave 4/25 and 3/19 correct. Omission of one date left
10.71–19.05% precision for S04 and 9.09–18.75% for Remote.
[The anchor procedure](id-pulse.md) already used acoustic detections
aligned to catalogue patterns. These checks measure recovery of those
selected positions on familiar recordings. They cannot establish
independent detection accuracy, source identity or actual click count.

## Loss trace

[Control plan 7559cd595](id-sevensearch-control-plan.md) · [Code](id_sevensearch_control.py) · [Counts](id-sevensearch-control.txt).
All 151 misses had some local maximum within 88 samples. In 135 the
seven slots filled before the strongest such maximum was considered.
In 16 it was suppressed by a nearby pick. A budget loss could also
have encountered suppression with more slots.

For each two-row case compare recovery in the row with lower median
reference RMS to the louder one. Averaging the two rates separately
over 35 cases gave 44.19% versus 73.81%. The louder row won 19 times,
lost eight and tied eight. The mean direction held after every date
omission. This uses the reference cuts to define loudness after scoring.

Increasing separation to over 50 ms left four complete sets and only
three correct proposals for each model, out of 26 and 22 issued.
51 reference sets already contain a gap at or below 50 ms. The longer
rule returned fewer than seven peaks in 26 intervals. It cannot
generally recover closely spaced targets.

## Replay

Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), Paradise
et al. and DSWP [S07](../SOURCES.md#s07-wham-clips). Tested with
Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1. Use pinned
[#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv),
[#2167 table](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv)
and [#2172 scripts and CSVs](https://github.com/alitsvin/whales2human/tree/9fc34e28d83dadafe42cc740570a792a81a4836a/experiments).
Input SHA-256 checks are in the scripts.

```sh
set -eo pipefail
anchors=../research-id-sharedmarks/experiments/id-sharedmarks-anchors.csv
ref=../research-id-partitionrisk/experiments/id-partitionrisk-decisions.csv
mono=../research-id-riskmono/experiments
python3 -IB experiments/id_sevensearch.py ../inputs "$ref" "$anchors" "$mono" | cmp - experiments/id-sevensearch-results.txt
python3 -IB experiments/id_sevensearch_control.py ../inputs "$ref" "$anchors" "$mono" | cmp - experiments/id-sevensearch-control.txt
git diff --exit-code -- experiments/id-sevensearch-decisions.csv
```
