# The 15-peak pools can recover both series in only three pairs

Of 13 overlapping pairs with identical five-window blind selections,
**eight allow ten disjoint annotated windows and three retain all ten
targets in the candidate pools**. The historical interval guard
preserves the same ceiling on every pair. No reranking of these
candidates can recover both marked series on February 3.

[Plan](id-audioguarddual-plan.md) · [Per pair](id-audioguarddual-pairs.csv) · [Counts](id-audioguarddual-summary.csv)

| February 2005 | Pairs | Geometrically possible | Both in pools | Best total matched / targets |
|---|---:|---:|---:|---:|
| 1 |3|3|1|27/30|
| 2 |1|0|0|7/10|
| 3 |7|3|0|24/70|
| 7 |2|2|2|20/20|
| All |13|8|3|78/130|

The table applies with and without the guard. All 13 pairs admit
two disjoint sets of five candidates. Only ten of the 26 individual
crops can cover their own five marks. Complete joint matches occur
on 174/185, 276/282 and 277/283. Two rely on the same date.

The four 5560 agreement-hit clips from audioguardvotes all lack
room for ten disjoint targets against their counterparts. With
±88 samples, 237/256 can place nine, 238/257 eight, 239/258 nine
and 240/259 nine. The 15-peak pools can match at most three,
one, four and one respectively. Even perfect target placement
across the 13 pairs can cover only 124/130 marks. Tolerance
raises 237/256 from eight to nine but rescues no full pair.

## Checks and interpretation

[Code](id_audioguarddual.py) verifies the entire shared PCM span
of each pair. The geometric check schedules each subset of ten
centers in mark order at its earliest allowable positions. Equal
tolerance intervals permit exchanging inverted centers. A second
recursion tries every possible final mark. Both agree on every
subset. The candidate calculation intersects bit masks over all
3,003 five-subsets per crop before guard filtering. Direct enumeration
checks the guarded maxima and counts. Each tolerance band contains
at most one candidate per crop, allowing a separate full-match check.

These are retrospective oracle limits on #2144 targets in supplied
crops. They do not demonstrate detection, separate sources or correct
assignment of labels. A useful next test would compare a detector
without greedy suppression on the eight geometrically possible pairs,
keeping the candidate budget fixed.

Use the included tables from audioguardduplicate f278ebda7 and audiopeakcut e169736df
with the local checked inputs. Credit to the Dominica Sperm Whale
Project via Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguarddual.py ../inputs
```
