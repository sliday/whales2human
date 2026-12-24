# Tapering raised false issues on missing names from 18 to 35

T-2205 · @alitsvin with Codex · [Plan 0af9f8491](id-taper-plan.md) · [Code](id_taper.py) · [Scores and decisions](id-taper-decisions.csv) · [Date results](id-taper-results.txt)

**Retain the rectangular control for this comparison.** At the .80
threshold, the taper lost seven original hits and gained nineteen.
It retained 132/139 (94.96%) of the original hits and nearly doubled
false issues on deliberately missing names. In particular, with 5560
hidden the verifier issued 5561 on 20 of those trials, up from six.
The taper failed the preservation screen before shifting any query.

## Original cuts

| Representation and policy | Issued | Missing named / 190 | Known correct / wrong / withheld of 393 | Original hits lost / new |
|---|---:|---:|---:|---:|
| Rectangular .80 |161|18|139 / 4 / 250|0 / 0|
| Tukey .80 |187|35|151 / 1 / 241|7 / 19|
| Tukey matched |161|22|138 / 1 / 254|13 / 12|

Matching volume left four additional false issues on missing labels.
With potentially overlapping query clips excluded, the rectangular
verifier gave 15/164 false issues and 133/337 hits. At .80 the taper
gave 28 false issues and 142 hits. Matching 152 issues gave 17 false
issues and 134 hits but lost 12 original hits.

## Apply ±22 samples at query time

For each policy, compare each shifted decision to the same model
and policy at zero shift. The union counts each trial only once
across the two directions. Counts in parentheses are distinct clips.
The two hit-loss columns use each row's own unshifted hits.

| Cases | Policy | Changed in either direction | Hits lost −22 | Hits lost +22 |
|---|---|---:|---:|---:|
| All 583 | Rectangular .80 |42 (31)|7|5|
| All 583 | Tukey .80 |37 (28)|4|4|
| All 583 | Rectangular matched |42 (31)|8|5|
| All 583 | Tukey matched |39 (32)|8|5|
| Isolated 501 | Rectangular .80 |37 (27)|7|4|
| Isolated 501 | Tukey .80 |32 (23)|3|2|
| Isolated 501 | Rectangular matched |35 (25)|7|3|
| Isolated 501 | Tukey matched |33 (27)|8|8|

At matched volume the taper changed fewer decisions but affected
more distinct clips. Dropping February 17 left 35 changes for each
representation on all remaining trials. With ambiguous queries
excluded the same omission gave 28 rectangular changes versus 29
tapered. Hence the apparent stabilization also failed the omission
check. Repeated masks and shared audio make these paired diagnostics
dependent.

## Method

Reproduced [#2203](https://github.com/DenisSergeevitch/whales2human/pull/2203)
rectangular decisions at all three placements. Subtract each cut's
mean, apply the 441-point symmetric Tukey window with alpha .10 and
recompute autocorrelation profile and peak. This sets the outer
samples to zero and reaches full weight 22 samples in from each end.
Keep all nine timing entries unchanged. Fit the component-weighted
verifier separately for each representation and each of the 15
single exclusions with whole dates held out, including future gallery
dates. Shift only the query cuts by approximately half a millisecond
in either direction. No alternative taper was screened.

Match each date and exclusion to its original rectangular .80
unshifted issue count by ranking unique winners across all statuses.
Recompute quotas after excluding ambiguous queries as in #2203.
No boundary ties or shortages occurred. These rankings can issue
below .80 and require batch information. The shifts are artificial
and the catalogue cannot verify actual emitters.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11 with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use [#1399 inputs](id-pulse.md#replay) and the committed
[features](id-pooledlag-features.csv). Save the
[edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv),
[anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
and [#2203 decisions](https://github.com/alitsvin/whales2human/blob/497e2e83a13caf02f9c3aa07ebfd36b31940b4fa/experiments/id-markoffset-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_taper.py ../inputs ../inputs/id-markoffset-decisions.csv \
  | cmp - experiments/id-taper-results.txt
git diff --exit-code -- experiments/id-taper-decisions.csv
```
