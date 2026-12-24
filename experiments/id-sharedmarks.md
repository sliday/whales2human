# T-2144. Nineteen identical click windows contribute to two names each

[Plan 951d73c79](id-sharedmarks-plan.md) · [Anchors](id-sharedmarks-anchors.csv) · [Pairs](id-sharedmarks-pairs.csv) · [Audit](id-sharedmarks-results.txt)

**Confirmed feature reuse within days.** In the 231 labelled clips,
38 of 1,275 matched anchor occurrences share an identical nonconstant
441-sample window with another name. All 19 pairs align exactly at
the same anchor on a common audio clock. None crosses a date. This
identifies repeated input to a classifier. It cannot establish
whether one whale or several contributed to that sound, or which
catalog assignments are correct.

## Audio audit

The [#1399](id-pulse.md) extractor uses samples [−88,353) relative
to each matched mark at 44.1 kHz. We reconstructed clocks from
[#1519](id-joint.md) across all 362 crops. Require a unique shift
from an exact nonconstant 1102-sample block aligned in either crop
and exact agreement over the full intersection of at least 2205
samples. Require consistent shifts on every path. Among labelled
clips this yields 173 components, 76 within-component crop pairs,
64 with different names. The stricter overlap length and paths
through unlabelled crops distinguish this clock from the looser
[#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
reference weighting graph. Checking all 441-sample windows directly
by PCM bytes also catches repeats missed by clock construction.
All windows vary and 1,256 are distinct.

| Label | Reused / matched marks | Affected / labelled clips |
|---|---:|---:|
| 5130 |4/80|4/16|
| 5560 |17/460|13/84|
| 5561 |16/260|12/52|
| 5703 |0/324|0/49|
| 5727 |1/151|1/30|

Fifteen crop pairs account for the 19 ties. Four ties fell on
January 23, two each on February 1 and 2, and eleven on February 3.
Three other cross-label pairs of
marks were 229, 268 and 286 samples apart on February 3, sharing
only part of the window. Clip 342 has a two-sample overlap within
one row. None of these partial matches triggered exclusions. For
5130 the four affected crops are 194, 196, 207 and 208.

## What changes in verification?

[Decisions](id-sharedmarks-decisions.csv) · [Omissions and rates](id-sharedmarks-refit.txt)

Remove both entire clips at each collision from training. Retain
the #2141 folds, component IDs, refitting, pooling and .80 threshold.
Each held date stays out. Each row below scores **all** test queries.
Raw counts include dependent trials. Rates weight components equally
within missing and retained strata after averaging within component.
Pair hides both 5560 and 5561. Coverage counts correct names per
retained trial. Precision applies only where the true ID is enrolled.

| Mask and fit | Missing issued | Retained hit | Wrong | False rate | Coverage | Precision |
|---|---:|---:|---:|---:|---:|---:|
| One original |20/190|143/393|2|10.59%|40.88%|96.71%|
| One weighted |18/190|139/393|4|9.72%|40.28%|94.69%|
| One original after removal |29/190|151/393|5|15.63%|42.69%|94.61%|
| One weighted after removal |30/190|152/393|6|15.97%|42.81%|93.20%|
| Pair original |43/111|67/79|0|40.48%|85.29%|100%|
| Pair weighted |43/111|68/79|0|40.48%|86.76%|100%|
| Pair original after removal |68/111|70/79|0|62.02%|88.73%|100%|
| Pair weighted after removal |65/111|70/79|0|59.64%|88.73%|100%|

The one-name weighting advantage disappears after removal. Weighted
false rates tie the original when omitting February 7 and exceed it
on each other date deletion. All exceed the 10% limit. Restricting
to unaffected queries gives 15→26 false assignments among 168 masked
queries (9.19%→15.44%) with weighting. In the paired mask this
becomes 37→54 among 90 (41.33%→61.33%). Removing references uses
labels of hidden clips to flag overlaps. This is diagnostic only.

## Sensitivity of the 5130 gallery

The [post-audit grid](id-sharedmarks-grid-plan.md) uses each of ten
surviving February 1 clips with both surviving February 2 clips.
With the paired mask, false rates range from 24.40% to 58.21% after
removal, or 24.67% to 60.67% on unaffected queries. Each span remains
above 20 percentage points on all date deletions. The same ten sets
with the other labels intact gave 36.90% to 64.17% on all queries.
No selection passed. A single surviving February 2 combination cannot
separate the two reference dates' contributions.

## Control for simply losing examples

[Control plan ad2142641](id-sharedmarks-control-plan.md) · [Results](id-sharedmarks-control.txt).
The 199 draws retained the same number per reference date and name,
using the same uniform keys across folds. Each uses the weighted
model. The one-name false rate after dropping collision clips was
matched or exceeded by 50 draws on all queries and 49 on unaffected
queries. For the paired mask these counts fell to 3 and 4. Only the
paired mask met the exploratory rarity threshold. Median correct
counts were 145 of 393 for one hidden name and 67 of 79 for two,
compared with 152 and 70 after collision removal. With unaffected
queries only, medians were 139 of 345 and 66 of 78, compared with
147 and 69 after removal. Rates are sensitive
to the particular training examples removed. Each excluded crop
also takes its timing features and all its other clicks with it.
This cannot isolate the effect of the duplicated pulse. A useful
next check would remove only shared pulse windows while preserving
every crop and its timing.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. The
first command below after the exports is optional. It rebuilds integer
marks and anonymous window equality classes from [#1399 inputs](id-pulse.md#replay).
The CSV contains no waveform samples. For the refits point REF at
the [pinned #2141 experiments](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments)
directory containing id_pcmfolds.py and id-pcmfolds-edges.csv.
The script verifies both hashes and runs in a temporary directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export REF=../research-id-pcmfolds/experiments
python3 -IB -W ignore::FutureWarning experiments/id_sharedmarks_raw.py ../inputs
python3 -IB experiments/id_sharedmarks.py > ../audit.txt
cmp ../audit.txt experiments/id-sharedmarks-results.txt
python3 -IB experiments/id_sharedmarks_refit.py "$REF" > ../refit.txt
cmp ../refit.txt experiments/id-sharedmarks-refit.txt
python3 -IB experiments/id_sharedmarks_control.py "$REF" > ../control.txt
cmp ../control.txt experiments/id-sharedmarks-control.txt
git diff --exit-code -- 'experiments/id-sharedmarks*.csv'
```
