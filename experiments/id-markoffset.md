# A half-millisecond shift in either direction changed 42 of 583 decisions

T-2203 · @alitsvin with Codex · [Plan 10b3c37b5](id-markoffset-plan.md) · [Coverage](id-markoffset-support.txt) · [Code](id_markoffset.py) · [Decisions](id-markoffset-decisions.csv) · [Date results and omissions](id-markoffset-results.txt)

**The planned stability screen failed.** Moving each query pulse cut
22 samples earlier lost seven of 139 original hits (5.036%) and gained
nine different hits. That narrowly exceeded the 5% loss limit.
Excluding potentially shared windows, earlier placement changed
26/501 decisions (5.19%) and increased false issues on missing
queries from 15 to 19 of 164 (+2.44 percentage points).

The union of both half-millisecond stresses affected **31 of 190
clips**. The 42 changed decisions count each clip and exclusion once.
A change includes switching between abstention and an issued name.
It does not necessarily mean a change in the assigned name or an error.

| Shift, samples | Changed / 583 | Distinct clips | Original hits lost / new hits | Missing named / 190 | Known correct / wrong / withheld of 393 |
|---|---:|---:|---:|---:|---:|
| 0 |0|0|0 / 0|18|139 / 4 / 250|
| −22 |29|23|7 / 9|21|141 / 5 / 247|
| +22 |24|19|5 / 6|18|140 / 2 / 251|
| −44 |46|35|14 / 10|19|135 / 6 / 252|
| +44 |40|28|12 / 11|19|138 / 3 / 252|

At −22, seven new issues on missing labels replaced four withdrawn
issues. Clip 122 changed from 5561 to 5727 with 5703 hidden, both
wrong. At +22 the unchanged total hides six new and six withdrawn
issues. Clip 318 moved from 5703 to the recorded label 5560 with
5561 hidden. These were the only direct name changes for each primary
direction. Diagnostic shifts of about one millisecond each lost at
least twelve original hits.

## Sensitivity

| Date in 2005 | Trials | Changes −22 / +22 | Missing issued −22 / +22 | Known wrong −22 / +22 |
|---|---:|---:|---:|---:|
| Jan 23 |312|17 / 13|10 / 9|0 / 0|
| Jan 26 |18|1 / 0|2 / 1|0 / 0|
| Feb 3 |141|7 / 5|6 / 4|1 / 1|
| Feb 7 |24|0 / 0|0 / 0|0 / 0|
| Feb 17 |32|4 / 6|3 / 4|4 / 1|
| Feb 18 |56|0 / 0|0 / 0|0 / 0|

The −22 screen failed after every date omission except January 23.
With ambiguous queries excluded, 37 of 501 decisions changed in
either direction (27 of 164 clips). Then −22 passed only after
dropping February 3. The +22 placement passed the pooled and
date-omission checks in both analyses. This does not justify choosing
a preferred offset on these familiar clips.

## What moved

Use the [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
component-weighted verifier with one date held out, future training
dates allowed. Hold all nine timing inputs fixed. For all anchors of
a query together shift only the 441-sample extraction window at
44.1 kHz. Average normalized absolute autocorrelation over pulses.
Recompute the bin maxima and earliest strongest lag as in
[#1399](id-pulse.md). Feed all views through the same fit for each
of 15 single omissions. Require a unique winner at .80. Reproduced
all 231 baseline feature vectors within 1e-12 and all original calls.
Compensating the origin after moving an anchor restored every original
sample array.

The [support audit](id_markoffset_support.py) checks all 6,375 cuts.
Exclude a query in the sensitivity analysis if its windows could overlap
another clip at any pair of placements on the aligned PCM clocks or
share exact bytes. This flags 34 gallery clips including 26 query
clips. The gallery remains unchanged. Undetected shared audio is
possible. Dependence across exclusions and common recordings limits
precision. These systematic shifts do not estimate how often anchors
are misplaced or verify the source of a click.

## Can the energy at the cut boundary predict the change?

A [nested date check](id-edgeenergy.md) tested whether the energy
leaving the original cut helped predict changes beyond the original
scores. It failed the directional controls. The energy measurement
did not consistently improve prediction in both directions.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use [#1399 inputs](id-pulse.md#replay), committed
[features](id-pooledlag-features.csv) and save
[edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv),
[anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
and [decisions](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_markoffset_support.py ../inputs | cmp - experiments/id-markoffset-support.txt
python3 -IB experiments/id_markoffset.py ../inputs | cmp - experiments/id-markoffset-results.txt
git diff --exit-code -- experiments/id-markoffset-decisions.csv
```
