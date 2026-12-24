# Does normalizing by earlier detected peaks improve cross-recorder retrieval?

Local follow-up to #2151 and #2154 after seeing the #2155 spectrum
results. #2153 estimated a transfer function from paired background
tiles in an earlier file. #2156 tested consecutive distinct events.
Here use separate unmatched peak populations on each recorder to
estimate a scale for each FFT bin. No shared times in the correction.

## Fixed inputs and transforms

Replay the six later #2154 windows as primary and all queries in
the three next-minute #2151 files separately. Reproduce the #2155
raw spectral winners, gap decisions and temporal matches. Split
each WAV before filtering as in #2149. Use only its first 20 s for
normalization. Detect peaks by the existing rule, retain 1–19 s,
and take the per-bin median of unit-normalized 10 ms demeaned
Hann magnitude spectra at 3–20 kHz. Divide later spectra by that
recorder's median and unit-normalize again. Also use the identical
transform with nonoverlapping 10 ms background tiles within 1–19 s,
excluding tile centers within 20 ms of any detected peak. Require
at least three reference spectra and positive medians, otherwise
report unsupported. No test-window estimates or parameter tuning.

## Test

For each A peak at 23–52 s rank every B candidate at 22–53 s
by cosine distance. Use no clock offset, time labels or temporal
differences for ranking. Save choices before consulting links.
Use at least three candidates and positive relative gap. Match
the raw issue count (gap above 0.20457400070136805) separately
inside each file, retaining highest relative gaps and averaging
boundary ties. As a secondary check show that fixed cutoff on
each transform. No calibration claim.

Compare agreement, wrong linked offers and unlinked offers by
file and date. Show top-one on all linked queries even at zero
budget. Use #2155 fixed 3 ms temporal reference and its local
clock sensitivity. A useful transfer would improve matched
agreement on both dates of the later panel, including after any
one file omission with positive budget. Compare to background
normalization for specificity. These are dependent recordings
of transients. Links do not verify physical origin or identities.
