# T-1815 · Mediterranean prefix-rich transfer

**Corrected verdict: failed transfer.** The opposite direction learned from S02/S01 did not reproduce on filtered S782M dialect-assigned templates.

## Commands

Python 3.11+ standard library. The transfer scorer reuses the corrected T-1815 functions unchanged.

```sh
python3 -I experiments/prefix_rich_transfer.py "$D" --gate
python3 -I experiments/prefix_rich_transfer.py "$D"
python3 -I experiments/prefix_collision_list.py "$D" experiments/prefix-collisions.csv
```

Input: `S782M/data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Only clean rows with assigned dialect and type labels, dates and intervals are used. `NA` means no dialect assignment and is excluded using the parent scorer's `UNKNOWN` set. No source rows are published.

Transfer plan commit `a7f2339e27` preceded S782M collisions. Scorer commit `7e474f4928` followed the coverage-only gate. Corrected coverage: **48 templates on two dialects and 466 ordered pairs**.

## Corrected primary

- Real collisions: **10/466 = .021459227**.
- Decoy median: **.023605150**; 95th percentile **.036480687**.
- Relative excess: **−9.091%**; decoys ≥ real: **140/200 = .700**.
- Coverage passes; G1, G2 and G3 fail; verdict **failed transfer**.

All ten real collisions are committed in [the combined collision list](prefix-collisions.csv) with dialect, types, lengths and scale. Omissions:

| Omitted dialect | Real | Retained decoy median | p95 | Pass |
|---|---:|---:|---:|---|
| fast | .007142857 | .028571429 | .050000000 | no |
| slow | .027607362 | .021472393 | .036809816 | no |

Sensitivities: 5% real .004291845 vs median .008583691 and 192/200 decoys ≥ real; 15% real .049356223 vs .040772532 with 46/200 decoys ≥ real; ≥10-call type templates real and median both .035433071 with 115/200 decoys ≥ real. None changes the verdict.

## Post-scoring correction and superseded figures

Maintainer review found that `NA` had incorrectly been treated as a third dialect. It labels 371 rows without a dialect assignment; the parent scorer already excluded it. Removing it gives the corrected two-dialect panel above. This correction was made **after scoring**, without changing the frozen plan.

The superseded panel had 56 templates on three nominal dialects and 479 pairs: real 10/479 = .020876827, decoy median .025052192, p95 .035490605, relative excess −16.667% and 150/200 decoys ≥ real. Its `NA` omission was not an informative assigned-dialect omission. The old figures remain only as superseded history.

## Independent check

A separate pre-filter implementation reconstructed the then-current clean S782M templates, all ten collisions and scales, permutations, omissions and sensitivities with no mismatches. It confirmed the superseded 56-template, three-label panel and also verified upper-median scaling, exclusion of 412 contaminated rows and one nonpositive-interval row. Synthetic fixtures confirmed mixed-group exclusion and clean two-click eligibility, although the real panel contains neither case.

A new independent audit of the corrected two-dialect panel and combined collision list is recorded in the [parent results](prefix-code-results.md#independent-check). This verifies arithmetic and plan fidelity, not biological replication.
