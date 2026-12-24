# Two of 144 day-roster assignments tie the U × 5R1 maximum

[Plan ccf870416](id-contextperm-plan.md) · [Code](id_contextperm.py) · [All tail counts and resolution limits](id-contextperm.csv)

U × 5R1 reaches **94.02% shape agreement**, 48.13 percentage points above duration. Both scores attain their maximum. Their inclusive upper tails are 2/144, the smallest attainable fractions despite nominal resolution 1/144. There are 71 distinct shape scores and 72 distinct differences. Adjusting for six unit/type cells and two metrics by Bonferroni gives **1/6 for either**. This adjustment cannot account for earlier selection of the data and method.

| Unit × type | Permutations | Shape tail | Shape minus duration tail |
|---|---:|---:|---:|
| F × 1+1+3 |10,368|35/10,368|8,056/10,368|
| F × 7I |4|2/4|4/4|
| J × 1+1+3 |3,456|2,110/3,456|2,060/3,456|
| U × 5R1 |144|2/144|2/144|
| U × 6D |4|2/4|2/4|
| U × 9I |12|12/12|10/12|

F × 1+1+3 has the smallest shape tail (35/864 after adjustment), yet its 76.34% trails duration by 8.45 points. None of the shape advantages has a small adjusted upper tail.

**Pair dependence.** Six of eight U × 5R1 comparisons use 5562 and 6058 together. Dropping that pair leaves two comparisons on one date pair. Shape scores 79.63% (8/36 at least as high), with a 51.32 point advantage (2/36). Removing either animal leaves one comparison, four permutations and tails of 2/4 for both metrics. These follow-ups are descriptive.

The local contextpairs replay uses [S24G](../SOURCES.md#s24g-identity-cues), normalized gaps and earlier mean templates. Each late cross-product contributes to a pair average, then to the average for its late day. Unlike the [bundle comparison](id-verification.md) or [recording subsets](../theories/failed/duet.md), this audit keeps all single-target combinations and enumerates whole day rosters for each unit/type. A day's mapping applies in both roles to every comparison. For U × 5R1 the roster sizes 2, 2, 3 and 3 give 2! × 2! × 3! × 3! assignments. The code counts exact rational scores after the frozen tie rule and checks the permutation means of one half and zero. Different ages, recording conditions, unequal bundle sizes and retrospective labels weaken exchangeability. The tails describe a label control and cannot establish recognition.

Run with the included contextpairs script from a697c1e91. The pinned script runs in a temporary directory.

```sh
python3 -IB experiments/id_contextperm.py ../inputs experiments/id_contextpairs.py
git diff --exit-code -- experiments/id-contextperm.csv
```
