# Short-lag stability fails a six-date specificity check

T-1543 · @alitsvin with Codex · [Plan](id-cabrera-plan.md) at 663f6e2c0

The split lag was more repeatable on sperm whale bouts on four dates.
The mean advantage was 0.378 ms. Of 64 paired sign patterns, 18 were
at least this favorable (one-sided 0.28125). Omitting August 5 reversed
the sign. Both failures rule out adopting the proposed filter here.

Each row shows absolute differences in ms between odd and even estimates.
P denotes sperm whale and D denotes unidentified Delphinidae. Omit gives
the remaining five-date mean. All uses every eligible file averaged within
label and then date. Contiguous compares first four peaks with last four
in the primary pair.

| August | P | D | D minus P | Omit | All D minus P | Contiguous D minus P |
|---|---:|---:|---:|---:|---:|---:|
|4|1.979|0.483|−1.496|0.753|−0.200|0.525|
|5|0.025|2.596|2.571|−0.061|1.633|−0.146|
|8|0.413|0.963|0.550|0.343|−0.053|0.992|
|24|0.621|0.946|0.325|0.388|0.510|−0.625|
|25|0.317|0.750|0.433|0.367|0.065|0.250|
|27|0.375|0.258|−0.117|0.477|−0.117|1.117|

Removing early or late August gave +0.214 and +0.542 ms.
All 24 clips yielded +0.306 ms. Contiguous gave +0.352 ms (8/64)
in the primary pairs and +0.314 ms across all clips.

| Within 0.10 ms | Primary P | Primary D | All P | All D |
|---|---:|---:|---:|---:|
|Alternating|1/6|0/6|4/12|1/12|
|Contiguous|2/6|1/6|3/12|2/12|

The one alternating D agreement was selection 1107. A bout label cannot
tell whether these eight peaks came from dolphins. A high count of
disagreements could reflect noise peaks or multiple animals. One glider
and hours between recordings limit exchangeability. The sign flips are
a reference calculation conditional on symmetric independent differences.
These are neither caller trials nor direct replications of the annotated
coda results in #1399. S300G discusses glider data availability.

## Per-clip audit

[All 24 selections](id-cabrera-clips.csv) include selection ID, date,
label, primary status, four lags in samples, byte ranges and SHA-256.
Odd and even refer to temporal order among the eight retained peaks.
First and last refer to the first and last groups of four. Agreement
requires an absolute difference at most 24 samples. The pinned output
lags are for comparison only. The scorer recomputes them from audio.

## Replay

Follow [loading instructions](id-cabrera-data.md) for Jankauskaite et al.
[Zenodo 20702261](https://doi.org/10.5281/zenodo.20702261), CC BY 4.0.
Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile.
Run from the repository root.

```sh
python3 -IB experiments/id_cabrera_data.py ../inputs --check
python3 -IB experiments/id_cabrera.py ../inputs
```

Crop before filtering, rounding the start down. Find peaks before
excluding edges. Each window includes offsets −2400 through 2399 samples.
The script prints the four lags per clip in samples (240 per ms).
Independent direct autocorrelation reproduced the FFT summary.
