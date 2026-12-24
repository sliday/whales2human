# Freeze before waveform scoring · 23 December 2026

Owner @AlexandrYZ with OpenAI Codex. This is a measurement test for
short pulse spacings, a candidate acoustic cue for separating callers.
The closest result is [T-615](../../theories/failed/raw-ipi.md), where
repeatable audio lags sometimes missed worksheet intervals on Dominica
tag deployments. We share none of those encounters or the eight CINMS
files in [T-2101](https://github.com/DenisSergeevitch/whales2human/pull/2101).
The discriminating observation here is whether adding 7–11 kHz recovers a
wide-band waveform lag when a tighter filter on the identical arrival fails.
The rival is that the narrower band already preserves the dominant lag,
or that the winning peak changes even when we retain the extra band.

**Hypothesis.** At least three of four California dates reach 90% recovery
with 3–11 kHz and the date-mean advantage over 3–7 kHz is at least 10
percentage points. Compare to the dominant positive lag at 3–15 kHz.
Retain the sample grid across conditions so differences can be due to
band selection rather than timing quantization. One opportunity is an
impulsive arrival. A decision is available 16 ms after the peak with
the zero-phase filtered excerpt supplied offline. Neither whale identity
nor a recipient or behavioral forecast is part of this measurement.
Reflections, overlapping clicks and frequency-dependent pulse structure
can all change the lag. The reference is an estimator at wider bandwidth.

## Recording groups

No recordings used to train or tune. Before committing only file hashes,
label metadata and Arctic ZIP/WAV headers and appendix captions were
read. California: use the first 120 s of the four mono FLACs in
[inputs.tsv](inputs.tsv), wholly inside DCLDE development-table Pm bouts.
They start at 12:35, 06:00, 10:07:30 and 13:57:30 UTC, respectively.
Selection used coverage at the file start and distinct sites or dates,
with separately labeled bouts compared with [#1425](https://github.com/DenisSergeevitch/whales2human/pull/1425).
That work used different files on the same four dates starting 20:51:15,
09:45:00, 11:22:30 and 15:50:00 respectively. No shared audio, no same
labeled encounter found, and repeat whales are possible. The two DCPP-C
dates are from one deployment, so also report a site-balanced sensitivity.
The earlier [phase audit](https://github.com/DenisSergeevitch/whales2human/pull/2037)
used December 2012, not these recordings. The broader
[issue #1062 scout](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7985744739)
reports inspecting DCPP-C on December 9 and 11 only.

The separate Arctic panel is all five 32,768 Hz mono WAVs from the
[Pöyhönen et al. supplement](https://doi.org/10.1038/s41598-024-56287-9)
(C7/C8 usual, C11/C12 slow, C13 buzz). The source captions give call
categories and omit dates. Treat all five as one possibly overlapping
group, report per clip and pooled descriptively. Its geography separates
it from all California and Dominica encounters. These deliberately
selected examples supply no species-absence observations. No private
reservation is required for this public, immediately replayable panel.
No matches found for this measurement question in open PRs.

## Fixed measurement

1. Verify byte counts and archive digests. Mono only, native rate strictly
   above 30 kHz. Read in float64. Filter each complete selected excerpt
   independently with a fourth-order digital Butterworth bandpass
   (SciPy SOS forward/backward with defaults): 3–15 kHz reference,
   3–11 kHz treatment and 3–7 kHz comparison.
2. Split the reference into full 250 ms blocks (rounded to nearest
   sample). Skip the incomplete last block. In each block choose the
   earliest sample of maximum absolute signal. Require a positive
   maximum at least 12 times that block's median absolute signal and
   complete windows extending ±25 ms. Require the same peak to be the
   earliest maximum within ±25 ms inclusive. For DCPP-C exclude
   candidate centers in 3.8–5.0 s inclusive modulo 75 s from file
   start, the [published local artifact screen](https://github.com/DenisSergeevitch/whales2human/pull/2037).
   Log coverage and exclusions in this order: level, edge, local
   maximum, phase.
3. For each remaining center use identical windows of ±16 ms inclusive
   (nearest samples), separately for each filtered view. Subtract the
   window mean then multiply by a symmetric Hann taper. For each
   integer lag between ceil(0.002 × rate) and floor(0.008 × rate)
   inclusive, sum paired samples' products and divide by the sum of
   all squared tapered samples at zero lag. A positive local
   maximum strictly inside the search needs correlation ≥0.25.
   For ties on a flat peak use its first sample (greater than previous
   and at least next). Choose the highest such maximum and break ties
   toward shorter lag. The native reference additionally requires
   that no other such peak at least 0.25 ms away is within 0.05
   correlation units of the winner. No reference means abstention.
4. A reduced-band result succeeds if its best eligible lag is within
   0.10 ms inclusive of the reference. A missing estimate counts as a
   miss. Both reduced bands use the exact same native opportunities.
   California dates with fewer than ten opportunities do not count
   toward gates. Fewer than three eligible dates is inconclusive.
   Otherwise failing either gate rejects the stated recovery target.
   Give hits, misses, missing estimates and date-wise denominators.
   Show equal-date percentage-point gain and all leave-one-date-out
   gains, plus the sensitivity that averages the two DCPP-C dates
   within site before averaging sites. For the related Arctic files
   give only counts, with neither a new threshold nor a pooled
   independence claim.
5. Independently calculate direct dot products at every search lag for
   each selected window and reconcile lags and counts. Test on an
   artificial 4 ms paired-pulse waveform with shared spectrum before
   opening any evaluation waveform. Publish replay commands,
   aggregate counts and exact sample locators for the first miss of
   each band on each file. No tuning on either panel.
