# The shared distractor creates most persistent query preferences

With one fixed distractor C beside each changing reference, a single
query wins both rankings in **62.94%** of weighted cases. Removing C
from each orientation reduces that to **18.00%**. The entire 44.94
point change consists of previously fixed preferences becoming
correct switches. This accounts for 71.40% of the original favorite
weight. It meets the [planned](id-audiofavored-plan.md) majority
criterion on each date, narrowly on February 3. February 7 contributes
only one query pair.

| Query date, 2005 | Query pairs | Favorite with C | Persists without C | Created by C |
|---|---:|---:|---:|---:|
| Feb 3 |25|75.87%|36.00%|39.87%|
| Feb 7 |1|50.00%|0%|50.00%|
| Equal dates |26|62.94%|18.00%|44.94%|

Across 1,697 five-clip sets, 1,235 favorites disappear and 173 survive
when C is removed. All 268 correct and 21 reversed switches stay
unchanged. Correct switches rise from 35.06% to 80.00% after equal
weighting of reference triples within query pair, query pairs within
date and dates. The original weights remain fixed even when different
choices of C reduce to the same four clips. The changing reference is
selected using the represented catalogue label. This diagnostic cannot
serve as a blind recognition rule.

## Which reference attracts both queries?

The favorite selects C in just one orientation in 39.22% of all
comparisons and both in 5.71%. It never selects C in the 18.00%
that persist. Over individual gallery orientations, both queries
select C in only 2.84%, both choose the changing reference in 54.37%,
and they split in 42.79%. There are no ties. Thus C usually changes
the ranking through a selective increase in one query's maximum.

A separate comparison lets each query choose between the two
changing references A and B. Both choose one reference in 17.54%
of all sets. The joint share of a common reference choice and a
persistent query winner under the original galleries is 13.54%.
Only 9.33% of all sets show both that common choice and a favorite
that persists after removing C. Favoring one reference and favoring
one query are different observations.

## Limits

All references come from January 23. Deleting that day or any of
5560, 5561 or 5727 empties the test. The unmixed panel is empty.
Four sets at most avoid reusing components. Among maximum packs
zero to four favorites are created by C and zero to one persists.
The latter occurs only on February 3. No stable fraction across
independent recordings or biological source attribution follows.
A stronger check requires multiple earlier dates and independent
distractor recordings for each query pair.

[Code](id_audiofavored.py) · [Support](id-audiofavored-support.csv) · [Rates and omissions](id-audiofavored-summary.csv) · [Transitions](id-audiofavored-transitions.csv).
Q denotes the lower numbered query label and U the higher.
Raw orientation indicators are averaged over two galleries per set.

## Replay

The script checks the #2534 components, #1754 profiles, audioabsent
d9db9feeb comparisons and [S01](../SOURCES.md#s01-dominica-dialogues)
catalogue. It verifies both cosine margins and checks classifications
with unit-vector Euclidean distances. Credit to the Dominica Sperm
Whale Project, Sharma et al. and Paradise et al. [S07](../SOURCES.md#s07-wham-clips).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiofavored.py ../inputs experiments/id-audioabsent-comparisons.csv
```
