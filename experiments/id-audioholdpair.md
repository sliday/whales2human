# The comparison graph fixes every matching side

The [planned audit](id-audioholdpair-plan.md) leaves **zero informative
relabelings**. Of 9,216 possible whole-block assignments, four preserve
the comparison graph. All four keep the correct side in every one of
2,656 triples. The only free swaps are on January 26 and February 17,
2005, neither used in a scored triple. Even dropping the constraint on
originally excluded triples adds no assignments.

| Constraint | Valid mappings | Distinct answer vectors | Reversible trials |
|---|---:|---:|---:|
| Preserve all eligibility |4|1|0|
| Preserve admitted trials only |4|1|0|

We used the 229 retained [S07](../SOURCES.md#s07-wham-clips) clips from
audioscreen d85428cce after screening the full [S01](../SOURCES.md#s01-dominica-dialogues)
archive from Sharma et al. and the Dominica Sperm Whale Project. The
[code](id_audioholdpair.py) reproduced the exact screened audiolink
triples from the joins, detection spacings and PCM component IDs.
Their 43 queries on five dates yield 25 [block comparisons](id-audioholdpair-blocks.csv).
Another 3,078 triples in 25 block comparisons pass all requirements
except the matching label. The final two columns of the block table
count mappings that reverse the matching side. See the [counts](id-audioholdpair-summary.csv).

## Independent check by roster intersection

January 23 shares just 5560 with February 1 and just 5561 with
February 2. Each of those later queries faces two January pairs
sharing a single reference block. The intersections pin the first
two January blocks. February 3 queries must match all
three participating January blocks and its roster excludes 5703,
so the third January block must keep 5727. The remaining February 3,
7 and 18 alignments follow from the same paired intersections.
Each unused two-name date doubles the count, giving four.

## Interpretation

Assuming uniform exchangeability would still produce one answer
vector. The archive offers no random assignment of labels to recording
paths either. No meaningful permutation tail or independent evidence
of within-block matching follows. Stable label-by-date signatures
remain possible. A useful design would repeat the same two labels
on multiple dates under comparable recording conditions, with
reference pairs fixed independently of query identity. Separating
specific call concordance from a block signature additionally requires
an independent pairing event within each block.

## Local replay

Use the #2141 components, #2144 anchors, S01 CSV and derived inputs
from d85428cce and 10b8baa60. All five digests are checked. Acoustic
scores are unused.

```sh
python3 -IB experiments/id_audioholdpair.py ../inputs experiments/id-audioscreen-clips.csv experiments/id-audiolink-triples.csv
```
