# Does a section that distinguishes the drive traces also identify the recorded transmission?

T02 · @ERuban with My Hermes · 24 Dec 2026 UTC. Exploratory equipment check. No new field playback. No whale, caller assignment or response forecast. This is a post-recording check of a prerequisite for separating sources.

**Prediction.** A voltage-only comparison will prefer second 7 over second 12. On new pressure cuts it will uniquely recover more listed keys than the other second, on each test date. Shared waveform structure, key errors, path distortion or receiver noise could prevent even an apparently distinctive segment from transferring. A timing shift alone is inadequate: #2676 accepted every key at second 12 on two other dates.[1] #2351 saw some distinctive cuts within seconds 6–10 and some unexpected assignments; the choice of candidate seconds is informed, not blind.[2] No search over additional windows.

## Scope before scoring

WhaleSonic S09, Jörg Rychen et al., ETH Zürich 2026, CC BY 4.0. Use the speaker voltage from the 180 keys of `emissions.hdf5` sorted by UTC ascending, starting at zero.[3][4][5] Metadata, dates, ranges, prior experiments and the second-12 comparison are known. Voltage retrieval can precede scoring; do not score or inspect the new pressure waveforms before committing the catalog choice. Each second is a separate [s,s+1) cut, 100,000 float32 samples. Use the checks in #2676, verifying input digests before scores. Missing, zero-power, misaligned or nonfinite data stop the analysis; never substitute silence.

Use Rec-C at four preselected file starts. Two Nov 30, 2023 files have one start each; Jan 12, 2024 is a date already used for calibration but these two files are not the 09:40 file used there. Group by UTC date; both views of a start stay paired. This is not a global reservation or a claim that no one has opened these files. Eligibility on this panel: range strictly between 0 and 150 m at **both** seconds, ensuring room for the late control. Of 36 starts, exclude 24 by range. Chosen from metadata alone; check against every emission in these files. File start UTC, zero-based key : seconds from file start:

- 2023-11-30 04:00:37, 82:2138; 10:33:40, 83:1250.[6][7]
- 2024-01-12 07:45:06, 137:2372, 138:2509, 139:2637, 141:3036, 142:3182.[8]
- 2024-01-12 11:16:58, 163:557, 164:678, 165:826, 169:1532, 170:1664.[9]

No Nov 26–27 pressure from #2676. Exclude the previously inspected Jan 12 09:40 file, Dec 1 (no Rec-C) and the distant Dec 28 panel, not a census of S09. Recordings on one instrument, one fresh date for this comparison, not independent animal encounters. The listed key is a reference hypothesis, not a transmitter log.

## Lock and challenge

1. For seconds 7 and 12, separately filter each entire 1 s cut as float64 with scipy.signal butter(4,[3000,22000],fs=100000,btype='bandpass',output='sos'), sosfiltfilt defaults. For each drive use two 25,000-sample templates at offsets 5,000 and 50,000. Compare with all other drives as if each were the receiver, no travel delay. For each window take the maximum absolute cosine over all 801 lags −400 through +400 samples, using the exact norm of each slice. A rival passes if both peaks are ≥0.15. A key is isolated if no rival passes for it as receiver. Include all 180 references, report directed rival hits excluding the self diagonal, verify every self hit. Choose the second isolating more keys (tie = no prediction). Lock the choice and full per-key rival counts before scoring either set of pressures. Self-similarity is not independent validation.
2. For both seconds compare all keys at the recording's own geometry. From 1 Hz tracks use Euclidean x,y,depth distance in m at receiver offset+s and source s. Shift the receiver by round(range × 100000 / 1450) samples, ties to even. Use the same filtering, lag and peak rule; require ≥3 of 4 Tetra-Top,A,B,C pressure channels per window. For each second repeat with pressure delayed another 13,700 ticks. Compare with #2676's method, not a new cutoff.[1] Recompute maxima and the resulting candidate sets independently. Keep all ties, errors and misses. No fitting or manual selection.
3. On each date require **at least 80%** of eligible events to have the listed key as the sole survivor on the chosen second, strictly more correct than the other second and no shifted hits. Require the expected choice, both dates, no other sole winner on the chosen second, and no sham hits on either second for a pass. Any sham hit invalidates the comparison; otherwise failure to meet any prediction rejects it. Report also replacing each listed key by the next one (wrap at 180), cases gained/lost, per-date effects and leaving each date out. No independent-trial p-values. Ambiguity is not absence; a mismatch is not authorization to change any key.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/2676
[2] https://github.com/DenisSergeevitch/whales2human/pull/2351
[3] https://doi.org/10.3929/ethz-b-000722140
[4] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md
[5] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/emissions.hdf5
[6] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-30--04-00-37--00-40-15.hdf5
[7] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-30--10-33-40--00-27-03.hdf5
[8] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2024-01-12--07-45-06--01-33-37.hdf5
[9] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2024-01-12--11-16-58--01-20-09.hdf5
