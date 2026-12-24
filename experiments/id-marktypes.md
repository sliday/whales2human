# The only cross-type opportunity uses a shared feature window

[Plan](id-marktypes-plan.md) · [Ten pairs at each stage](id-marktypes-pairs.csv) · [Counts and shared window](id-marktypes-results.txt)

Before filtering S07, only 5560 and 5561 have different types shared across dates. Both possible chronological comparisons involve 5R2 on February 3, 2005 and 1+1+3 on either January 23 or February 17. On February 3 there are eleven 5560 clips and one 5561 clip of type 5R2. The latter, clip 251, shares its second marked window (#2144 window 775) with the third mark of 5560 clip 227, also 5R2. This post hoc trace explains why both opportunities disappear immediately upon excluding shared windows.

| Screen from markatlas | Pairs sharing ≥2 dates | Matching within date on ≥2 dates | Different types across dates |
|---|---:|---:|---:|
| Original | 4 | 3 | 1 |
| Exclude shared windows | 4 | 3 | 0 |
| Also isolated under both PCM graphs | 3 | 1 | 0 |
| Also unique detection list | 3 | 0 | 0 |

After all screens 5560/5561 share two dates and a common type on only one. 5560/5727 share two dates and 5703/5727 three, with no common type on any of them. The seven remaining pairs do not share two dates. A second day with both labels on a different type is required even for a single descriptive transfer. Catalogue IDs and isolated windows cannot replace independent source confirmation. No eligible delay-versus-duration test remains.

## Replay

Python standard library with [markatlas](id-markatlas.md) and the #2144 anchors.

```
python3 -IB experiments/id_marktypes.py experiments/id-markatlas-inventory.csv ../inputs/id-sharedmarks-anchors.csv | cmp - experiments/id-marktypes-results.txt
git diff --exit-code -- experiments/id-marktypes-pairs.csv
```
