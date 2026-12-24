# T-2153. Background equalization adds three May hits

[Plan 38231b595](id-hydroclock-plan.md) · [Output](id-hydroclock-results.txt) · [Retrieval](id-hydroclock-decisions.csv) · [Lag audit](id-hydroclock-peaks.csv)

**The fixed response test failed.** A frequency correction estimated
from the first file's background took May from 10/63 to 13/63 in
the following files. The other deployment's correction gave 12/63.
Neither May pair gained ten points. June stayed at 30/30 under all
four transforms. Both dates were already examined in
[#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
and [#2151](https://github.com/DenisSergeevitch/whales2human/pull/2151).
These are temporal links, with no independent biological event labels.

## Fixed candidate lists in the next minute

| Deployment | Linked / candidates per query | Raw | Corrected | Inverse | Next deployment cyclically |
|---|---:|---:|---:|---:|---:|
| May 09/10 |44 / 55|7|9|4|9|
| May 11/12 |19 / 23|3|4|2|3|
| June 15/16 |30 / 51|30|30|30|30|

Use the first 20 s block, separated from later scoring before filtering.
From seconds 1–19 take 10 ms tiles on the 48 kHz recorder A paired
by the frozen offsets to recorder B converted from 192 kHz. Exclude
tiles within 25 ms of detected peaks on either channel. This leaves
1,169, 1,406 and 1,527 calibration tiles. Demean, apply a Hann taper
and take magnitudes at 3–20 kHz. Multiply each A bin by the square
root of mean B power divided by mean A power, a fixed linear response
with zero phase. Compare cosine to all B candidates with identical
#2151 spectra and timing labels. This corrects only a stationary
magnitude ratio. Ambient fields and undetected events can enter the fit.

Across May windows equally weighted top-one was 15.85% raw, 20.75%
corrected, 9.81% inverse and 18.12% with the next deployment's fit.
Moving both cuts 30 ms earlier gave 1, 1, 3 raw hits and 1, 2, 2
corrected. The frozen lookup reproduces each #2151 spectrum winner,
candidate count and credit on both minutes and the displaced control.

## No complete digital copies in the tested transformations

For each of 194 linked impulses search ±144 samples around the frozen
offset for the largest absolute normalized correlation with the
480-sample bandpassed A excerpt. At that displacement compare the
original A samples with four direct decimation phases of B and a
rounded, int16-clipped polyphase conversion of the full B file.
No nonconstant window agreed exactly. Even the largest matching sample
fraction was 5%. Median best absolute correlation before bandpass
was .203, .262 and .522 in the next files. This narrow screen cannot
exclude other resampling, gain, filtering, fractional delay or reuse
of a signal. It does not establish hardware independence.

## Coherence and delay

A single residual lag per deployment maximized absolute summed
normalized correlation on first-block background tiles. Fitted
residuals were +30, +57 and −78 samples relative to +5, +6 and
−304 ms. Absolute mean signed correlation at the selected lag never
exceeded .008. Use this same residual in the next file for the table.
MSC is the median across 171 frequency bins of squared magnitude
of summed cross-spectra divided by the product of summed powers.
Rotation pairs B with the preceding tile cyclically.

| Next file | Background tiles | Median absolute r | MSC / rotated | Impulses | Median absolute r | MSC / rotated |
|---|---:|---:|---:|---:|---:|---:|
| 09/10 |1848|.037|.000498 / .000518|44|.047|.0290 / .0206|
| 11/12 |2597|.036|.000292 / .000293|19|.119|.0455 / .0386|
| 15/16 |2302|.036|.000371 / .000401|30|.020|.0416 / .0193|

Impulse and background support differ substantially, affecting the
coherence noise floor. Fixed lag can also miss a moving peak.
Per-impulse residuals found by the separate search above changed
between minutes. The pooled slope assumes file starts 60 s apart.

| Pair | Median lag first → next, samples | Theil–Sen slope pooled, samples/s | Within first / next |
|---|---:|---:|---:|
| 09/10 |−24 → −132.5|−1.522|−1.314 / −.727|
| 11/12 |11 → 54|+.514|−.634 / .000|
| 15/16 |−8 → 48|+.649|−.236 / −.250|

Extrapolating the first-file line gave next-file median absolute
errors 17.69, 84.87 and 69.35 samples versus 110, 43 and 56 for a
constant first-file median. The June within-file slopes have opposite
sign to the pooled slope. Variable geometry, file timing and selection
remain alternatives to clock drift.

## Matched search diagnostic

After seeing high June correlation we [specified](id-hydroclock-control-plan.md)
the same search for every displaced impulse neighborhood. On the next
files median optimal absolute r was .399, .395 and .750 against .316,
.337 and .417 off diagonal. Only 4/44, 2/19 and 29/30 genuine links
ranked first on these smaller lists. Doubling the search to ±288
samples left those counts unchanged and the June median advantage
held on both files at both widths. [Control output](id-hydroclock-control.txt)
uses minute 0 for first, 1 for next and MAE for median absolute error.
This diagnostic uses time-selected neighborhoods centered from A
anchors. It cannot measure unrestricted retrieval. Two dates sharing
a recorder and repeated impulses do not separate channel, gain,
attenuation, location or source mix. A useful next test would center
searches on every B detection with no supplied cross-device lag.

## Replay

Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use the verified WAVs from [#2149](https://github.com/alitsvin/whales2human/tree/dd95d5d452fa42b3dd4f39400c8e26cd03fb70ec/experiments)
and [#2151](https://github.com/alitsvin/whales2human/tree/a32f07df579fe7fe44603336532a3ae067b3dcb4/experiments).
Supply the two experiments directories including the original reader,
checksum manifests and #2151 decision CSV. Parent code runs in a
temporary directory. Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
p=../research-id-externalpanel/experiments
q=../research-id-hydroblind/experiments
data=../inputs/externalpanel/wav
python3 -IB experiments/id_hydroclock.py "$p" "$q" "$data" > ../clock.txt
cmp ../clock.txt experiments/id-hydroclock-results.txt
python3 -IB experiments/id_hydroclock_control.py "$p" "$q" "$data" > ../clock-control.txt
cmp ../clock-control.txt experiments/id-hydroclock-control.txt
git diff --exit-code -- 'experiments/id-hydroclock*.csv'
```
