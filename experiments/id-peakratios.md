# Relative timing of three peaks reduced accuracy on two adult labels

[T-2120](https://github.com/DenisSergeevitch/whales2human/pull/2120) · [Plan a60f8ada2](id-peakratios-plan.md) · [Counts by date and name](id-peakratios-results.txt)

**Retire the added ratio distance.** On the same two held dates as
[#2114](https://github.com/DenisSergeevitch/whales2human/pull/2114),
adding two ratios to [#1802](id-tailgate.md) reduced correct catalogue
matches from 44 to 41 out of 61. February 3 stayed at 19/23 for 5560
and 14/22 for 5561. On February 17, 5560 fell from 7/12 to 4/12 and
5561 stayed at 4/4. The balanced gains after dropping one date were
−12.5 and 0 percentage points. Using only ratios recovered just one of
35 clips for 5560.

| Filter applied to enrollment and test | Train / test | Base | Add ratios | Add early ratios | Add absolute lags | Ratios only |
|---|---:|---:|---:|---:|---:|---:|
| All |41 / 61|76.14%|69.89%|71.18%|72.97%|52.08%|
| No flagged shared audio |20 / 27|75.43%|77.92%|82.58%|74.13%|50.00%|
| 1+1+3 |17 / 33|91.83%|85.58%|70.99%|83.49%|43.75%|
| Both filters |8 / 15|90.00%|62.50%|75.00%|75.00%|50.00%|

Each date weights recall equally over labels and contributes half the
score. Enrollment uses only January 23, 2005. After excluding shared
audio, the small gain fell short of the earlier-window control. The
earlier cut can contain other sounds. The algorithm always selects three
separated lags even if the secondary peaks are weak. Reflections, channel
effects and noise can produce such peaks. Two reused dates with partly
acoustic labels cannot establish anatomy, caller identity, recognition
of unknown animals or a listener response. Independent source and
propagation measurements would be needed to interpret secondary peaks.

## Replay

From repository root use Python 3.11 and the standard library with
the [535 derived rows](id-peakratios-lags.csv) and [#1754 profiles](id-pooledlag.md#replay).
Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.

~~~sh
python3 -IB experiments/id_peakratios.py | cmp - experiments/id-peakratios-results.txt
~~~

For regeneration follow [#1399](id-pulse.md#replay) for S01 and S07
clips 1–362. Tested with NumPy 2.4.6, SciPy 1.17.1 and scikit-learn
1.7.2. The historical runner also fits unrelated models. Only anchors
and the absolute autocorrelation extractor enter the lag table. For each
of 102 clips check the peak on the mean curve against x39.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -IB -W ignore::FutureWarning experiments/id_peakratios_raw.py ../inputs
git diff --exit-code -- experiments/id-peakratios-lags.csv
~~~

## Independent check

A second implementation uses NumPy 2.3.5 and SciPy 1.17.1 to recompute
the [four paired comparisons](id-peakratios-check.txt) from the same
measurements. Separate regeneration from the original WAVs reproduced
the derived table byte for byte. The comparisons share recordings.

~~~sh
python3 -IB experiments/id_peakratios_check.py | cmp - experiments/id-peakratios-check.txt
~~~
