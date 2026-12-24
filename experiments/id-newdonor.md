# Original timing and direction did not reliably predict fragmentation of unseen donors

[Plan](id-newdonor-plan.md) · [Held predictions](id-newdonor-predictions.csv)
· [Dates, donor files and exclusions](id-newdonor-results.csv)

**The planned improvement failed.** On new donor recordings,
adding four original train measurements reduced Brier loss by .0073,
below the .01 target. Weighting host dates equally reversed the
direction. This is a different test from #2236, which used previous
outcomes of the same inserted waveform. It cannot establish
generalization to unseen animals.

## Design

All 150 insertions joined to exactly one of the 8,719 source rows
using donor file and train number. The original train click count
differed from the number inserted in 69 cases. Use only original
source measurements plus the planned gain. A positive means at least
two qualifying fragments. Absence of a qualifying fragment counts
as negative.

For each query hold out both the donor and host dates from training
in both roles. No date intersection remained in any fold. All nine
SAV4 insertions lost same-device support and are excluded from
both fits. The remaining 141 involve 85 donor trains, 60 donor
recordings, 18 donor dates and 39 background dates. At least
26 same-recorder donor files on nine dates remained for BLE3 and
six files on four dates for BLE4.

Both logistic fits use requested gain indicators, recorder,
log original click count and log original span. The expanded fit
adds the regular interval fraction, log median regular interval,
log(1 + drift in degrees) and log(1 + angular click error in degrees).
Each training donor file gets unit total weight. Standardization
uses training rows only. Penalize each non-intercept coefficient
by half its square. No tuning. Average squared error equally over
the five gains per planting, then plantings within donor file,
files within donor date and dates equally.

| Scope | Plantings | Baseline | Expanded |
|---|---:|---:|---:|
| All BLE | 141 | .1733 | .1660 |
| BLE3 | 91 | .1824 | .1757 |
| BLE4 | 50 | .1551 | .1466 |
| Equal host dates | 141 | .1841 | .1886 |

| Gain, dB | Baseline | Expanded |
|---|---:|---:|
| 12 | .1670 | .1691 |
| 15 | .1788 | .1743 |
| 18 | .1689 | .1553 |
| 22 | .1898 | .1732 |
| 26 | .1620 | .1583 |

Under the original weighting, gain remained positive after removing
each donor date (.0036–.0094), donor file (.0034–.0112), or host
date (.0038–.0117) from scoring. Individually, only 10 of 18 donor
dates and 32 of 60 donor files improved. Excluding one host date
retains donor balancing. Reweighting all hosts by background date
changes the estimand and favored the baseline. This instability,
repeated donors and related encounters limit inference. The source
procedure selected loud previously tracked donors. No result here
describes natural fragmentation rates.

## Replay

Credit @yesetsissenov's #1857
[source trains](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/trains.csv)
and [plantings](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/planted.csv),
[UNH and JASCO ADEON](https://doi.org/10.25921/0ysj-0c90)
and [Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2).
Use those two CSVs as trains.csv and trains-planted.csv under
../inputs/pr1857 with Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.

```sh
python3 -IB experiments/id_newdonor.py ../inputs/pr1857
```

The program verifies both digests. A separate BFGS optimization on
explicit training subsets reproduced all 1,410 predicted probabilities
within 1.2 × 10⁻⁸. In results, day and donor refer to donor date and
file. Hostday rows weight plantings equally on the indicated date.
Omission rows retain primary weighting. The table contains dependent
observations, with no rowwise significance test.

[Post hoc weighting diagnostic](id-newdonor-weights.md) traces much of the reversal to repeated inserts from June 7, 2020.
