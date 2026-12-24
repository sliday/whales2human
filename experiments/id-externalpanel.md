# A delay profile survives the recorder change more consistently than its largest peak

[T-2149](https://github.com/DenisSergeevitch/whales2human/pull/2149) · [Plan 08bdd80c3 and diagnostic additions](id-externalpanel-plan.md) · [Counts](id-externalpanel-results.txt) · [Matched samples](id-externalpanel-matches.csv) · [Source and terms](../SOURCES.md#s2149h-hydromoth-paired-deployments)

**Keep the profile for cross-recorder checks.** In three short paired
windows, mean cosine similarity of the 30-bin autocorrelation profiles
exceeded every nonzero cyclic shift. The strongest lag agreed within
0.10 ms on only 28/101 matched transients. The first window's peak
agreement was equaled or exceeded by 10 of 33 shifts.

This is a measurement check inside broad species-level echolocation
annotations. [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575)
screened encounter eligibility. There are no independent caller IDs or
precise click labels. Shared transients may include other sounds.

## Time alignment on a separate segment

Use 55 s per receiver and window. Downsample the 192 kHz channel to
48 kHz and filter both at 3–20 kHz separately before and after 20 s.
Estimate a single offset from 1 ms log RMS envelopes on the first
block. Test 48 kHz anchors at seconds 23–52 against the other device
within 3 ms after correction. The offset is added to the 48 kHz time.
The shifted controls add ±0.5 or ±1 s. The next window's second
recording uses its own calibration against the first.

| Deployments | Offset ms | Matched / anchors | Nominal UTC | Largest shifted count | Other window |
|---|---:|---:|---:|---:|---:|
| B_D09/10 |+5|34/178|8|3|3|
| B_D11/12 |+6|34/124|0|2|1|
| B_D15/16 |−304|33/80|0|3|1|

The three windows passed the prespecified minimum match and comparison
checks. The offset can include clock and propagation effects. Matches
are conditional on detection by both devices. Unmatched peaks remain
unclassified.

## Profile and peak controls

Use [#1399](id-pulse-plan.md)'s 2–5 ms lag range on 10 ms windows,
demeaned and energy normalized. Rotate the second sequence one match
forward. The peak baseline uses the second recorder's calibration
median. Compare profile cosine **differences** because even background
windows have high raw similarities.

| Pair | Peak hits | Rotated | Median | Cosine | Rotated cosine |
|---|---:|---:|---:|---:|---:|
| 09/10 |6|1|2|.841|.763|
| 11/12 |11|6|1|.863|.835|
| 15/16 |11|3|3|.924|.857|

[Post-score check a4cb0724b](id-externalpanel-plan.md) compared all
rotations. The matched cosine minus the mean over rotations was +.090,
+.041 and +.081. Moving both windows 30 ms earlier gave −.003, −.002
and +.002. Peak agreement in the first window reached 6/34 even in
that earlier segment. No full WAV contained a sample at a PCM rail.

[Further check 8b75483ee](id-externalpanel-plan.md) removed the loudest
matched 48 kHz event per window. Cosine differences remained +.085,
+.039 and +.079 and exceeded every rotation. With consecutive gaps
up to one second, 95/101 matches fell in 17 groups of two or more,
including a group of 19 in June. These are descriptive time groups.

Only two dates contributed. Both May windows used the same pair of
devices. The 48 kHz device recurred in June with a different 192 kHz
device and gain changed from low to low-medium. Date, gain, source
mix and device differences cannot be separated. Rotations and marks
are dependent. The data cannot establish recognition across animals
or separate a whale's impulse shape from the shared acoustic path.

## Replay

Jankauskaite et al., [HydroMoth dataset](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Full author
credits in S2149H. Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and curl.
The fetcher requests six bounded archive ranges (~26 MB combined),
checks HTTP status, range and size, verifies ZIP headers, CRC and PCM
format, and reuses local files after validation. WAVs stay outside git.
Sample indices use the common 48 kHz timebase, starting at zero.

```sh
set -o pipefail
python3 -IB experiments/id_externalpanel_fetch.py ../inputs/externalpanel/wav | cmp - experiments/id-externalpanel-hashes.txt
python3 -IB experiments/id_externalpanel.py ../inputs/externalpanel/wav | cmp - experiments/id-externalpanel-results.txt
git diff --exit-code -- experiments/id-externalpanel-matches.csv
```
