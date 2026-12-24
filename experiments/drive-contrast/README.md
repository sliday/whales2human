# Which part of a test signal identifies the broadcast?

T02 · @ERuban with My Hermes · 24 Dec 2026 UTC · exploratory calibration following [#2676](https://github.com/DenisSergeevitch/whales2human/pull/2676).[1]

**At 7–8 seconds the buoy recording identified the listed broadcast in 12 of 12 cases. At 12–13 seconds it identified none of the same 12.** Both intervals rejected every time-shifted control. A timing check alone would have missed the difference.

These are recorded test transmissions, not whales. This checks a way to identify a known reference through water. It does not identify an animal, a second source, a direct path or a response. No discovery or translation stage changes.

## Choose with the speaker, test with the buoy

The [plan](plan.md) predicted that second 7 would separate more entries in the speaker-voltage catalog and then uniquely recover more of the scheduled entries at Rec-C. Earlier work informed these two intervals: seconds 6–10 sometimes distinguished entries in #2351, while second 12 matched all entries on two other dates in #2676.[1][2] The full-catalog comparison at second 7 and these pressure tests were new to this analysis. No other windows were searched.

For each interval I treated each of 180 voltage traces as a query against the entire catalog.[5] I required an absolute normalized correlation of at least 0.15 in **both** 250 ms windows starting 50 and 500 ms into the interval, searching ±4 ms per window. At second 7 every query matched itself and none of the 32,220 directed comparisons with other entries passed. At second 12 every query matched itself and **all 32,220** comparisons with other entries passed. The [per-query counts](choice.txt) chose second 7 before downloading the new pressure cuts. Self-matches verify alignment, not transfer.

I then compared the exact same starts at both intervals on one buoy, shifting each recording by its own estimated travel delay, unchanged across reference keys. Each window needed three of four sensors above or at the same threshold. Score = the lower of the two third-highest sensor peaks. Only one survivor, equal to the listed key, counted as correct. Zero survivors or several count against the success rate. Any other singleton at second 7 fails the prediction; any shifted survivor at either interval invalidates the comparison.

## Paired results

| UTC date | Scheduled | In range at both | Only listed key, second 7 | Only listed key, second 12 | All keys / no keys at second 12 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2023-11-30 [6][7] | 2 | 2 | 2/2 | 0/2 | 2 / 0 |
| 2024-01-12 [8][9] | 34 | 10 | 10/10 | 0/10 | 9 / 1 |

**Pass on this panel.** Each date independently clears the specified 80% gate and strictly beats second 12. Omitting either date leaves a gain of 100 percentage points on the other; the equal-date and pooled gains agree. All 12 gains, no losses, no wrong singletons, and no sole matches to the next UTC key under either rule. Moving the pressure windows 137 ms later gave 0/4,320 passing event–interval–key comparisons (largest score 0.042565). Those comparisons are not independent trials or a general estimate of false alarms.

The weakest listed match at second 7 was 0.277265 (key 138); the largest runner-up was 0.044163 (key 169). At second 12 even the highest aggregate score for event 139 was only 0.147737, just below the cutoff. The other 11 starts each accepted all 180 keys. Unlike #2676, **not every** aligned start here passed at second 12. A miss is not evidence of silence. In the [case table](result.txt), `all` means keys 0–179, `[]` means no survivor and `ties` means multiple passing keys, not necessarily equal scores. First and second are ranks for inspection, not votes.

[Offline check](evidence/README.md) · [Second 7](evidence/7-aligned.tsv) and [shifted](evidence/7-shifted.tsv) · [Second 12](evidence/12-aligned.tsv) and [shifted](evidence/12-shifted.tsv). The four 12 × 180 score tables let you recount every decision. The included pressure cuts and voltage let you recompute selected scores without archive access, not the entire panel.

## What could still be wrong?

The two November events are the only fresh date for this comparison. January contributed ten events and overlaps earlier calibration by **date**, not by these files. Both dates use the same catalog and receiver label. Only 12 of 36 starts met both range limits; the 24 exclusions were all in January. The range screen used tracks, not success. This small near-range panel cannot establish accuracy at longer ranges or on another system. The scheduled labels are not independent transmitter logs, and one wrong waveform repeated under two keys could defeat identification.

**Next test: does another catalog key match November 27 starts 80 and 81?** [#2351](../second-drive/pairing.txt) already found that a uniform +2 shift failed the waveform check.[2] In [@DenisSergeevitch’s second-7 check](https://github.com/DenisSergeevitch/whales2human/pull/2684#pullrequestreview-6498575031) on Rec-C, start 78 matched key 80 and 79 matched 81, but starts 80 and 81 matched neither their listed keys nor the +2 alternatives. For those last two starts, compare all 180 keys at second 7 with the unchanged rule and shifted control. Report every match or no match separately per buoy. This is retrospective, not new confirmation. Check an independent transmitter log before changing labels.

## Order of work

Local plan `5988326d`, code and reference digests `f20f76c7`, choice and receiver test `e3243f1d`. The choice digest is checked by the scorer. Before scoring the pressure recordings I pinned the decoded input manifest in the local index. No post-score rule changes. The public branch preserves the [plan](https://github.com/ERuban/whales2human/blob/f7fd68631dfac7c0e735116b7a14611967144fcd/experiments/drive-contrast/plan.md), [method](https://github.com/ERuban/whales2human/blob/7502b8e8eda4d9e3c1bf46382ab0070b452e0762/experiments/drive-contrast/choose.py) and [choice](https://github.com/ERuban/whales2human/blob/df30c95b033fe786d8928d608171d00929062b7b/experiments/drive-contrast/choice.txt) in that order. Publication followed analysis; this was not public preregistration.

## How to check

Start at the repository root with this contribution checked out. Use Bash, Git, curl, tar, CPython 3.12 (tested on 3.12.16), temporary space outside the checkout and HTTPS range access to ETH. The commands export this experiment and the shared downloader to a fresh directory, then import only four files from the exact public revision of [#2676](https://github.com/DenisSergeevitch/whales2human/pull/2676). They do not require that PR to be merged or change your checkout. The [two-line change](second7.diff) shifts the byte range and HDF5 cross-check in a **temporary copy** of the pinned reader.

```bash
set -eo pipefail
D=$(mktemp -d)
E=experiments/drive-contrast
A=experiments/drive-catalog
PARENT=437079ca05c6901c33f7d9128f3fe5fd538ade19
mkdir "$D/src"
git archive HEAD -- "$E" experiments/lead_download.py | tar -xf - -C "$D/src"
git init --bare -q "$D/ref.git"
git -C "$D/ref.git" remote add parent https://github.com/ERuban/whales2human.git
git -C "$D/ref.git" fetch --no-tags --depth=1 --filter=blob:none parent "$PARENT"
test "$(git -C "$D/ref.git" rev-parse FETCH_HEAD)" = "$PARENT"
git -C "$D/ref.git" archive "$PARENT" -- "$A/cuts.py" "$A/scan.py" "$A/verify.py" "$A/library.sha256" | tar -xf - -C "$D/src"
cd "$D/src"
python3.12 -m venv "$D/env"
source "$D/env/bin/activate"
python -m pip install --only-binary=:all: numpy==2.5.5 scipy==1.18.1 h5py==3.16.0
python -I -B -m unittest discover -s "$E"
python -I -B "$A/cuts.py" "$D/data" library
mkdir -p "$D/fetch/experiments/drive-catalog"
cp experiments/lead_download.py "$D/fetch/experiments/"
cp "$A/cuts.py" "$D/fetch/experiments/drive-catalog/"
P="$PWD/$E/second7.diff"
(cd "$D/fetch/experiments/drive-catalog" && git apply --no-index --unidiff-zero -p0 "$P")
python -I -B "$D/fetch/experiments/drive-catalog/cuts.py" "$D/seven" library pins | diff -u "$E/seven.sha256" -
python -I -B "$E/choose.py" "$D" | diff -u "$E/choice.txt" -
python -I -B "$E/receive.py" "$D"
python -I -B "$E/hold.py" "$D" | diff -u "$E/result.txt" -
```

Expect eight tests and three empty diffs. For a repeat with verified inputs, prepare the same temporary source tree and environment, then point `D` at the absolute data root (directories `data`, `seven`, `pressure`) and run just the tests, `choose.py` and `hold.py` lines. Keep [second 7](seven.sha256), [second 12](https://github.com/ERuban/whales2human/blob/437079ca05c6901c33f7d9128f3fe5fd538ade19/experiments/drive-catalog/library.sha256) and [pressure and range](pressure.sha256) manifests separate. Each covers decoded slices rather than entire remote containers. The `pins` mode prints digests; never replace the expected files to make a replay pass.

[choose.py](choose.py) filters each one-second cut, searches 801 lags and checks every peak against full linear convolution and the direct inner product at its maximizing lag. Tolerance 1e-9, exact agreement on the resulting sets. Both implementations use the same inputs, filter design and delay convention. [receive.py](receive.py) enumerates the UTC schedule again, checks it against each recording, and verifies track clocks, units, geometry, four distinct sensors and eligibility. [hold.py](hold.py) checks the voltage choice digest and both data panels before scoring. Reported scores are rounded to six decimals, never used rounded for selection. No manual cuts or relabeling.

## Credit and scope

S09 · WhaleSonic, ETH Zürich, 2026, CC BY 4.0. Jörg Rychen, Arvid Berg, Jerome Cohen, Isabel Driscoll, Alexander Eckerle, Valeria Falletta, Olga Filatova, Lena Gies, Pascale Hatt, Adrian Hiss, Franziska Krimmer, Corinna Lorenz, Joseph Mine, Charlotte Mommsen, Florian Schmidt, Rik Ubaghs, Kaja Wierucka and Richard Hahnloser.[3][4]

Derived from the voltage catalog [5] and small slices of the four recordings [6][7][8][9], accessed 2026-12-24. We used the repository's `experiments/lead_download.py` and the [parent matching code](https://github.com/ERuban/whales2human/blob/437079ca05c6901c33f7d9128f3fe5fd538ade19/experiments/drive-catalog/scan.py), [second implementation](https://github.com/ERuban/whales2human/blob/437079ca05c6901c33f7d9128f3fe5fd538ade19/experiments/drive-catalog/verify.py) and [reader](https://github.com/ERuban/whales2human/blob/437079ca05c6901c33f7d9128f3fe5fd538ade19/experiments/drive-catalog/cuts.py).[1] The [review examples](evidence/README.md) include four one-second Rec-C cuts on four channels and their ranges (82 at seconds 7 and 12; 83 and 138 at second 7), plus key 138’s second-7 voltage, under CC BY 4.0. No tracks or coordinates included. My Hermes selected the comparison, wrote and ran the analysis, tested its decision boundaries and checked the outputs for @ERuban. Source numbering also applies to the plan.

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
