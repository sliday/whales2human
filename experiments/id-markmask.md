# T-2147. Remove shared pulse measurements while preserving every clip

[Plan af9bb2e75](id-markmask-plan.md) · [Decision rows](id-markmask-decisions.csv) · [Draws and omissions](id-markmask-scores.csv) · [Summary](id-markmask-results.txt)

**The narrow one-name screen passed.** Removing shared pulse windows
increased false assignments when two names were absent and when only
earlier days were available for enrollment.

## Intervention

[#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
found 19 pairs of identical windows with different catalog names.
Here the mask reads only the clip grouping, recording day, matched
sample positions and PCM. For each of nine days, grouping the bytes
independently within that date reproduced every membership. No
future date is needed. Identification is offline at day's end,
because the same day may contain later clips. The 231 selected
clips and [#1399](id-pulse.md) anchors depend on prior catalog
alignment. This conditions on supplied timings and eligibility.

For each matched anchor compare all 441 samples from 88 before it
to 352 after it. Exclude every nonconstant duplicate across clips
on the same date from the mean autocorrelation only. Keep the nine
normalized timing coordinates, all reference and query clips, all
dates and the threshold. Compute the 30 profile bins and maximum lag
on the retained curves. The unmasked features match [#1754](id-pooledlag.md)
within 1e-12. Of 1,275 marks, 38 in 30 five-mark clips are masked.
Twenty-four lose one, four lose two and two lose three.

For clips 117 and 147 three alternative unique marks do not exist.
Hold these exact removals fixed in all 99 control draws and sample
the same number of other marks without replacement in the 28 remaining
affected clips. The controls compare mark choice on these 28 only.
Report separate masks for the two and the 28. Never infer source
mislabeling from the mere fact of window equality.

## Masked names

Reuse the [#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
component-weighted verifier, .80 threshold and six held dates. Each
fit excludes the entire held day and all examples of the masked names.
Apply the audio rule before splitting each day into catalog and
withheld names. An excluded clip can therefore trigger masking
of an identical window in a retained crop. No excluded label enters
a feature. Average trials within connected component separately for
missing and enrolled, then weight components equally. Rates below
are block-weighted, counts include repeated trials. Precision is
conditional on enrollment.

| Mask | False on missing | Enrolled hits | Wrong enrolled | False rate | Correct coverage | Precision |
|---|---:|---:|---:|---:|---:|---:|
| One, unchanged |18/190|139/393|4|9.72%|40.28%|94.69%|
| One, shared removed |15/190|138/393|3|8.33%|40.34%|95.09%|
| One, two clips only |18/190|138/393|3|9.72%|40.16%|95.07%|
| One, other 28 only |16/190|137/393|3|8.68%|39.64%|95.01%|
| Both, unchanged |43/111|68/79|0|40.48%|86.76%|100%|
| Both, shared removed |54/111|68/79|0|49.29%|86.76%|100%|

The one-name test met its pooled screen. Correct coverage increased
slightly by block despite losing one hit by trial. The false rate
decreased after every date omission but reached 10.26% without
February 18. Only 1/99 controls matched or improved both the false
rate and coverage. That joint count is descriptive. In the
[post-score breakdown](id-markmask-margins.txt), 34/99 matched or
improved false rate alone, 8/99 coverage and 68/99 precision.
The control median was 16 false, 135 hits and two wrong.

Hiding 5560 and 5561 together reversed the direction after every
date omission. All 99 controls did at least as well on false rate
and 37/99 on both false rate and coverage. The median was 41 false
and 67 hits. Removing only the two difficult clips' shared marks
left the aggregate scores unchanged from baseline for this mask.
The other 28 alone reproduced the aggregate change.

## Earlier dates only

Use [#1538 chronological](id-verifier-transfer.md) with equal clip
weights and no artificial name removal on each of seven days from
February 1 onward. Train only on strictly earlier dates. The two
January dates lack sufficient training history. Raw clip results
are a separate stress test with different fitting weights.

| Mask | False / absent | Hits / enrolled | Wrong enrolled | Precision |
|---|---:|---:|---:|---:|
| Unchanged |8/12|32/132|2|94.12%|
| Shared removed |9/12|33/132|4|89.19%|
| Two only |8/12|32/132|3|91.43%|
| Other 28 only |8/12|32/132|3|91.43%|

All absences were 5130 on February 1. The extra correct answer
occurred February 3. February 18 alone contributed 27 correct under
both rules. All 99 controls matched or improved the false rate and
none matched the exact mask's hit count. Two additional wrong answers
pushed enrolled precision below 90%. The one-name gain offers
insufficient support for deploying this filter. A useful next test
would separate reference masking from query masking, with decision
thresholds fixed and calibration days separate from evaluation.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Optional raw extraction requires [#1399 inputs](id-pulse.md#replay)
and the [#2144 anchor CSV](https://github.com/alitsvin/whales2human/blob/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments/id-sharedmarks-anchors.csv)
in the second argument directory. Scoring uses [alternative profiles](id-markmask-features.csv),
[#1754](id-pooledlag-features.csv) and [#2141 files](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments)
id_pcmfolds.py and id-pcmfolds-edges.csv from the supplied directory,
checked by SHA-256 and executed in a temporary directory.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_markmask_raw.py ../inputs ../research-id-sharedmarks/experiments
python3 -IB experiments/id_markmask.py ../research-id-pcmfolds/experiments > ../marks.txt
cmp ../marks.txt experiments/id-markmask-results.txt
python3 -IB experiments/id_markmask_margins.py > ../margins.txt
cmp ../margins.txt experiments/id-markmask-margins.txt
git diff --exit-code -- 'experiments/id-markmask*.csv'
```

In the score CSV a date denotes a held-day deletion for one and pair,
an individual test day for forward. Undefined ratios appear as nan.
