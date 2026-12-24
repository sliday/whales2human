# Spectral change did not improve balanced caller agreement

[T-2119](https://github.com/DenisSergeevitch/whales2human/pull/2119) ·
[Plan 478630365](id-spectralpath-plan.md) · [Results by label and date](id-spectralpath-results.txt) · [Features](id-spectralpath-features.csv)

**The planned improvement failed.** Adding the signed change from
the first two clicks to the last two raised pooled hits from 44/61
to 45/61 while reducing balanced accuracy from 76.14% to 74.06%.
On February 3 both methods recovered 19/23 for 5560 and 14/22 for
5561. On February 17 hits rose from 7/12 to 9/12 for 5560 and fell
from 4/4 to 3/4 for 5561. Averaging recall equally over names and
then days gives gains of zero and −4.17 points on the two dates
individually. Motion alone scored 50.68%.

| Refitted panel | Enroll / test | #1802 | Add motion | Add median spectrum | Add earlier motion |
|---|---:|---:|---:|---:|---:|
| All |41 / 61|76.14%|74.06%|75.15%|66.77%|
| No flagged shared audio |20 / 27|75.43%|65.80%|77.00%|62.82%|
| 1+1+3 |17 / 33|91.83%|91.83%|83.49%|87.66%|
| Both filters |8 / 15|90.00%|65.00%|85.00%|85.00%|

On 1+1+3 alone the two days moved in opposite directions by 8.33
points. With both filters only one 5561 example remained on February
17. The earlier control uses samples 30 ms before each click, which
may contain other sounds. Channel changes, source angle and overlapping
calls could affect the measured trajectory. Enrollment uses January 23
2005 only. All dates were previously studied and catalogue labels can
reflect acoustic evidence. This closed choice cannot verify individual
identity, unfamiliar callers or what a listener heard.

## Replay

From repository root use the [#1754 profiles](id-pooledlag.md#replay)
and feature table. Columns d0–5, m0–5 and e0–5 are aligned changes,
median log band fractions and earlier changes in ascending frequency.
Python 3.11 standard library suffices for scoring.

~~~sh
python3 -IB experiments/id_spectralpath.py | cmp - experiments/id-spectralpath-results.txt
~~~

For regeneration follow [#1399](id-pulse.md#replay) for Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and DSWP
[S07](../SOURCES.md#s07-wham-clips), clips 1–362, CC BY 4.0.
Tested with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Only matched anchors and audio enter the extraction. The historical
scripts run unrelated classifiers. All 102 median spectra must match
[#1395](id-waveform.md) within absolute tolerance 1e-12.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -IB -W ignore::FutureWarning experiments/id_spectralpath_raw.py ../inputs
git diff --exit-code -- experiments/id-spectralpath-features.csv
~~~

## Independent check

A second implementation uses NumPy 2.3.5 and SciPy 1.17.1 to recompute
the [four paired comparisons](id-spectralpath-check.txt) from the same
measurements. Separate regeneration from the original WAVs reproduced
the derived table byte for byte. The comparisons share recordings.

~~~sh
python3 -IB experiments/id_spectralpath_check.py | cmp - experiments/id-spectralpath-check.txt
~~~
