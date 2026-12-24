# Does a background channel response explain the June spectral success?

Exploratory follow-up on Jankauskaite et al.
[HydroMoth](https://doi.org/10.5281/zenodo.17282717) CC BY 4.0.
[#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
used envelope alignment and delay profiles. [#2151](https://github.com/DenisSergeevitch/whales2human/pull/2151)
got 7/44 and 3/19 in May and 30/30 in June using FFT magnitude.
All scores seen. Here measure digital similarity, phase coherence,
lag stability and transfer of a fixed linear spectral correction.
No source, identity, species or action prediction.

## Freeze retrieval first

Use the #2149 and #2151 55 s WAV pairs B_D09/10, 11/12 and 15/16
(May 12 09:26 and 09:55, June 13 12:56 UTC 2024 and the following
minute). Use #2149 polyphase 192 to 48 kHz conversion and order-four
zero-phase Butterworth 3–20 kHz filtering separately on [0,20) and
[20,55) s. Keep absolute peaks >=8 MAD / .67448975 apart by >=50 ms.
Match 23–52 s queries to the nearest 22–53 s candidate within 3 ms of
the frozen +5, +6 and −304 ms offsets. Stop on any disagreement with
#2151's second-file spectrum trial keys, candidate counts or winners.

For each pair learn only from first-file first-block background.
Use adjacent 480-sample tiles starting at integer seconds 1 through
just before 19, mapping B by the frozen offset. Exclude either tile
if any detection in that channel lies within it or within 25 ms
of either edge. Require >=100 paired tiles. Demean and Hann-window
each, take FFT bins 30–200 inclusive. Multiply A magnitudes by a
fixed nonnegative diagonal response sqrt(mean B power / mean A power)
per bin. No phase correction or tuning. Retrieve by cosine over all
unchanged B candidates in the next file with 480-sample windows
starting 96 samples before the mark. Ties split. Compare uncorrected,
corrected, reciprocal correction and the next pair's correction
cyclically. Require >=10 percentage point gain over raw and both
controls in each May pair to support a correctable fixed mismatch.
June ceiling is diagnostic. Report by pair and equal-window date.

## Diagnostics separate from ranking

Fit a constant residual lag maximizing absolute summed normalized
correlation over calibration background tiles. Compare the 480 A
samples with corresponding B starts ±144 samples, demeaning and
normalizing each segment. Use earliest maximum and report mean
signed coefficient. Hold fixed across both 23–52 s blocks.
Compare impulse tiles anchored on A (−96 samples), and background
10 ms tiles over those same seconds applying the same exclusion.
Report median absolute normalized correlation and median across
3–20 kHz bins of magnitude-squared coherence |sum(conj(A) B)|² /
(sum |A|² sum |B|²) on Hann spectra. Rotate B tiles one place
as a control. Also report raw and corrected retrieval on background
windows 30 ms before the next-file marks as in #2151.

Diagnose time-varying lag separately per impulse by strongest absolute
normalized correlation within ±144 samples of the original offset.
Report median and interquartile range of residual lag and absolute
correlation by file. Fit a descriptive Theil–Sen slope (sample lag per
second) over impulses in both files using nominal 60 s separation.
No fitted impulse lag enters retrieval. Test literal PCM agreement at
each locally aligned impulse before bandpass against four 192 kHz
decimation phases and rounded polyphase conversion (whole file).
Count identical nonconstant 480-sample windows, maximum exact sample
fraction and median best absolute correlation. These checks cover
specific copy mechanisms only. Propagation, shared sound and selection
can change all diagnostics. Two dates cannot identify a device effect.
