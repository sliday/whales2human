# Four-date transfer of within-block spectral ranking

[Plan](id-crosspulse-interior-plan.md) · [Block counts](id-crosspulse-interior-blocks.csv)
· [Queries](id-crosspulse-interior-pairs.csv) · [Results and omissions](id-crosspulse-interior-results.txt)
· [Short shifts and level checks](id-crosspulse-interior-local-results.csv)

**The original conditional ranking result carried over.** The paired
peak beat 64.73% of alternatives, down 1.94 percentage points from
66.67%. Relative level achieved 56.21%. Selecting a single partner
remained difficult. Spectrum recovered 20.38%, down from 26.79%,
against 12.02% for uniform choice and 14.29% for level. The close
displacement check conditional on level again failed.

## Unchanged link selection

Of 414 blocks, 237 passed the early timing rule. Three aligned
singletons and one empty block left 2,711 paired queries from 233
blocks. The early choice uses timing alone, independent of spectral
ranking. No lag rescue decision from #2219 enters the calculation.
Weighting and all reference comparisons follow the [original](id-crosspulse.md).

| 2019 date | Spectrum wins | Level wins | Spectrum top one | Uniform top one |
|---|---:|---:|---:|---:|
| Nov 1 | 62.59% | 57.68% | 21.70% | 13.97% |
| Nov 4 | 67.59% | 58.10% | 21.75% | 10.19% |
| Nov 6 | 64.50% | 51.60% | 22.30% | 12.52% |
| Nov 11 | 64.24% | 57.44% | 15.75% | 11.39% |

All date omissions retained a spectral advantage over level, with
63.78–65.44% win rates. Random within-block partner assignments gave
a 51.49% 95th percentile, with none of 9,999 at the observed score.
Both −500 and +500 ms displacements were themselves above the
permutation reference, at 53.51% and 53.42%. On 186 blocks common to
all three conditions, the nearest other matched peak in time lost to
the paired peak 65.65% of the time versus 53.79% and 52.05% displaced.
Repeated signals and dependence weaken permutation interpretations.

## Short shifts and adverse level

The [level control](id-crosspulse-local.md) compares a matched
partner to a competitor that is closer to the query in relative
level. Level first searches qualifying competitors in temporal order.
Nearest first keeps the nearest only if it qualifies.

| Rule on common blocks | Blocks | Aligned | −50 ms | +50 ms | −100 ms | +100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Nearest | 92 | 62.13% | 50.87% | 45.88% | 45.34% | 53.97% |
| Level first | 75 | 57.41% | 50.71% | 45.13% | 39.71% | 55.72% |
| Nearest first | 68 | 53.75% | 52.14% | 38.52% | 39.23% | 54.30% |

On all aligned eligible queries, level first gave 58.55% on 2,398
and nearest first 55.85% on 1,087. On common blocks, omitting Nov 6
gave 57.16% for level first against 62.39% at +100 ms. Nearest first
trailed that displacement even before omissions. Conditioning on level
and displacement changes both timing and membership of alternatives.

The 92 file names, digests and four dates are distinct from the main
panel. Both use the same devices at BLE. These automatic-only dates
already contributed to other studies, including the negative #2219
lag-selection experiment. Spectral association among time-paired peaks
does not establish verified clicks or identities.

## Replay

Credit the [UNH and JASCO ADEON archive](https://doi.org/10.25921/0ysj-0c90),
[Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2)
and the #1060, #1600, #1615, #1622 and #1631 analyses in this tree.
Use the [interior manifest](id-lagtag-interior.csv) and recording paths
given by `bucket + path(name)` in [the archive helper](id_twoarrays_fetch.py).
Place 92 files in ../inputs/dual-interior and use a fresh cache.
Python with NumPy, SciPy and soundfile suffices.

```sh
python3 -IB experiments/id_crosspulse_interior.py ../inputs/dual-interior ../cache2216 > experiments/id-crosspulse-interior-results.txt
```

The cache stores sparse channel 2 peak times, relative level and
12 spectral bands under the input digest. Extraction verifies
uncached FLAC digests. The same sparse inputs from #2219 were used
here. The bundled code rebuilds them without that branch. Sorted
squared distances independently reproduced all 4,375 aligned and
displaced ranks. The original panel files replayed unchanged.
