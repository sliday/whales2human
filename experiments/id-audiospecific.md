# Peak alignment removes most of the cross-day profile advantage

The [planned](id-audiospecific-plan.md) residual test fails. After aligning the strongest bins and deleting that common bin, matching credit falls below the exact random-shift comparison on both panels. The same number of bins in their original positions retains high credit. This pattern implicates information tied to absolute lag positions. It does not show that one lag explains every decision.

| Equal-date credit | Screened | Also unmixed |
|---|---:|---:|
| Full 30 bins |90.67%|99.29%|
| Native peak sample alone |92.84%|86.33%|
| Peak bin alone |92.35%|87.17%|
| Original positions, matched length |91.34%|99.29%|
| Aligned peaks |55.17%|46.52%|
| Random starts |59.05%|52.04%|
| Original positions, query peak coordinate removed |87.41%|99.29%|
| Aligned, peak removed |55.89%|45.86%|
| Random starts, same coordinate removed |58.77%|52.58%|

The full profile loses to the native peak on 2,656 screened triples (43 queries). It beats the native peak on the 109 unmixed triples (12 queries), but excluding label 5130 leaves 99.11% versus 100%. Omitting February 1 drops aligned peak-deleted credit to 49.24% on the broad panel and 37.54% on the unmixed panel. On the 54 native ties across only seven broad queries, full credit reaches 83.06% and aligned peak-deleted credit 39.42%. The unmixed panel has just two such ties from one query.

## What the controls preserve

All comparisons retain 16–30 common bins before deleting the peak. For each triple, the query is fixed and both other profiles are translated to put their peaks at the same coordinate, trimming edges without padding. A fixed-position comparator retains the same interval of original lag indices in all profiles. The random comparator averages every pair of valid candidate crop starts independently. These crops need not erase all original alignment. For 27 broad triples there is only one possible start. The random comparator is a length control and need not score 50%.

Translation can disrupt multiple absolute-lag features and peak estimation can be unstable. In particular removing the query coordinate without translating does not remove other profiles' own peaks. No conclusion about physical peak origin, individual identity or independent validation follows. A future study could compare different clicks to estimate how reliably the peak coordinate recurs.

## Local verification

[Code](id_audiospecific.py) · [Triples](id-audiospecific-triples.csv) · [Widths](id-audiospecific-widths.csv) · [Scores and exclusions](id-audiospecific-summary.csv). The replay verifies all original credits against audiolink 10b8baa60 and every native peak against its winning bin. It checks random-shift expectations by a separate scalar enumeration at each observed width. Uses audioscreen d85428cce and audioindependence 6f8401570. Credits average alternatives within each earlier date and rival cell per query, then cells, queries per name, names within date, and dates equally. Shared clips make these dependent observations.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiospecific.py experiments/id-audiolink-triples.csv experiments/id-audioscreen-clips.csv ../inputs/id-audioindependence-components.csv
```
