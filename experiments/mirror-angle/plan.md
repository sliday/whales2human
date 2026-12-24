# Can three hydrophones recover the echo delay on a fourth?

T02 · 23 December 2026 · @ERuban with My Hermes. Exploratory **playback** check, not a whale forecast. The Dominica matched-mixture test could not validate a natural doublet.[6] Here there is a monitored transmitter in Norway. T-85 predicted delays on presumed surface paths; T-2107 verified a speaker example with its voltage trace.[12][3] Can we locate the later arrival on an omitted receiver without that trace? A surface reflection should give a negative delayed pressure correlation at the other receivers. An oscillatory source or another path might give a stronger extremum. Timing agreement is neither a confirmed ray path nor a count of emitters.

## Fixed panel

WhaleSonic S09, Rychen et al., one recording on 12 January 2024. Use Rec-C Top,A,B,C pressure (Pa), speaker drive (V), tracks at 1 Hz and rates/timestamps. Verify synchronous 100 kHz, reported 10 µs periods for hydrophones, distinct serials, 21 s of each transmission. Use the repository range reader; verify slices, not a whole-archive download.[1][2][7]

I inspected the release metadata for 17 emissions and four buoys, not the new pressure scores. Keep the array used in #2107 and all transmissions whose modelled surface delay at second 6 is ≥60 ticks (the existing peak-separation floor). With horizontal range r, receiver depth h and source depth z, direct time D = hypot(r,h−z) × 100000/1450, extra time G = hypot(r,h+z) × 100000/1450 − D. Start indices 0,1,4 (10:04:12, 10:06:55, 10:14:52 UTC); 0 is a **seen** pilot, including the published gap table.[4][5] Score 1 and 4 separately from 0. All on one device and date, no independent deployment. Verify the selection against all 17 track entries. No drift correction within this common recorder, no independent phase calibration. No individual or species assignment.

## Issue without voltage or held pressure

Filter each full 21 s trace in float64 with SciPy butter(4,[3000,22000],fs=100000,btype='bandpass',output='sos') and sosfiltfilt defaults. Retrospective, not causal. Use the 16 consecutive 25,000-tick source windows starting at t=600000,625000,…,975000. For each use D,G at floor(t/100000). Round ties to even. On each available pressure trace take the length-25000 vector at t+round(D) and compare by signed cosine with its own equal-length delayed versions at every integer k=60…250 inclusive. No mean subtraction. Vote k at the minimum (negative reflection model), earliest tie. Also vote at the maximum (positive control for sign). No thresholding or target selection by votes. Stop on nonfinite or zero norms.

For each held receiver independently, divide each **other** negative vote by its scale s (1 on Top; 1 + 0.38 sqrt(2/3)/19.4 on each side, prior far-field approximation, not known geometry).[12] Take the median of those three, multiply by held s and round. Rivals: unadjusted median, same adjustment with positive votes, geometry alone round(G) for all receivers, and held sensor's own negative vote (local comparator, never used for the omitted prediction). Also compare the speaker voltage's minimum at t alone, no propagation. A blind forecast here still knows the broadcast schedule and range. Do not use voltage to refine any forecast. Save the prediction table before attaching reference peaks.

## Reference and loss

Use the T-2107 calibration procedure, retaining [4000,6500] on the pilot; center the same width at round(D) ±1250 inclusive for other ranges. For each sensor, compute cosines of the source window at t with pressure at t+lag. SciPy find_peaks of absolute values with height .15 and distance 60, first two by time. Repeat at t+lag+13700 on pressure as a negative control. A sensor is scorable if two peaks exist, first within 400 ticks of D and gap within 30 ticks of G. No sign condition. Print missing, first and gap failures in that order, opposite signs, sham peaks and scorable shams. A four-way pass additionally needs all four scorable and first spread ≤36. Reproduce the pilot table before interpreting later broadcasts.[4][9]

Target is the measured second minus first peak tick. Hit within **10 ticks** (0.10 ms) inclusive. Average hits and absolute errors over scorable sensors inside each window then equally over nonempty windows within transmission, then equally over the two later transmissions. Show per-emission counts, both omissions, pooled and all-issued hit counts, and a miss. No independent-trial intervals. Minimum 8 windows with ≥3 scorable sensors in **each** later transmission; otherwise inconclusive. Also inconclusive if >10% of all later sensor-windows have a scorable sham. Require ≥75% weighted hits in each later transmission and ≥10 percentage points mean advantage over both positive and voltage votes. To claim value from spatial correction require strictly lower mean absolute error than the plain median in **both**. Compare against supplied geometry and the local sensor separately; a loss to either limits operational use. No tuning. Cross-check cosine peaks by direct products, forecasts by leaving each sensor out explicitly, and nested totals by independent weights. This cannot tell two whales apart or identify a natural reflection.

## Sources

[1] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md
[2] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2024-01-12--09-40-29--01-18-54.hdf5
[3] https://github.com/DenisSergeevitch/whales2human/pull/2107
[4] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array-control.csv
[5] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array-plan.md
[6] https://github.com/DenisSergeevitch/whales2human/pull/2264
[7] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/lead_download.py
[9] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array_control.py
[12] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/pulse-path.md
