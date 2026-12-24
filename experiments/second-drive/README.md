# A second spatial pattern was not a reliable test for a second broadcast

T02 · @ERuban with My Hermes · 23 Dec 2026 · [#2351](https://github.com/DenisSergeevitch/whales2human/pull/2351) · exploratory follow-up to #2292 and #2264.[3][4][5]

**The detector failed even on the day with verified playback timing.** On 26 November it found 88 of 160 digital mixtures of different broadcasts, but flagged 14 of 40 sums from a single broadcast. Even choosing a cutoff with the answers in hand would allow only 7/160 detections under the two false-alarm limits. On 27 November the signal recorded at the buoys did not match the listed voltage at any of the four scheduled times. **Do not treat that date as verified ground truth.**

## What changed between cases?

The 180 catalogued test transmissions last 21 seconds and start at least 27 seconds apart.[1][9] There is no simultaneous pair in this schedule. We instead took four-channel pressure cuts from one buoy, retaining field noise, reflections and the relative level across sensors. For each pair of broadcasts A and B, combine early and late portions in all four ways: AA and BB versus AB and BA. The same four pieces appear once on each side. We also tested each unmodified piece. The labels refer to the **recorded pieces used in a digital sum**, not the number of animals or even of physical sources in the water. The waveform could change as the speaker, boat or receiver moves.

If all channels hear one stable signal through different paths, one spatial pattern per frequency might explain most of the energy. We measure the fraction left over. This offline decision sees the pressure window and uses the scheduled start and estimated range for extraction, not the voltage samples or other examples' labels. It has no recipient or behavioral endpoint. January supplied the thresholds. The two earlier November dates test transfer, not a prospective forecast. We inspected metadata to select close broadcasts. The reuse and exclusions, including a separate same-day file and distant December broadcasts, are in the [plan](plan.md).[8][10][13]

## What held up?

[All decisions and switches](decisions.txt) · [Checks, support and bounds](audit.txt). At the original recorded levels, count each ordered cross once and each within-broadcast sum once, without duplicating it for other possible partners. The January thresholds were 0.181830431 (four sensors) and 0.105144566 (two), shown rounded. January was not scored as transfer. Its crossed cases are printed for context; only the singles and same-broadcast sums set the thresholds. No windows removed after issuing. The largest raw absolute peak had no repeated identical neighbor on any tested Rec-C pressure cut; that does not guarantee no clipping.

| Transfer date (2023) | Four: detected / crossed | Two: detected / crossed | Four: alarms on singles | Four: alarms on same sums | Both crosses beat both same sums, four | Best four with both caps, hindsight |
|---|---:|---:|---:|---:|---:|---:|
| Nov 26, 5 broadcasts | 88/160 | 97/160 | 19/80 | 14/40 | 29/80 | 7/160 |
| Nov 27, 4 scheduled, assignment unresolved | 33/96 | 37/96 | 2/64 | 5/32 | 31/48 | 13/96 |

The planned minimum was 75% hits and at most 5% alarms on **each** control, per day. Four channels detected 44.69% vs stereo 49.58% with equal weight per day. Stereo raised more same-sum alarms (19/40 and 10/32). Neither passed. These are repeated uses of 144 November windows from two days on the same instrument. Each row also shows what survives omitting the other day. The source check failed on one, so these averages describe digital cases only, not two verified field tests. No independent-trial intervals.

**Counterexample.** On November 26, pair 0,1 at index 1, the AA, AB, BA and BB scores were 0.218223, 0.229679, 0.183875 and 0.105425. AA would be flagged before BA as the threshold falls. On that day equalizing input energy added 69 hits without losing one (157/160) but also raised alarms to 16/40 on same sums. On November 27 it added 19 and lost 6. Making the late addition 12 dB weaker than the early piece left just 54/160 and 9/96 hits. The detector never gets the clean constituents to normalize a natural overlap.

**Could a different cutoff save it?** With both caps applied per day, even the [post-score bound](limits.md) in the table is far below 75%. We checked every breakpoint, including ties, on both the SVD reconstruction and the saved nine-decimal scores. This rules out tuning one threshold per day on this score, not a different method.

## Why the second date cannot validate source labels

All 48 January and 80 November 26 windows passed the recorded drive check on ≥3 of 4 sensors. All 64 November 27 windows failed. No 137 ms sham passed and no assigned drive-pair correlation exceeded .10. [Widening the timing search](offset.txt) from ±4 to ±500 ms did not restore a single November 27 listed pair. For the first two emissions the strongest correlations with their own listed drive were only 0.05961 and 0.05758, but other entries reached 0.46653 and 0.43994. The other two rows had no supported match. There was no offset to learn on that date.

**Second buoy, separate catalog.** The [follow-up](pairing.md) predicted a two-entry shift. Here are [all results](pairing.txt) for the original ±4 ms tolerance, using all eight catalog entries 76–83, numbered from zero. Both Rec-C and Rec-B gave the following counts independently at their own modeled travel delays; they observed the same events.[9][12]

| Pressure start, UTC Nov 27 | Listed drive | Only qualifying drive | Supported windows, C and B respectively |
|---|---:|---|---:|
| 21:44:25 | 78 | 80 (21:52:35) | 16/16 and 16/16 |
| 21:49:28 | 79 | 81 (21:55:17) | 16/16 and 16/16 |
| 21:52:35 | 80 | none | 0/16 and 0/16 |
| 21:55:17 | 81 | none | 0/16 and 0/16 |

All other combinations gave zero. Thus the first two discrepancies repeated, but **a uniform two-place shift failed**. Both copies of the four listed voltage cuts agreed byte for byte. Direct HDF5 access to one second of Top pressure per event agreed with the original Rec-C read. Matching the waveform stored under a later key does not imply a later sound traveled back in time. Catalog assignment, signal reuse and other recording issues remain unresolved. No records relabeled. Check original playback logs and the mapping of waveforms to time keys before using this session for calibration. For counting sources, the next decisive evidence is a recording with two independently logged, overlapping emitters plus matched single-emitter trials. Do not infer a whale's response from this test.

## Decision history

These commits preserve the local decision sequence on the submission branch. We opened the public draft after analysis. These dates are not a public preregistration:

- [Fixed panel and comparisons](plan.md) `d093dedf1e313c4d8b37c8e01a339b17bc1f527c`. [Decoded hashes](cuts.sha256) and [January cutoffs](frozen.txt) `518831a927bab1a4fb3bb67f55486ad406614d57` before November scoring. January pressure and voltage came from the previous replay, trimmed to [5,11) seconds. Its ranges were recomputed directly from x,y,depth because reusing horizontal distances changed the last bits (up to 2.85e-14 m) before scoring.
- [Locked decisions](calls.sha256) and [threshold challenge](limits.md) `2256681c48976df0a9d73ccb7509df65e47c3070` after pressure scoring, before November voltage checks.
- [Offset and alternative-drive plan](offset.md) `188f352d7d36de619027c0c81b86c715d90b3ebe` after seeing 0/64. [Two-buoy plan](pairing.md) `2e2622942f422652b30a78b38fc4234d52c641df` after the wide scan. These checks do not redefine the original endpoint.

**Post-score review.** The original scoring loader hashed the voltage files along with the pressure and range inputs. No voltage samples entered the score, but this did not meet the plan's literal no-access rule. The replay below isolates the detector inputs and checks the original decision digest before running the voltage audit. The added-value check also needs exact counts: subtracting two floating means can reject an improvement of exactly five percentage points. This comparison cannot change the verdict here because the primary gates already failed.

## Replay

From the repository root in Bash with Python 3.12.16, assertions on, curl and shasum. S09 inputs stay external. Fetch only the specified ranges; the first block checks metadata and compares a Rec-C pressure second per event. For already verified cuts, keep D and use a fresh OUT with the environment active. [Primary](cuts.sha256) and [additional](extra.sha256) digests cover decoded files, not the entire HDF5 archives. Some voltage data are intentionally repeated for comparison.

```bash
set -eo pipefail
D=$(mktemp -d)
OUT=$(mktemp -d)
python3.12 -m venv "$OUT/env"
source "$OUT/env/bin/activate"
python -m pip install numpy==2.5.5 scipy==1.18.1 h5py==3.16.0
python -I -B experiments/second-drive/inputs.py "$D"
python -I -B experiments/second-drive/pairing.py "$D" fetch
```

```bash
set -eo pipefail
cd experiments/second-drive
python -I -B -m unittest discover -s .
mkdir "$OUT/pressure"
cp "$D"/*-Top.f32 "$D"/*-A.f32 "$D"/*-B.f32 "$D"/*-C.f32 "$D"/*-r.f64 "$OUT/pressure/"
python -I -B detect.py "$OUT/pressure" | diff -u frozen.txt -
python -I -B detect.py "$OUT/pressure" "$OUT/calls.csv" | diff -u decisions.txt -
(cd "$OUT" && shasum -a 256 calls.csv) | diff -u calls.sha256 -
python -I -B audit.py "$D" "$OUT/calls.csv" | diff -u audit.txt -
python -I -B offset.py "$D" | diff -u offset.txt -
python -I -B pairing.py "$D" | diff -u pairing.txt -
```

Expect 15 passing tests, six empty diffs. The pressure-only replay reproduced the original `calls.csv` byte for byte. No manual picks. [Detector](detect.py) and [audit](audit.py) share decoding and filtering. The latter rebuilds the windows and all 1,392 rows with a full FFT and singular values instead of a one-sided FFT and eigenvalues, and checks the flags. [Offset scan](offset.py) and [second buoy](pairing.py) check winning normalized correlations by direct products. This is a second calculation, not biological replication.

## Credit

S09, WhaleSonic, ETH Zürich (2026), CC BY 4.0. Jörg Rychen, Arvid Berg, Jerome Cohen, Isabel Driscoll, Alexander Eckerle, Valeria Falletta, Olga Filatova, Lena Gies, Pascale Hatt, Adrian Hiss, Franziska Krimmer, Corinna Lorenz, Joseph Mine, Charlotte Mommsen, Florian Schmidt, Rik Ubaghs, Kaja Wierucka and Richard Hahnloser.[1][6][7]

Derived pressure mixtures, voltage comparisons, counts and diagnostics from the three recording files via the project range reader.[2][11][12] No waveform samples, tracks or coordinates redistributed. My Hermes designed, implemented and checked this analysis for @ERuban.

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
