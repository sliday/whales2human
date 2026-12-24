# Recentring recovered peaks did not restore x39 credit

On **42 common queries and 2,571 triples**, moving recovered picks to their annotation times reduced credit under both rankings. Replacing the remaining unmatched picks with missing annotations then added 5.44 percentage points for height and 8.26 for energy. That residual depends on the correction order and includes interactions. The [planned](id-audiorhythmoffset-plan.md) placement test failed.

| Guarded subset | Clips | Selected | Corrected | Permuted | Fully marked |
|---|---:|---:|---:|---:|---:|
| Height |42|89.33%|88.24%|88.26%|93.69%|
| Energy |42|85.87%|85.43%|85.23%|93.69%|
| Height, five matches |7|98.17%|89.45%|89.60%|89.45%|
| Energy, five matches |9|91.99%|94.30%|94.38%|94.30%|
| Five matches under both, each order |5|100%|91.29%|91.43%|91.29%|
| Height, incomplete |35|82.58%|82.58%|82.58%|91.15%|
| Energy, incomplete |33|77.42%|77.53%|77.25%|93.59%|

The two five-match subsets differ. In their five shared clips, corrected positions and native peak lags reproduce the annotations exactly. Perfect mark alignment need not maximize catalogue credit. Clip 172 lacks a valid height cut and leaves both guarded comparisons. No corrected or permuted windows overlap.

Only two of 26 height queries and three of 27 energy queries with multiple distinct shift assignments actually changed lag across assignments. Thus the near equality with permuted shifts has limited diagnostic power. Repeated comparisons reuse these same query shifts.

| February 2005 | Queries | Height selected → corrected | Energy selected → corrected | Fully marked |
|---|---:|---:|---:|---:|
| 1 |8|91.99 → 91.99%|78.10 → 78.10%|96.07%|
| 2 |9|97.12 → 91.67%|96.67 → 91.67%|92.07%|
| 3 |19|97.13 → 97.13%|94.17 → 96.95%|96.39%|
| 7 |5|60.42 → 60.42%|60.42 → 60.42%|83.90%|
| 18 |1|100 → 100%|100 → 100%|100%|

Removing 5560 from any role leaves 16 queries and 370 triples. Selected, corrected and permuted credit coincide within each order at 83.33% for height and 83.23% for energy, with 99.90% fully marked. This changes support substantially. Without the timing guard all 43 clips are usable. Height changes from 85.17% to 84.08%, energy from 80.44% to 79.82%, and fully marked credit is 92.84%.

## Replay

[Code](id_audiorhythmoffset.py) · [Per-clip offsets and lags](id-audiorhythmoffset-clips.csv) · [Scores by subset and day](id-audiorhythmoffset-summary.csv). Method height means unrestricted selection. Side names the ranking criterion. The correction moves only peaks within 88 samples, leaving unmatched positions fixed. Permute the observed signed shifts among matched positions, including zero and identity. Each distinct arrangement has the same multiplicity. Score before averaging. References remain marked. Half ties and equal weighting through dates, names, queries and earlier-date/rival cells follow audiorhythmenergy 6716538eb. Other local inputs are audiolink 10b8baa60 and audioblindpulse 55cb16dfe. These diagnostics require annotation knowledge and cannot verify caller identity.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorhythmoffset.py ../inputs
```
