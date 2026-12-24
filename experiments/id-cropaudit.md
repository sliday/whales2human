# Nearly fixed WAV margins leave a one-date offset control

[Plan](id-cropaudit-plan.md) · [Clips](id-cropaudit-clips.csv) · [Margins](id-cropaudit-margins.csv) · [Allocation counts](id-cropaudit-blocks.csv)

**Stop at coverage.** Only February 3, 2005 and the pair 5560/5561
permit a nonidentity allocation in either view. No second date meets
the planned requirement. No alternation score was computed for these
permutations.

## Crop geometry

Measured in 44.1 kHz samples strictly before the first or after the
last mapped anchor. The nominal half second is 22,050 samples.

| Clips | Side | Range | Median | Within ±441 samples |
|---|---|---|---:|---:|
| All mapped | Before | 21950–22354 | 22114 | 231/231 |
| All mapped | After | 21358–22123 | 21975 | 218/231 |
| Clean analysis | Before | 22109–22351 | 22116.5 | 36/36 |
| Clean analysis | After | 21358–21994 | 21934 | 33/36 |
| Retained matches | Before | 22109–22334 | 22113.5 | 22/22 |
| Retained matches | After | 21616–21994 | 21962.5 | 22/22 |

The approximate padding criterion passed. This severely limits the
interpretation of [uniform native placements](id-clockexact.md).
A row can move inside its WAV mathematically while moving away from
nearly all observed margins. These are #2144 anchor positions, which
may differ from annotation boundaries. No crop-generation rule can
be inferred with certainty.

## Empirical onset permutations

For each recipient, reconstruct both clip intervals from its observed
lengths, lead margins and an assigned signed difference of first
anchor times. Preserve its own row intervals. Require at least 2,205
samples of intersecting clip extents, evaluated marks inside their
clips, and more than 441 samples between tested marks. Only unblocked
matched peaks can be transplanted without guessing where other
peaks belong. The hypothetical clips need not share actual audio.

On clean anchors the sole variable block contains 12 components.
Its 1,846,152 valid allocations leave 238 fixed. Across the entire
18-component analysis only 11 components can ever move. On retained
peaks all six members of the variable block can move out of 11
components in total. There are 224 valid allocations, including 60
with no fixed member of that block. Two-member blocks admit only
one direction of a swap, so no complete swap is feasible. A large
allocation count cannot provide multiple dates or multiple pairs.

## Replay

Use Python 3.11 standard library with S07 WAV 1–362 and the same
temporary directory as [nameclock](id-nameclock.md). The last
argument points to the nameclock support CSV directory. Hash checks
cover input files. Independent permanent calculations with diagonal
minors verify all ten counts and movable sets.

```bash
python3 -IB experiments/id_cropaudit.py ../inputs "$tmp/anchors.csv" "$tmp" experiments
python3 -IB experiments/id_cropaudit_check.py ../inputs "$tmp/anchors.csv" "$tmp" experiments
git diff --exit-code -- experiments/id-cropaudit-*.csv
```
