# Per-click lag distributions lost ground on both later dates

[T-2115](https://github.com/DenisSergeevitch/whales2human/pull/2115) · [Plan e25e393a9 and early check 5744a16fc](id-microtime-plan.md) · [Counts by label](id-microtime-results.txt) · [Independent count](id-microtime-check.txt)

**Retire this distribution rule.** With 41 enrollment clips from
January 23, 2005, the [#1802](id-tailgate.md) cost recovered 44/61
later catalogue labels. Replacing the distance between two dominant
peaks with a distance between the distributions of individual click
peaks recovered 27/61. For 5560, hits fell from 19/23 to 4/23 on
February 3 and from 7/12 to 3/12 on February 17. For 5561 they rose
from 14/22 to 16/22 and stayed at 4/4. The balanced gains were
−28.06 and −16.67 points, each also the effect when omitting the
other day.

| Refitted subset | Enroll / test | Original | Distribution | Refined mean-curve peak | Median click peak | Early distribution |
|---|---:|---:|---:|---:|---:|---:|
| All |41 / 61|76.14%|53.78%|78.23%|76.10%|59.00%|
| No flagged shared audio |20 / 27|75.43%|71.48%|67.69%|73.05%|56.55%|
| 1+1+3 |17 / 33|91.83%|70.99%|93.91%|85.58%|89.90%|
| Both filters |8 / 15|90.00%|60.00%|90.00%|90.00%|58.75%|

Each date weights recall equally over names and receives half the total
weight. The distribution results were identical in aggregate using
integer and interpolated peaks. Both waveform profile terms stay fixed
even for the early-window check. Refining the peak of the averaged
curve added one net hit overall but lost ground after overlap removal.
A single click's peak can reflect other paths or competing sources.
This test cannot tell whether an actual pulse spacing changed. Two
reused dates and partly acoustic labels cannot confirm caller identity,
listener behavior or performance on an unseen animal.

## Replay

Reuse the [#1754 profiles](id-pooledlag.md#replay) and 535 derived
[click peaks](id-microtime-peaks.csv) on 102 clips. Credit Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and DSWP
[S07](../SOURCES.md#s07-wham-clips), CC BY 4.0. Python 3.11 standard
library for scoring. The separate SciPy implementation recomputes
the primary comparison on all four panels from the same measurements.

~~~sh
python3 -IB experiments/id_microtime.py | cmp - experiments/id-microtime-results.txt
python3 -IB experiments/id_microtime_check.py | cmp - experiments/id-microtime-check.txt
~~~

For regeneration follow [#1399](id-pulse.md#replay) for S01 and
S07 clips 1–362. Tested with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn
1.7.2. The historical runner also computes unrelated classifier scores.
Only the click anchors and absolute autocorrelation extractor enter
the peak table. Every integer peak of the mean curve must match x39.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -IB -W ignore::FutureWarning experiments/id_microtime_raw.py ../inputs
git diff --exit-code -- experiments/id-microtime-peaks.csv
~~~
