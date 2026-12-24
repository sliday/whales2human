# The waveform returns to the same samples even on the two disputed calls

[Plan f0131e1d0](id-pulsecycle-plan.md) · [Frozen residuals a2e5498a2](id-pulsecycle-residuals.csv) · [Distributions and counts](id-pulsecycle-results.txt)

**All 95 natural event pairs passing both waveform reviews have
exactly zero signed closure error.** The extra requirement that each
maximum lie within 16 samples of the timing-selected mark removes
four correct transfer pairs. It leaves both known counterexamples
on the Nov 1 interior file pair.

- AMAR384 sample 544525 and AMAR705 sample 5839773 give forward and
  reverse offsets of **+2 and −2 samples**. The reverse query's
  track is outside the early links.
- After masking the forward seed at 552032, its paired 5847435
  return gives **+1 and −1**. Both automatic assignments are wrong
  under this artificial challenge. This is separate from natural use.

## Natural returns

| Exact return set | Pairs | Both within 16 | Sum within 1 | Both tests | Correct directions lost | Errors retained |
|---|---:|---:|---:|---:|---:|---:|
| Transfer timing | 128 | 105 | 115 | 105 | 31 | 4 |
| Transfer waveform | 75 | 71 | 75 | 71 | 8 | 0 |
| Interior timing | 40 | 34 | 34 | 34 | 9 | 1 |
| Interior waveform | 20 | 20 | 20 | 20 | 0 | 1 |

Among transfer timing pairs, 103/116 with two correct assignments
pass, 0/5 with one wrong and 2/7 with both wrong. Interior counts
are 33/37, 1/2 and 0/1. Only the timing sets contain enough wider
offsets to see substantial variation. No natural search ties or
maxima on the ±160 search boundary occurred.

On transfer waveform pairs, median absolute displacement is seven
samples in each direction and the 90th percentile is nine. The four
excluded pairs have equal and opposite displacements of 26, 27,
30 and 42 samples. Retained counts are 8/8 on Oct 30, 22/24 on
Oct 31 and 41/43 on Nov 5. On the only supported interior date
the median is four and the 90th percentile six in both directions.

Among timing pairs with artificial masks, transfer retains 6/11
forward-only, 2/9 reverse-only and 2/3 double masks. No transfer mask
pair passes both original waveform reviews. Interior retains two of
three forward-only timing masks, including its single waveform pair.
The 194 scenarios reuse 191 distinct pairs. Each pair can contribute
two wrong directions. The [distribution table](id-pulsecycle-results.txt)
gives signed and absolute quartiles and 90th percentiles. Mask bits
are in forward, reverse order. Wave 1 requires both waveform gates.

## Interpretation and replay

Measure each maximum at the predicted lag plus the earliest maximizing
shift minus the chosen receiving sample. Use the same signed time
coordinate in both directions. Reversing the same signals can produce
opposite shifts by construction. The result supports close alignment
of the compared cuts, without resolving the discrepancy in track
assignments. It cannot certify clock accuracy, identity or a label
error. Selection and evaluation reuse the same recordings.

Use Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1
with [weakangle](https://github.com/alitsvin/whales2human/tree/90d937f5c0cad61b739bbf8301a2ec6cb6f1144c/experiments), [weakreverse](id-weakreverse.md),
[linkcycle](id-linkcycle.md) and [mutualerrors](id-mutualerrors.md)
with the forward tables at ../review2327/experiments. Supply dual-audio and dual-interior
under ../inputs. Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
The script checks file hashes and replays all 388 scores within 1e-8.

```bash
set -eo pipefail
python3 -IB experiments/id_pulsecycle.py ../review2327/experiments experiments experiments ../inputs
git diff --exit-code -- experiments/id-pulsecycle-residuals.csv
python3 -IB experiments/id_pulsecycle_summary.py experiments | cmp - experiments/id-pulsecycle-results.txt
```
