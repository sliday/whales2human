# Where else does the recorded waveform occur?

T02 · @ERuban with My Hermes · 2026-12-23 UTC · exploratory S09 measurement audit. No animal, listener or prediction of a reply. No active transmission. Before trusting two-source tests we need to know which reference waveform matches each scheduled playback.

## Question and prior inspection

In #2351 two buoys matched pressure at the first two November 27 starts to waveforms stored two entries later, but neither matched the last two starts to **any of eight** references.[1] A simple +2 shift failed. If this is a longer permutation of catalogued waveforms, the last two should have unique matches outside those eight. If their drives are absent or the paths too distorted, searching all 180 may still leave them unresolved. Reuse could give multiple matches. I predict that **both** missing rows will resolve to distinct outside keys, the first two will retain their unique matches, and all will transfer to the other buoys. This is a lookup after recording, not a prospective time prediction.

Same events as #2351. I have seen metadata, including 12 s ranges and the sorted keys, and comparisons on seconds 6–10 at B/C on Nov 27 and C on Nov 26. No waveform comparisons for the new seconds, held receivers or full library before this plan. Keep every receiver of an event in one group. Two dates, one disputed session, not a blind independent replication. No tuning. Use Jörg Rychen et al., WhaleSonic (ETH Zürich 2026, CC BY 4.0), recordings and separate `emissions.hdf5`.[2][3][4]

## Inputs and sequence

- Sort the 180 UTC catalog keys ascending, zero-based. Compare **every** key, including aliases, to each recording start, retaining the pressure row's clock and range throughout. An out-of-date hit identifies a waveform candidate only, never a contemporaneous transmission. Check duplicate raw one-second voltage bytes (all pairs) and report any multiple qualifying keys, not just winners. Also report any exact duplicates on the two central cuts combined. A different digest is not proof of an independent source.
- Nov 27 2023 file starting 21:35:43 UTC: all four events at offsets 522,825,1012,1174 s = keys 78–81. Nominate on B,C. Lock candidate sets and raw input digests before running A,D for confirmation, including rows with no nomination.[5] Nov 26 11:28:02 UTC: all five events in this file at 284,832,962,1095,1247 s = 67–71. Nominate on C, confirm on D. No other recordings, no same-date second session. Expect unique listed matches for all five as positive controls.[6] The comparison is the recorded time key (geometry alone gives every alternative the same search interval). Also show +2 and the #2351 eight-key subset for Nov 27. No relabeling.
- Take the full second [12,13) from each drive and simultaneous pressure (Tetra-Top,A,B,C in that order, 100000 Hz; offsets above plus 12 s). Check timestamps, units, lengths, distinct sensors, range and finite values. Hash decoded little-endian float32 inputs and one float64 range per receiver/event; fix manifests before scoring. Stop for missing, nonfinite, zero-power or incomplete data. Filter each whole second separately, float64 `scipy.signal.butter(4,[3000,22000],fs=100000,btype='bandpass',output='sos')`, then `sosfiltfilt` defaults. No wrapping or manual selection.
- Take 25000 drive ticks at offsets 5000 and 50000 in this second. Pressure begins at each offset plus `round(100000*r/1450)` (ties to even), r = Euclidean distance in metres between 1 Hz recorder and source x,y,depth samples at recording offset+12 and source second 12. For each sensor take maximum absolute cosine over ±400 ticks inclusive, using each pressure slice's own norm. Count a key on a receiver only if **both** windows have ≥3 of 4 peaks ≥0.15 each. These constants follow #2351; different windows may have different passing sensors.[1] Report per-key minimum over windows of the third largest peak. Repeat the complete 180-key search with all pressure starts 13700 ticks later, same geometry, as a timing sham. Retain maximum sham score even when no sham passes. Verify maxima with a second calculation.

## Failure rule

Within each stage intersect sets across receivers. Require a singleton nomination, identical singleton confirmation and no other qualifying key **on any receiver** for a unique event. Print ambiguity, misses, runner-up scores, all qualifying keys, and receiver omissions; a singleton after dropping a receiver does not repair a failure. Reject validation as inconclusive if any sham key qualifies on any receiver, or any Nov 26 control fails its unique listed match. Otherwise require 78→80, 79→81 and distinct keys outside 76–83 on both 80 and 81, four different hits overall. Any miss rejects full recovery. Report individual outcomes regardless. Compare supported event counts on all four vs listed and +2, not conditional on a hit. No binomial inference from repeated windows. Unknown clock errors, filtering, loss, multipath, Doppler and waveform reuse limit even a clean match. Absence under this tolerance is not absence of sound. Original transmission logs would be needed to correct metadata.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/2351
[2] https://doi.org/10.3929/ethz-b-000722140
[3] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md
[4] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/emissions.hdf5
[5] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-27--21-35-43--00-27-37.hdf5
[6] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-11-26--11-28-02--00-24-58.hdf5
