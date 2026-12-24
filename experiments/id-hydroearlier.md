# The earlier minutes repeat the sign with a weak June contrast

[Plan](id-hydroearlier-plan.md) · [Query scores](id-hydroearlier-queries.csv) · [All controls](id-hydroearlier-summary.csv)

Apply [hydroweak](id-hydroweak.md) to #2151 next-minute files
from the same three recorder pairs. The calibration minutes from
#2149 were excluded. All three primary contrasts were positive
and exceeded their earlier-cut controls.

| UTC window | Below cutoff | Excess over shifts | Paired wins | Excess 30 ms earlier |
|---|---:|---:|---:|---:|
| May 12 09:27 | 125 | 0.03874 | 73.9% | 0.00063 |
| May 12 09:56 | 27 | 0.06285 | 90.7% | 0.00633 |
| June 13 12:57 | 53 | 0.00309 | 62.3% | 0.00077 |

May averaged 0.05079 over files and 0.04302 over queries. Each
May file survives omission of the other. June has only one file.
With all four shifted comparisons required, May retained 145/152
with mean excess 0.05120. June retained 49/53 with 0.00248,
below the earlier control of 0.00276.

## Strength relative to the B cutoff

Split by the largest local maximum within the target tolerance
divided by the detector threshold. The last columns additionally
require a shifted control in the same half. Means weight files
equally within each comparison.

| Date | Target half | N | Any shifted half | Same half retained | Same half excess | Earlier control |
|---|---|---:|---:|---:|---:|---:|
| May | Below 0.5 | 76 | 0.01756 | 76 | 0.01761 | 0.00579 |
| May | 0.5 to below 1 | 76 | 0.07604 | 14 | 0.06512 | −0.00524 |
| June | Below 0.5 | 52 | 0.00337 | 52 | 0.00374 | 0.00085 |
| June | 0.5 to below 1 | 1 | −0.01168 | 0 | unavailable | unavailable |

Strong subthreshold peaks seldom had eligible shifted counterparts.
The lower-half comparison remained positive in each file with the
same band required. Broad amplitude halves leave differences within
each band. There is no independent test of hardware response.

## Offer and positive controls

All 311 query positions and candidate counts were checked. Of these
205 were below cutoff, 93 linked and 13 outside both categories.
Linked excesses averaged 0.23124 in May and 0.58471 in June.
At hydrocontext's matched workload May had no offers. June offered
27 linked queries with excess 0.58464 and eight below cutoff with
**−0.00430** versus +0.00493 earlier. These observations use
explicit time alignment and repeated dates. They do not establish
blind detection, a physical source or an individual animal.

## Replay

Jankauskaite et al. [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use six
original WAV members in the #2151 manifest, Python 3.11, NumPy
2.3.5 and SciPy 1.17.1. Both rolling moments and directly centered
cuts check all correlation values. Input hashes are verified.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/a32f07df579fe7fe44603336532a3ae067b3dcb4/experiments/id-hydroblind-hashes.txt" -o "$tmp/hashes.txt"
curl -fsSL "$base/3607f401ea9f53b741fc44c4936f704b5b22ab96/experiments/id-hydrocontext-decisions.csv" -o "$tmp/decisions.csv"
python3 -IB experiments/id_hydroearlier.py ../inputs/externalpanel/wav "$tmp/hashes.txt" "$tmp/decisions.csv"
git diff --exit-code -- experiments/id-hydroearlier-*.csv
```
