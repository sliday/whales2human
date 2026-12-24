# Post hoc accounting for the change of sign

[Plan](id-newdonor-weights-plan.md) · [Date pairs](id-newdonor-weights-cells.csv)
· [Concentration](id-newdonor-weights-effective.csv) · [Omissions](id-newdonor-weights-omissions.csv)

**One donor date accounts for much of the shift.** Weighting by host
dates changed the estimated Brier gain by −.01174. Contributions from
June 7, 2020 donor recordings summed to −.00812. The two largest
individual contributions reuse train 1 of AMAR705.20200607T065956Z
on two otherwise sparsely represented background dates. The five
original predictions per planting stay fixed throughout.

| Weighting | Baseline | Expanded | Gain |
|---|---:|---:|---:|
| Donor dates, files, then plantings | .17329 | .16602 | +.00727 |
| Equal plantings | .17486 | .17649 | −.00163 |
| Host dates, then plantings | .18409 | .18856 | −.00446 |

Positive gain favors the expanded model. Within each date pair sum
each planting's loss gain times the difference between its host and
donor weights. This allows different file weights within a date pair.
Below are the four largest negative and two largest positive shifts.

| Donor date | Host date | Donor weight % | Host weight % | Shift |
|---|---|---:|---:|---:|
| 2020-06-07 | 2020-07-31 | .222 | 2.564 | −.002687 |
| 2020-06-07 | 2020-09-20 | .222 | 2.564 | −.002687 |
| 2019-10-28 | 2019-07-06 | 2.778 | .641 | −.002609 |
| 2020-06-07 | 2020-08-10 | .222 | 2.564 | −.002000 |
| 2020-06-06 | 2019-11-20 | .278 | 2.564 | +.000760 |
| 2019-11-02 | 2018-11-29 | 2.083 | 1.282 | +.000553 |

## Omit each calendar date and rebuild weights

Across 40 joint exclusions, donor gain stayed positive every time
(.00285 to .01165). Host gain was negative 39 times. Only omitting
June 7, 2020 in both roles gave positive host gain (+.00518), with
positive donor (+.00865) and equal-planting (+.00200) gains too.
Equal planting gain was negative on 36/40 omissions. Dropping dates
only as donors left opposite donor and host signs 16/18 times. Dropping
only as hosts left opposite signs 39/39 times. None of these omissions
refits or changes the [original result](id-newdonor.md).

## Concentration

Effective counts are reciprocal sums of squared group masses.
They describe how evenly each weighting distributes influence.
Repeated dates, donor trains and training folds remain dependent.

| Groups | Observed | Donor | Equal planting | Host |
|---|---:|---:|---:|---:|
| Donor dates | 18 | 18.00 | 12.39 | 11.03 |
| Donor files | 60 | 44.83 | 27.50 | 19.11 |
| Host dates | 39 | 17.38 | 20.43 | 39.00 |
| Occupied date pairs | 95 | 52.75 | 66.05 | 65.58 |
| Plantings | 141 | 64.58 | 141.00 | 76.61 |

Run `python3 -IB experiments/id_newdonor_weights.py` from the root
using committed predictions. The script checks that date-pair
contributions sum to the aggregate shift.
