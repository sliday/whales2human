# Does a short delay profile survive a different recorder?

Exploratory hardware check on Jankauskaite et al.
[HydroMoth](https://doi.org/10.5281/zenodo.17282717), CC BY 4.0.
[#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575)
screened encounter eligibility. The deployment table and annotations
show three paired windows, species and group counts only. No sound
examined yet. This tests measurement stability on transients inside
echolocation annotations. No verified caller or coda labels.

Use only the six full 55 s WAV members starting at UTC 2024-05-12
09:26 (B_D09/10) and 09:55 (11/12), and 2024-06-13 12:56 (15/16).
Fetch complete individual members by bounded HTTP ranges (~26 MB
compressed combined). Require 206, exact byte range and length, ZIP
member name, CRC, size and mono 16-bit 48/192 kHz PCM. Stop on failure.
Keep the two May windows together by date.

Convert 192 to 48 kHz by polyphase filtering. Use fourth-order
Butterworth 3–20 kHz bandpass, zero-phase, separately on disjoint
[0,20) and [20,55) s blocks. Fit one offset by max normalized
cross-correlation of 1 ms log RMS envelopes within ±2 s using only
seconds 3–17 of the first receiver and the first block of the second.
No drift fitting or retries. Report correlation and offset.

Test seconds 23–52. Detect absolute peaks independently at >=8 median
absolute deviations in Gaussian units, spaced >=50 ms. Use nearest
second-recorder peak to each first within 3 ms after correction.
Report coincidence coverage against nominal UTC (simple baseline),
offset ±0.5 and ±1 s, and the next window's second recorder cyclically
with its own offset estimated on the first block. Compare only the
common first-recorder anchors with full search and feature support.

Adapt [#1399](id-pulse-plan.md) to 48 kHz on each paired mark.
Use 10 ms demeaned windows beginning 2 ms before the peak. Take the
strongest absolute energy-normalized autocorrelation lag in [2,5) ms
and the 30 maxima in successive 0.1 ms bins. Report peak agreement
within 0.10 ms and profile cosine similarity. Compare against rotating
the second features one match forward within window and a fixed
median second delay from first-block detections for peak agreement.
Show counts by window and equal window means within date.

Require >=10 matched marks per window, coincidence above every shifted
and other-window control, and both higher profile similarity than the
rotation and higher peak agreement than rotation and median in each
window. Nominal UTC can tie correction. If insufficient, report the
shortfall and avoid claiming repeatability. Shared background and
broad annotation bounds prevent attribution to any animal.

## Diagnostic after observing three positive comparisons

Keep offsets and matches fixed. Compare the observed peak and profile
agreement with all nonzero cyclic rotations of each second sequence.
Repeat on the same windows moved 30 ms earlier on both receivers to
check background agreement, reporting paired minus mean rotation and
the number of rotations at least as high. Do not treat rotations as
independent replicates. Count clipping at the original PCM rails for
each full file. No change to the primary criteria.

## Sensitivity after the rotation diagnostic

Drop the single matched event with the largest absolute filtered
48 kHz peak in each window (first on ties). Recompute the same peak
and profile contrasts against the remaining rotations. Also describe
temporal concentration using consecutive matched 48 kHz times no more
than one second apart, retaining singletons and reporting the median
gap. This is a fixed descriptive grouping, without source labels or
a claim of biological click trains.
