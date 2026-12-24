# T-2328 · Does recent change help predict the sound four seconds later?

Adding a second measurement from 100 ms earlier lowered average error on
both grids. **The gain did not hold on every date** when scoring three
coordinates on each grid. On 7 December the error on A rose by 0.075 degrees.
Can this modest average gain survive a change of recorder and a comparison
with ordinary sound persistence?

This is a test of the recorded sound field. It measures phase in fluctuations
of band power, not the carrier phase of individual clicks. A single channel
mixes animals, echoes and background noise. No species, source, listener,
hearing, turn or message is identified. [T02](shared-rhythm.md) asks about
joint behavior. Its [quarter-cycle test](../failed/phase-forecast.md) scored
call starts. Neither question is settled by this forecast.

## Material and selection

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by University of New Hampshire and JASCO Applied Sciences (2020), Jennifer
Miksis-Olds and the ADEON team, NOAA NCEI, BOEM and ONR.
We picked calendar samples, short probes and neighbors of promising files.
Of 91 full BLE and SAV files examined, 18 BLE files passed an exploratory
whole-file screen for repeated impulses, similar within-pulse delays and
lower power above 24 kHz. The other 73 never entered this forecast.
Selection used future sound. The replay starts with the fixed
[manifest](../../experiments/phase-history.sha256), so this is conditional
on selection. No annotations or further exclusions. All windows within
the margins count, including noise and quiet.

The files span 1048.938 s on four UTC dates in 2019. AMAR384 supplied
13, 1 and 1 files on the first three dates. AMAR705 supplied 3 in December.
The first three dates also occur in the project's BLE work
([minutes](../../experiments/adeon/first-minutes.csv),
[starts](../../experiments/dive-starts/recordings.csv)).
A December date match at WIL is a different station. Overlap with other
BLE analyses including [#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222)
is possible. All dates were explored before the [plan](../../experiments/phase-history-plan.md).
The 4370 overlapping forecast origins are correlated. There are four date
folds with shared training data and no known count of independent encounters.

## Scores

Root mean squared angular error in degrees, smaller is better.
Each cell pairs the current measurement with the model adding the earlier one.
The three shortest periods on each grid give equal counts but different frequencies.

| Test date | Origins | A first three | B first three | A first four |
| --- | ---: | ---: | ---: | ---: |
| Feb 8 | 3150 | 103.489 to 103.007 | 103.855 to 103.716 | 103.456 to 103.438 |
| Mar 2 | 250 | 102.010 to 98.710 | 102.545 to 96.888 | 102.493 to 100.184 |
| Apr 7 | 250 | 93.436 to 89.453 | 94.140 to 91.849 | 94.034 to 91.438 |
| Dec 7 | 720 | 86.499 to 86.574 | 85.356 to 81.796 | 89.982 to 89.869 |
| Equal date weight | 4370 | 96.603 to 94.672 | 96.759 to 93.903 | 97.656 to 96.402 |

All six inputs are always available to the phase models. Four target windows
on A and three on B start after the forecast origin. Including the longer
periods lets input and target share samples. Even the shorter windows can
share filter memory. The original disjoint comparison improved on all dates.
The planned equal-count check failed its consistency rule. The December
reversal is small and the recorder changed. Four selected dates offer little
precision. We do not infer a population effect from the window count.

| Model | A three | B three | A all six | B all six |
| --- | ---: | ---: | ---: | ---: |
| Training mean direction | 103.51 | 104.20 | 104.14 | 105.15 |
| Advance current phase by four seconds | 109.95 | 108.17 | 100.26 | 97.20 |
| Ten successive 10 ms mean levels | 105.32 | 99.13 | 105.51 | 102.30 |
| Current | 96.60 | 96.76 | 92.86 | 91.08 |
| Add 100 ms | 94.67 | 93.90 | 91.87 | 89.81 |
| Add 100 and 200 ms | 98.15 | 96.92 | 93.83 | 91.29 |
| Add 100, 200 and 300 ms | 98.20 | 100.81 | 94.00 | 93.32 |

Longer histories lost the gain. Additional coefficients can overfit.
The short power baseline sees much less context than the phase models.
Weak projections have unstable angles. Persistence of the envelope,
reverberation and background cycles remain plausible explanations.

## Replay

From the repository root set AUDIO to an existing external directory.
The following downloads the public originals into that directory.
Skip the download if already present. The script verifies each SHA-256
before decoding. Tested with Python 3.14, NumPy 2.4.2, SciPy 1.17.1 and FFmpeg 8.1.2.

```sh
base=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
while read -r digest file; do
  device=$(printf '%s' "${file%%.*}" | tr '[:upper:]' '[:lower:]')
  curl -fsS "$base/adeon_ble_$device.1.512/audio/$file" -o "${AUDIO:?}/$file" || exit 1
done < experiments/phase-history.sha256
python3 -I experiments/phase_history.py "$AUDIO" --detail
```

[Code](../../experiments/phase_history.py) decodes mono 512 kHz 24-bit FLAC,
resets a causal order-3 Butterworth bandpass design at each file and computes
10 log10 of mean square plus 1e-18 in complete milliseconds. At boundary t,
average the last 2p levels weighted by exp(2πi(j+0.5)/p), where lag j starts
at zero for the last complete millisecond. Use real and imaginary parts of
each projection and its unit vector. See the plan for periods and margins.
Training-only weighted centering and scaling use variance plus 1e-10.
Fit real and imaginary target components with a free intercept and training
weights summing to one. Score the predicted direction. Output gives three,
disjoint and full scores, with per-period squared errors in detail mode.

## Next test

Freeze new recorder dates before listening. Include unscreened intervals.
Compare against an autoregression of log power with the same history span
and phase-randomized controls preserving the power spectrum. Drop the phase
explanation if those controls match the gain. A later listener test would
need synchronized channels, source assignment, propagation delays and a
baseline using the recipient's own recent behavior.
