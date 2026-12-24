# Relative spectrum ranks a temporal counterpart above nearby alternatives

[Plan](id-crosspulse-plan.md) · [Block counts](id-crosspulse-blocks.csv)
· [Pair scores](id-crosspulse-pairs.csv) · [All date omissions](id-crosspulse-results.txt)

**Conditional result.** On AMAR384 and AMAR705 at BLE, the temporally
paired peak was closer in spectrum than 66.67% of other matched peaks
in the same short block. Relative level alone gave 56.96%. When asked
to choose one partner, spectrum recovered just **26.79%** against
13.16% for uniform choice. These are balanced averages. Neither tracks
nor times enter ranking. Timing already defines the candidate set and
the reference. The test cannot show that adding spectrum improves a
time-based detector, that both peaks came from one click or that a
particular animal was present.

## Comparison

The #1600 transfer split reuses 14 pairs of recordings on six dates.
Neither side uses directional tracks. On channel 2 take the strongest
eight detected peaks per file second using #1622 relative level. Fix a
common lag on the early part of each 20 s block. In a separate 4.98 s
window keep coincidences within 5 ms, without updating the lag.
79 of 126 blocks gave an early lock. Two had only one matched pair.
All 793 pairs in the remaining 77 blocks compete against every other
matched partner in their block. The descriptor uses a centered 8 ms
Hann window and 12 log-power bands between 500 and 7800 Hz with
their mean subtracted. Smaller Euclidean distance wins. The level
comparator uses absolute difference in envelope SNR.

| 2019 date | Spectrum wins | Level wins | Spectrum top one | Uniform top one |
|---|---:|---:|---:|---:|
| Oct 28 | 73.27% | 65.51% | 34.66% | 9.59% |
| Oct 29 | 66.55% | 55.20% | 27.55% | 15.05% |
| Oct 30 | 66.11% | 58.28% | 18.28% | 13.46% |
| Oct 31 | 58.15% | 54.19% | 25.41% | 16.32% |
| Nov 2 | 68.34% | 55.41% | 29.91% | 13.25% |
| Nov 5 | 67.58% | 53.18% | 24.94% | 11.32% |
| Equal dates | 66.67% | 56.96% | 26.79% | 13.16% |

Average equally over queries in a block, then blocks within file,
files within date and dates. Dropping one date left spectral win
rates of 65.35–68.37%, always above level. The 95th percentile of
9,999 within-block random partner assignments was 52.30%. None
reached the observed score. The permutation tail is descriptive
because successive peaks can be dependent.

## Time displacement and proximity

| Prediction | Eligible blocks | Pairs | Singletons outside ranking | Spectrum wins | Level wins | Nearest competitor, common blocks |
|---|---:|---:|---:|---:|---:|---:|
| Fixed | 77 | 793 | 2 | 66.67% | 56.96% | 66.34% |
| −500 ms | 73 | 324 | 4 | 51.98% | 50.10% | 50.18% |
| +500 ms | 72 | 264 | 5 | 55.39% | 53.55% | 52.47% |

The final column uses only the 66 blocks with competition in all
three conditions. It compares with the closest other matched B peak
in time, giving earlier peaks priority on ties. The planned criteria
passed. **The positive shift itself exceeded its permutation reference**
(55.39% versus a 53.64% 95th percentile, plus-one tail 0.0073).
A repeating signal or locally stable acoustic conditions could preserve
spectrum at unrelated times. Candidate counts change under displacement,
so top-one rates across these rows are not directly comparable.

Separately, on the six clock-screen pairs, all 35 locked blocks gave
competition (470 pairs). Spectrum won 69.70%, versus 57.16% for level
and 58.21% and 55.74% for shifted spectra. This panel helped set the
clock correction. It is not independent validation.

## Replay

Credit the [UNH and JASCO ADEON archive](https://doi.org/10.25921/0ysj-0c90),
[Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2),
the #1060 listener and #1600 manifest. Follow the [recording
instructions](id-twoarrays-replay.md) for the main 40 FLACs in
../inputs/dual-audio. With NumPy, SciPy and soundfile run from the
repository root. Skip the first two commands for existing #1622 caches.

```sh
python3 -IB experiments/id_peakquality_data.py experiments experiments ../inputs first
python3 -IB experiments/id_peakquality_data.py experiments experiments ../inputs second
python3 -IB experiments/id_crosspulse.py ../inputs > experiments/id-crosspulse-results.txt
```

All dependencies beyond those packages are in this tree. Block CSV
lists locked windows including zero matches. Stamp identifies the A
file in the manifest. Pair CSV uses zero-based sample indices on each
file clock. Rank is the fraction beaten, ties half. Near denotes the
comparison with nearest temporal alternative. Top gives fractional
credit for first-place ties. A separate recount using sorted squared
distances reproduced all 793 primary ranks. Block counts agreed with
the prior timing-only inventory in all 342 locked block and shift rows.

[Post hoc proximity and level controls](id-crosspulse-local.md) found a weaker advantage that failed one date omission.

[Four-date transfer](id-crosspulse-interior.md) retained the ranking advantage, with a 64.73% win rate and 20.38% top-one recovery.
