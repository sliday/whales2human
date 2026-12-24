# Does a second spatial component reveal a second broadcast?

T02 · @ERuban with My Hermes · 23 December 2026. Exploratory measurement test. A detector for a second caller must not simply respond to a reflection or to adding two noisy cuts. #2264 could rank artificial mixtures but missed most at the chosen operating point.[5] #2292 used a single monitored speaker to check a proposed reflection gap.[3][4] Reuse its January recordings **only to set thresholds**. On two other dates, ask if changing just the pairing of identical recorded pieces reveals that the two pieces came from different broadcasts. Neither result establishes receipt, whale identity, intent, or the timing of a response.

## Material and prior inspection

The S09 guide describes 21 s test transmissions.[1][6][7] The 180 start keys in emissions.hdf5 are at least 27 s apart. No labeled simultaneous pair here. I compared start keys and coverage by filename in the recording directory.[9][10] Of dates with at least three complete transmissions in one file, use the two **non-January** dates with all Rec-C 3D ranges at second 6 below 250 m. I read recording metadata and ranges before choosing this near-field panel. On Dec 28 two of three are over 1.8 km away.[13] Another Jan 12 file is still the same date.[8] No field playback. No claim that these dates are globally unused.

- Jan 12, 2024 09:40:29 UTC, offsets 1423,1586,2063 s (0,1,4 of 17), previously scored for pressure and voltage. I saw January cross-drive correlation peaks below .05 in equal-index and half-shifted quarters of a second. No spatial rank scores seen.[2][4]
- Nov 26, 2023 11:28:02 UTC, 284,832,962,1095,1247 s and Nov 27 21:35:43 UTC, 522,825,1012,1174 s: all transmissions. No November waveform outcomes viewed in designing this test.[11][12] Transfer backwards across dates, not prospective replication. One instrument, neighboring days and possibly recurring paths. No tuning on either. Number broadcasts within each date from zero in this listed order.

Extract Rec-C Tetra-Top,A,B,C (Pa), drive (V) and 1 Hz ranges. Require common timestamp origin for the four recorded channels, distinct sensor serials, integer-second schedule, 100 kHz. Pin decoded slices, not the whole archive. Take seconds [5,11) after each start and apply SciPy float64 butter(4,[3000,22000],fs=100000,btype='bandpass',output='sos') with sosfiltfilt defaults per trace. Reject corrupt/nonfinite, incomplete or zero-norm inputs by stopping. Report longest run of identical raw samples at a per-trace absolute maximum across pressure inputs as a clipping warning, not a saturation test. Known schedule and approximate path, offline, not animal time. For each of 16 source starts t = 6 s + j × 250 ms, take 25,000 samples from t on drive and from t + D on **all four** pressure traces, D = round(range at floor(t) × 100000 / 1450) ticks (ties to even). No per-channel or phase correction. Multipath, motion, transfer changes and ambient sound remain.

## One observation, four assignments

For each pair of different broadcasts a<b within date and j=0..7, take early windows j from both and late windows j+8 from both. Add early and late four-channel pressure arrays sample for sample. No wrapping. The two diagonal assignments aa,bb use one broadcast each, the two crossed assignments ab,ba use two. Each original piece occurs once per class. These are constructed mixtures, not independent simultaneous speakers. Compare untouched singles too. Three level panels:

1. **Primary**: as recorded, no scaling. These are not measured simultaneous levels.
2. Equal energy: divide each cut by its Frobenius norm before summing.
3. Weak late component: as in 2, additionally multiply the late cut by 10^(-12/20).

Hypothesis: different broadcasts should contribute distinct spatial patterns at the same frequency. For each single or sum, reshape into ten successive 2500-tick frames. Multiply by np.hanning(2500), take unscaled real FFT, keep integer bins 75..550 inclusive. Per bin, X is 10 frames × 4 channels. Score = 1 − sum of largest eigenvalues of X* X over bins / sum of traces over bins. Large means less of the energy lies in one spatial pattern per frequency. Compare a stereo version using only Top,A on the **same mixtures** with the same four-sensor normalization. No access to the voltage while scoring. Second readout: require both crossed scores strictly above both diagonal scores on a rectangle. Any additive early + late score has identical class sums and cannot do this. Count ties as failures. Also give the first counterexample by pair and j. This is a diagnostic, not a detection rule.

## Decision, falsification and guards

For each detector separately, set one strict > cutoff on January: maximum of the four nearest-rank 95th percentiles for singles and the three diagonal panels (sorted item ceil(.95 n) counting from one). Save the cutoffs before scoring November. All scores enter unrounded, compare ties strictly. Report singles once per original; count each diagonal once per broadcast and j, not once per partner. All crossed cases get equal weight within date, average November dates equally, show both dates (each omits the other). Equal number of windows per broadcast and directions per pair. Do not pool dates as a test. Print hits, misses, false alarms for singles and each diagonal panel, and rectangle wins. No independent-trial intervals. Require on **each November date** ≥75% crossed hits at recorded levels and ≤5% alarms separately for singles and recorded diagonals. For four-channel added value require ≥5 percentage points more mean sensitivity than stereo **and** pass the primary gates. Other levels are stress tests, same cutoffs; not alternative endpoints.

After locking detections verify drive support, never change the scored cohort. Within ±400 ticks of D inclusive find maximum absolute cosine of the 25,000 drive samples with a same-length pressure window on each channel. Count support if ≥.15 on at least three channels. Count the same check with pressure 13,700 ticks later. Require ≥75% supported per broadcast and ≤5% sham support per date. For each early/late drive pair in every assignment compute max absolute **linear** correlation at all lags divided by full norms. Flag >.10; require ≤5% flagged per class per date at unique pairing weights. Otherwise label attribution inconclusive and still print the digital result. A supported cut need not contain just that source. Guard thresholds informed by the seen pilot and January drive check. Check every issue independently via SVD vs eigenvalues and selected correlation peaks by direct inner products. Report common-control switches for stereo vs four, and the effect of equalization on the same cases. Stop after these tests. Even a pass needs simultaneous, independently logged emitters with natural echoes on new equipment before interpreting whale recordings.

## Sources

[1] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md
[2] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2024-01-12--09-40-29--01-18-54.hdf5
[3] https://github.com/DenisSergeevitch/whales2human/pull/2292
[4] https://github.com/ERuban/whales2human/blob/14be886d1c11f53c9e73c5293bdd79a9e627f89b/experiments/mirror-angle/README.md
[5] https://github.com/DenisSergeevitch/whales2human/pull/2264
[6] https://doi.org/10.3929/ethz-b-000722140
[7] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md
[8] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2024-01-12--11-16-58--01-20-09.hdf5
[9] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/emissions.hdf5
[10] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings
[11] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-26--11-28-02--00-24-58.hdf5
[12] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-27--21-35-43--00-27-37.hdf5
[13] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-28--17-08-10--01-16-10.hdf5
