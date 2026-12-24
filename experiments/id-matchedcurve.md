# Does training on median curves repair the query mismatch?

**No at equal volume.** This [planned follow-up](id-matchedcurve-plan.md)
uses the [same queries](id-robustcurve.md). The first letter denotes
training and gallery together, the second the query. A is the arithmetic
mean and M the pointwise median. Each training representation has its
own scaler and verifier fitted after the same held-date and name
exclusions. No substituted curves enter training.

Each cell gives missing false issues / enrolled hits / enrolled errors.
Intact data have 190 missing and 393 enrolled trials. Substituted data
have 78 and 184 clip-equivalent units. The four-way cap is the smallest
accepted volume across all four methods within each date and exclusion.
This differs from the original two-way cap. Keep the highest accepted
scores separately for each method and split cutoff ties proportionally.

| Fit and query | Intact .80 | Intact cap 133 | Substituted .80 | Substituted cap 48.283 |
|---|---:|---:|---:|---:|
| AA | 18 / 139 / 4 | 10 / 121 / 2 | 11.228 / 44.092 / 0.327 | 7.478 / 40.614 / 0.191 |
| AM | 19 / 135 / 3 | 10 / 122 / 1 | 9.612 / 51.465 / 0.958 | 5.505 / 42.658 / 0.120 |
| MA | 19 / 122 / 5 | 12 / 117 / 4 | 9.656 / 43.727 / 0.520 | 6.982 / 41.021 / 0.280 |
| MM | 14 / 122 / 3 | 12 / 118 / 3 | 10.345 / 48.951 / 1.728 | 5.555 / 41.864 / 0.864 |

With intact queries and a common cap, switching training to the median
adds four errors for **either** query. Thus the planned interaction
(AM errors minus MM errors, less AA errors minus MA errors) is zero.
It ranges from −1 to +1 after removing a day. MM gives two more
missing errors and one more enrolled error than AA. At fixed .80 the
interaction is +7, but MM issues only 139 answers against AA's 161.
Under perturbation the matched interaction is −1.200 and remains
negative after every single-date deletion. The mismatch explanation
does not survive. This secondary comparison reuses the same masks and
recordings as the primary experiment. No independent caller truth or
rate of real annotation errors is implied.

## Replay

Follow the [original setup](id-robustcurve.md#replay) including S01
and S07 inputs and credits. The [script](id_matchedcurve.py) checks
both original prediction columns on all 12,499 rows against the
adjacent original CSV. An optional second argument specifies another
directory containing that CSV. [Results by date](id-matchedcurve-results.txt)
and [decisions](id-matchedcurve-decisions.csv) include both raw .80
predictions and fractional weights for the common cap.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_matchedcurve.py ../inputs > ../matchedcurve.txt
cmp ../matchedcurve.txt experiments/id-matchedcurve-results.txt
git diff --exit-code -- experiments/id-matchedcurve-decisions.csv
```
