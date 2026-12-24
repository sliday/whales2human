# Three hydrophones found the delay on one playback but missed most of the next

T02 · @ERuban with My Hermes · 23 December 2026 · exploratory instrument test · [#2292](https://github.com/DenisSergeevitch/whales2human/pull/2292) · [S09](../../SOURCES.md#s09-whalesonic) · [Failed prediction](../../theories/failed/mirror-angle.md). **The recovery rule failed.** It hit 64 of 64 measurable windows × sensors on the first later broadcast, but only 16 of 40 on the second. Even granting it all 24 unverified cases on that broadcast leaves **40/64 (62.5%)**, below the required 75%. No whale or listener was identified.

## What was predictable?

A second arrival need not mean a second animal. A previous test used digital copies on a two-channel tag.[6] Here one underwater speaker was monitored alongside four synchronous hydrophones in Norway. The drive signal gives a way to time two arrivals without trusting the detector. We test the gap to a **candidate** surface reflection, not source separation. Two peaks can also come from the transmitted waveform, equipment, scattering or the path estimator. There is no second-source arm, no whale response and no claim of natural path truth.

[Plan](plan.md) `736233accbefd0fc325445ab564bff4844a50acf`. I saw all 17 transmission times and their predicted delays and the published first calibration before planning. I kept Rec-C and the three emissions with at least 60 samples of geometric separation at second 6. The [pressure table digest](lock.sha256) was committed at `8afc2894d1a3d7e3cf7f29aa39316768a66797b7` before matching to voltage. The [missing-data challenge](missing.md) at `b565f141d2af32329f012ff6b05d2283d0dfe38e` followed scoring. The public branch preserves the local commits via cherry-pick. The draft PR came after analysis, not as a public preregistration. My Hermes selected the contrast, wrote the code, cross-checked all 192 forecasts and reference screens and reproduced the earlier pilot. The loader initially rejected an edge length stored as text; parsing that field as a number fixed it before scoring.

**Decision.** At each scheduled 250 ms window, align the pressure cut by the known range and depth. Find the most negative delayed correlation on each of three sensors and take their median after a small depth adjustment. Do not look at the fourth sensor's vote or the transmitted waveform to make this prediction. Rotate the omission over all four. The same file supplies a local comparator on the target. Offline zero-phase processing uses the whole clip; the schedule and geometry are known. This is not a real-time forecast.

**Reference.** Match the voltage to the held sensor, take the first two qualifying peaks and score their separation to within 10 samples (0.10 ms). The peak and geometry screens come from the earlier calibration; the later search windows follow range.[5][9] The reference is allowed only within 30 samples of the geometric gap. This favors geometry as a comparator; geometry is not an independent truth label. Four sensors share a 100 kHz recorder and playback. No independent phase calibration. One date, no estimate of between-deployment uncertainty.

## Results

[Counts and misses](result.txt) · [Cross-check, restrictions and bounds](checks.txt). The first emission, ID 0, is a seen pilot. Its matched-filter table reproduced exactly, including 15/16 four-way passes and no shifted peaks.[4] The pressure method scored 59/63 there. Do not pool it with the later transmissions.

| Method | 10:06:55 UTC (1) | 10:14:52 UTC (4) | Balanced hits | Mean absolute error, ticks |
|---|---:|---:|---:|---:|
| Other three, corrected | 64/64 | 16/40 | 69.79% | 6.370 |
| Other three, plain median | 64/64 | 16/40 | 69.79% | 6.583 |
| Other three, positive peak | 64/64 | 11/40 | 65.63% | 10.516 |
| Geometry only | 64/64 | 35/40 | 93.75% | 4.063 |
| Held sensor itself | 64/64 | 17/40 | 70.83% | 5.484 |
| Voltage alone | 1/64 | 2/40 | 5.99% | 82.682 |

Average over measurable sensors inside each window, windows inside transmission and both later transmissions equally. Thus 80/104 pooled (76.92%) is **not** the planned score. The verification yield is 80 hits in 128 issued decisions. The two columns also show each whole-transmission omission. There were 16 and 9 windows with at least three measurable sensors (minimum 8); no shifted reference qualified. In 4, the 24 missing peak pairs affected Top/A/B/C 7/6/5/6 times. Twelve of its 16 windows retained any reference. At tick 600000 on Top the prediction was 84 ticks; the measured gap was 69, geometry 74. Both peaks had the same sign. To check these details in the regenerated `answers.csv`, count `status=missing` by `phone` for `id=4`; at `start=600000`, `phone=Top`, read `spatial,gap,model,flip` (84,69,74,0).

The spatial correction narrowly lowered mean absolute error on both transmissions (0.688 to 0.469 and 12.479 to 12.271 ticks) but changed **zero** later hit decisions. Recovery missed the per-transmission gate and beat positive votes by only 4.17 percentage points, not 10. Even on four-way windows in 4 it scored 15/36 against 32/36 for geometry. Keeping only opposite-sign reference peaks gave 11/12 there, across eight windows (87.5% weighted). That post hoc screen uses the voltage answer, drops most cases and cannot rescue the prediction. The complete-panel bounds count all missing answers as wrong or right without asserting either is feasible.

**Next test:** choose a different deployment with known transmissions and a second independently timed source. Lock a path-quality screen that does not see the held voltage peaks. Test false second-source calls on known single playbacks as well as recovery of genuine pairs.

## Replay

From the export root in Bash. Review code and source terms first. Use Python 3.12.16 with assertions on, curl and shasum. Download outside the repository. The first block uses HTTPS range reads; it checks all 17 metadata entries and verifies [18 decoded slices](slices.sha256). A full 20 GB archive download is not needed. On a repeat run use a fresh OUT. If the verified slices already exist set D to that absolute directory and skip get.py.

```bash
set -eo pipefail
D=$(mktemp -d)
OUT=$(mktemp -d)
python3.12 -m venv "$OUT/env"
source "$OUT/env/bin/activate"
python -m pip install numpy==2.5.5 scipy==1.18.1 h5py==3.16.0
python -I -B experiments/mirror-angle/get.py "$D"
```

```bash
set -eo pipefail
cd experiments/mirror-angle
python -I -B -m unittest discover -s .
python -I -B echo.py "$D" > "$OUT/issue.csv"
python -I -B truth.py "$D" "$OUT/issue.csv" "$OUT/answers.csv" | diff -u result.txt -
python -I -B cross.py "$D" "$OUT/answers.csv" | diff -u checks.txt -
(cd "$OUT" && shasum -a 256 issue.csv) | diff -u lock.sha256 -
(cd "$OUT" && shasum -a 256 answers.csv) | diff -u answers.sha256 -
```

Expect 22 passing tests and four empty diffs. [echo.py](echo.py) creates the pressure votes; [truth.py](truth.py) verifies their digest before matching voltage, checks peak cosines by direct products and hashes the reconstructed calibration table. [cross.py](cross.py) shares the decoded slices, filter and plan, not the FFT voting, peak picking or averaging implementation. It uses direct products for pressure votes, a non-wrapping part of a circular correlation for reference peaks, explicit target deletion and rational weights. Compare the output by transmission to result.txt. A second calculation is not replication. No manual picks, waveform data, coordinates or voltage traces distributed.

## Sources and credit

S09: Jörg Rychen, Arvid Berg, Jerome Cohen, Isabel Driscoll, Alexander Eckerle, Valeria Falletta, Olga Filatova, Lena Gies, Pascale Hatt, Adrian Hiss, Franziska Krimmer, Corinna Lorenz, Joseph Mine, Charlotte Mommsen, Florian Schmidt, Rik Ubaghs, Kaja Wierucka and Richard Hahnloser. *WhaleSonic*, ETH Zürich, 2026, CC BY 4.0. We derived timing diagnostics from pressure, voltage and tracks.[1][8][14]

Recording `2024-01-12--09-40-29--01-18-54.hdf5`, seconds 1423, 1586 and 2063 from start, 21 s each. We used the existing range reader and pinned decoded hashes, not a verification of the whole-file digest.[2][7][13]

@AlexandrYZ's #2107 provided the pilot and reference procedure.[3][4][9]

Its six calibration input checksums agree with our first slices.[10][11]

@khakhulin's T-85 supplied the effective edge used for the correction.[12] Neither earlier analysis is being revised.

## Sources

[1] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md
[2] https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2024-01-12--09-40-29--01-18-54.hdf5
[3] https://github.com/DenisSergeevitch/whales2human/pull/2107
[4] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array-control.csv
[5] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array-plan.md
[6] https://github.com/DenisSergeevitch/whales2human/pull/2264
[7] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/lead_download.py
[8] https://doi.org/10.3929/ethz-b-000722140
[9] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array_control.py
[10] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array_inputs.py
[11] https://raw.githubusercontent.com/AlexandrYZ/whales2human/2cb8194b059c22eb23ecda46985accff0473f13a/experiments/click-bandwidth/array.sha256
[12] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/pulse-path.md
[13] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/pace-coupling-archives.sha256
[14] https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md
