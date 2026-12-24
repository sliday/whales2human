# Fixed flag counts leave almost no room for a timing contrast

Post hoc after [#2239](id-trackoverlap.md) · [Plan 298b8d780](id-trackoverlap-saturation-plan.md) · [Code](id_trackoverlap_saturation.py) · [Files](id-trackoverlap-saturation-files.csv) · [Encounters](id-trackoverlap-saturation-encounters.csv) · [Replay](id-trackoverlap-saturation-results.txt)

**Even perfect alignment at the observed margins could improve over
rotations by at most 0.75 and 1.96 percentage points.** In 146/152
and 36/42 files at least one flag is constant. These files contribute
exactly zero timing information. All 12 remaining files had nonzero
contrasts, spread over four encounters in each panel. The small
aggregate effect cannot establish weak underlying correspondence.

## Exact bounds

For a file with n minutes, let a count minutes with at least two
directional spans, b count minutes with a qualifying depth pair and
c count minutes satisfying both. Agreement is (n − a − b + 2c)/n.
Across all n rotations, each positive span minute meets every positive
depth minute once. Thus mean overlap including the original is ab/n.
Subtracting the mean agreement of the other n − 1 rotations gives

```text
excess = 2(nc − ab) / [n(n − 1)]
max(0, a + b − n) ≤ c ≤ min(a, b)
```

Substitute the endpoints to obtain each file's limits. Positive
headroom exists exactly when both flags vary. The check enumerates
all arrangements of both binary sequences for each observed margin
pair and verifies the entire set of possible values. Weighted bounds
retain every file and the original encounter, day and file weights.
They allow arbitrary rearrangements, including patterns that may be
physically impossible.

| Panel | Files able to contribute | Lower pp | Observed pp | Upper pp |
|---|---:|---:|---:|---:|
| First | 6/152 | −1.357 | +0.475 | +0.753 |
| Vertical | 6/42 | −1.456 | +0.866 | +1.959 |

## Where the contrast came from

Each row adds the indicated percentage points to its full panel.
Other encounters contribute zero under every rearrangement. Dates
label the start of the encounter on the full calendar.

| Encounter | Variable files | Observed pp | Upper pp |
|---|---:|---:|---:|
| BLE 2018-11-24 | 1 | +0.093 | +0.370 |
| BLE 2018-11-29 | 1 | +0.026 | +0.026 |
| BLE 2019-04-06 | 1 | +0.309 | +0.309 |
| BLE 2019-10-03 | 3 | +0.049 | +0.049 |
| BLE 2020-06-01 | 1 | −0.087 | +0.694 |
| BLE 2020-06-04 | 3 | +0.056 | +0.368 |
| BLE 2020-10-24 | 1 | +0.500 | +0.500 |
| SAV 2020-08-17 | 1 | +0.397 | +0.397 |

AMAR384.20190406T224618Z accounts for 64.9% of summed absolute
file contributions in the first panel. AMAR705.20201024T111956Z
accounts for 35.4% in the vertical panel. The [file ledger](id-trackoverlap-saturation-files.csv)
gives signed contributions in fractions. Concentration and saturation
limit conclusions even though the direction survived each encounter
omission. No source count can be established here.

Run after the [main replay](id-trackoverlap.md#replay) with the same
source credits and Python 3.11 standard library.

```sh
set -eo pipefail
python3 -IB experiments/id_trackoverlap_saturation.py | cmp - experiments/id-trackoverlap-saturation-results.txt
git diff --exit-code -- 'experiments/id-trackoverlap-saturation-*.csv'
```
