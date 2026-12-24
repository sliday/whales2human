# The first difference in all 13 pairs is a crop boundary

**No unequal observed sample occurs** anywhere in the common audio of the thirteen conflicting pairs. Relative timing agrees within each ordered five-window search and across both searches. Filling every gap between windows and comparing the continuous waveform from first to last center preserves every conflict. The joint continuous spans including the outer cuts contain 38,161–64,028 additional distinct samples per pair beyond the cut union. All agree exactly.

For a symmetric extension of every window, the first incomplete comparison loses one crop on one side in each pair. The opposite side can remain comparable for longer. For 238/257 the two left edges eventually coincide. Neither missing samples nor padding establish acoustic discrimination.

| Joint inputs | Equal extra samples per side | Milliseconds per side | First incomplete side |
|---|---:|---:|---|
|174 / 185|6,205|140.70|Left|
|179 / 189|11,717|265.69|Right|
|183 / 193|476|10.79|Left|
|197 / 208|2,244|50.88|Right|
|217 / 234|17,124|388.30|Right|
|218 / 236|16,688|378.41|Right|
|219 / 245|10,474|237.51|Right|
|237 / 256|21,642|490.75|Right|
|238 / 257|21,642|490.75|Right|
|239 / 258|21,452|486.44|Right|
|240 / 259|15,129|343.06|Left|
|276 / 282|9,730|220.63|Left|
|277 / 283|15,945|361.56|Left|

The first unavailable sample is one beyond the table value. A single common radius preserves all 13 comparisons through 476 samples for height or both searches, and 2,244 for guard alone. Across joint inputs the first left edge occurs at extension 477 and the first right edge at 2,245. Larger fixed radii lose support. No finite extension producing a signal difference is observed.

## Interpretation and replay

The contradictory label pairs in audioguardceiling 9250c4b78 persist when augmenting their available inputs with relative timing and common waveform. This audit checks those pairs only. It cannot establish full context availability on the other 54 clips or distinguish callers. Matching coordinates describe the relationship between crops and are excluded from the input.

[Plan](id-audioguardcontext-plan.md) · [Code](id_audioguardcontext.py) · [Per-window first limits](id-audioguardcontext-windows.csv) · [Pair gaps and added samples](id-audioguardcontext-pairs.csv) · [Date summaries](id-audioguardcontext-summary.csv). Compare raw S07 samples at 44,100 Hz after aligning the earliest selected center from audioguardduplicate f278ebda7. Check the implied translation against #2144. Joint input concatenates height then guard for window order. Its gap list describes the sorted union. Blank mismatch fields mean no difference observed before censoring.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardcontext.py ../inputs
```
