# Early arrivals and the cost of a missing train

T-2015 · [#2015](https://github.com/DenisSergeevitch/whales2human/pull/2015) · [Study and verdict](../../theories/failed/early-arrival.md) · @astandrik with OpenAI Codex · 23 December 2026

## Primary forecast from labels

This is the short route for reviewing the original 200 ms forecast, the
H → H+G step and the eight-second displacement. [primary.py](primary.py)
rebuilds the eligible ticks from annotations and fits the three models.
It shares the reader, features and optimizer with [clock.py](clock.py).
It reads the regression values only after computing the estimates.

Use Python 3.12 with NumPy and SciPy as below. Put **30 files** under D,
using the paths in [Inputs](#inputs). The two CSVs are S01 and S19A.
Add the [27 launch XLS files](../inputs.sha256) from S04 and a copy of
[deployments.csv](../behaviour-labels/deployments.csv). The 17 usable
sheets use the final eligible grid indices from the verified file lengths.
The full run rechecks those bounds from the recordings. This route needs no
audio, movement files, FFmpeg, Lean, or second Python environment.

```sh
python3 -IB experiments/early-arrival/primary.py "$D"
python3 -IB experiments/early-arrival/primary.py "$D" --forward-only
```

The first command uses the original symmetric due flag and prints both
comparisons for 26,211 older ticks and 4,756 May ticks. In the columns
for adding E expect +.000920850 and −.000259204 Brier gain on the two dates.
The second uses the post-review alternative for B's predicted repeat time.
The 23 May log gain moves from +.000032384 to −.000129156. Neither command
changes the data or requires any other analysis to have run first.
Each command checks all 48 displayed numbers before printing PASS. Each of
the eight rows has a tick count, a start count and two loss gains for each
step. The two steps must use the same counts. This includes the displaced
H → H+G comparison on 23 May (+.000028053 nats under the original clock).

## Fast check without the recordings

From the repository root, using Python 3.12 and its standard library, run

```sh
python3 -IB experiments/early-arrival/check_summary.py
```

Expect +.0009209 and −.0002592 on the two May dates, +.0000299 for AB-
without clip 7, and `PASS 15 dates, 17 recordings, 27 role assignments, 4/5 margin signs`.
This audit combines **derived sums**. To verify the annotations, fitted
probabilities, timing bounds and placement of the five synthetic trains,
run the full replay below.

* [Dates](results/dates.csv) includes the retrospective counts and the 200 ms
  forecast on separate sets of observations. For each panel divide the sum of
  early counts less the sum of their caps by the sum of joins less the sum of
  their expectations. Never average the date-specific ratios.
* [Recordings](results/influence.csv) gives one row per May clip. The first
  group of bounds (`min_n` through `max_exposed_error`) describes that clip.
  The final five fields give the day **without** that clip, first on published
  labels, then over three offsets and over continuous offsets. The sum of
  `local_checks` counts separate evaluations, their product counts combinations.
  `sum_gain` and `sum_log_gain` are paired loss sums on the original ticks.
  The fast check enumerates the clip bootstrap exactly for both losses, using
  integer weights and the recorded decimal sums. It also checks the tag split.
  [Interpretation and limits](../../theories/failed/early-arrival.md#uncertainty-within-each-encounter).
* [Roles](results/readings.csv) holds aggregate sums for the 27 unshifted
  assignments of the three accepted finds on 23 May. `-` means absent.
  At weight w the gain is w × (linear_sum − w × quadratic_sum) / ticks.
  The sums use the second reader. The original ticks use the first, with
  independent fits agreeing on the daily gains within 10⁻⁷.
* [Four and five](results/certificate.json) contains integer bounds on the
  residual minus half the excess and on the excess itself, scaled by 10¹².
  Positive remaining margin at four and negative upper margin at five give
  the conditional threshold. These are numerical statements about the two
  fitted weight vectors. Human review is still needed for source attribution.

## Inputs

Arrange the 301 files below under a single external directory D. See the source entries
for attribution, overlap and terms. DSWP collected the field data. Do not redistribute
the source recordings, reconstructed pulse tables, or blind-review files. No field playback.

| Path in D | Count | Source and selection |
|---|---:|---|
| `S01/DominicaCodas.csv` | 1 | [S01, Sharma et al.](../../SOURCES.md#s01-dominica-dialogues), [pinned CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) |
| `S19A/dswp-2014-2016-retagged-maor-2025.csv` | 1 | [S19A, Assayag et al.](../../SOURCES.md#s19a-retagged-deployment), [pinned CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Both tables use [these hashes](../wearer-join.sha256). |
| `S06/*.mat` | 19 | [S06, Jacobs et al. v2](../../SOURCES.md#s06-depth-and-posture), [catalogue](https://doi.org/10.17632/msvscjgtfp.2). Use [sensor names](../translator/sensors.sha256) excluding 078c, 091a and 133a. |
| `S04/*.xls` | 30 | [S04, Gubnitsky et al.](../../SOURCES.md#s04-may-recordings), [Drive IDs](../join-may-files.txt), [pins](../join-opening-match.sha256), first sheets only. |
| `S04/*.flac` | 29 | Same [audio folder](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE), [27 ordinary files](../may-audio.sha256), [links](../voice-id/may.tsv), plus sw140b_Coda_19 and _21 for the second view, [pins](../third-pulse-views.sha256). The extra audio for _26 is unused. |
| `S07/*.wav` | 219 | [S07, Paradise et al.](../../SOURCES.md#s07-wham-clips), [release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be), 1204–1422, including unmapped 1390. [Pins](../stereo-caller-label.sha256). |
| `deployments.csv` | 1 | Copy [wear estimates](../behaviour-labels/deployments.csv) by @yesetsissenov ([S1821W](../../SOURCES.md#s1821w-wear-estimates)) from this revision. |
| `faults.csv` | 1 | [S2015P](../../SOURCES.md#s2015p-pressure-fault-intervals) · [T-1927](https://github.com/DenisSergeevitch/whales2human/pull/1927), @sergey-nechaev, use [the pinned file](https://raw.githubusercontent.com/sergey-nechaev/whales2human/00810642d5bcdf85d277e093ab5491ce17a52649/experiments/pressure-faults/faults.csv). |

`replay.inputs` checks every digest before processing and again at exit. It intentionally
rejects changes to a file even where our three columns are identical. Total input
1,156,993,720 bytes. A recording labelled by two teams remains one recording.

## Full replay from the repository root

Reference platform macOS arm64, Python 3.12.14, FFmpeg 9.0.1, Lean 4.33.1 with
`leanchecker` in the same bin directory. Set D and LEAN_BIN to the absolute
input and Lean bin paths. Use two separate environments to preserve #1647's
NumPy and SciPy versions. Use a fresh external directory for the result.

```sh
RUN="$(mktemp -d)"
python3.12 -m venv "$RUN/primary"
python3.12 -m venv "$RUN/audit"
"$RUN/primary/bin/python" -m pip install --only-binary=:all: numpy==2.4.6 scipy==1.15.3
"$RUN/audit/bin/python" -m pip install --only-binary=:all: numpy==2.3.5 scipy==1.16.3 xlrd==2.0.2 soundfile==0.13.1
"$RUN/primary/bin/python" -IB experiments/early-arrival/replay.py \
  "$D" "$RUN/evidence" --audit-python "$RUN/audit/bin/python" --lean-bin "$LEAN_BIN"
```

After installation the replay works offline. Do not use Python optimization flags.
The full pass prints `PASS 301 files 29 steps 858 checks`. Omitting the optional
`--lean-bin` skips the formal check. It does not verify any proofs. Source readers
write temporary candidate labels and times only to an OS temporary directory.
After a failed attempt use a new output path. No script edits the checkout or data.
[Expected fields](expected.json) pin counts and selected contrasts. The absolute
tolerance on scalar floats is 10⁻⁷, with tighter or one-sided assertions in the
individual checks. Some decoder and optimization details can vary by platform.
Counts and the sign in the four/five certificate must agree. Do not bypass a failed check.

The replay retains all 805 previous checks. The 53 additions cover four
displaced counts, 40 more forward-only values and three timing rows with
their widths and both excess extrema. The original two forward-only date
summaries remain in `forward-only.json`. Both steps and clocks are available
in `forward-clock.json`.
It also regenerates the three public CSVs, checks every cell, verifies the
signed bounds in a fresh certificate and checks the inputs again. Executing
`check_summary.py` alone cannot establish that a candidate is real.

The full replay compares both steps in the short run with the original run
on the real and displaced clocks and checks all 32 signed entries in the
[article table](../../theories/failed/early-arrival.md#the-history-comparison-and-displaced-control).
It also compares the nonpositive counts and endpoints with an independent
second fit and ordered-draw computation. With Lean enabled, the compiler
checks each theorem against an explicit type. The runner requires the
signature and axiom list for each of the 21 named theorems exactly once.
Dates and tag membership are specified in [the clarified plan](forward-plan.md#exact-b-history).

## How to audit the result

| Question | Plan and implementation | Output files |
|---|---|---|
| What can a completed prefix explain? | [Initial plan](plan.md), [sets](cohorts.py), [score](evaluate.py), [geometry](geometry.py). LP versus greedy sections. | `frontier.json` |
| Wrong clock or shared activity? | [Challenges](challenges.md), [separate](stress.py) and [joint](joint.py) error bounds, [pressure](pressure.py), [independent readers](independent.py). | `stress.json`, `joint.json`, `pressure.json`, `independent.json` |
| Did the later click arrive in time? | [Peak check](acoustics.py), [exact shared PCM](wavecheck.py), [alternative estimator](views.py). | `acoustics.json`, `wavecheck.json`, `views.json` |
| Is there a train on the other recorder? | [Plan](train-plan.md), [suffix alignment](other_mic.py), [shifts](dense.py), [search](trains.py), [order](permutation.py), [earlier search](overlap.py). | `other-mic.json`, `dense.json`, `trains.json`, `permutation.json`, `overlap1647.json` |
| Does an early mark forecast a start? | [Clock plan](forward-plan.md), [clock](clock.py), [calibration](calibration.py). | `clock.json`, `calibration.json`, `forward-only.json`, `forward-clock.json` |
| What if the sheets missed calls? | [Omission plan](omission-plan.md), [recovery](pool.py), [role assignments](omissions.py), [continuous bounds](continuous.py), [speaker checks](roles.py), [triage](triage.py). | `omissions.json`, `continuous.json`, `roles.json` |
| What could unknown omissions do? | [Coverage](budget.py), [tighter weights](sharp.py), [independent rational check](certificate.py). | `budget.json`, `sharp.json`, `certificate.json` |
| Do the omissions interact with losing one file? | [Influence plan](influence-plan.md), [deletions and joint case](influence.py). | `influence.json`, `interaction.json`, [file scores](results/influence.csv) |
| What was verified? | [27 synthetic tests](test_controls.py), [21 algebraic lemmas](Arrival.lean), [signatures](CheckArrival.lean), [runner](replay.py). | `controls.txt`, `kernel.txt`, `axioms.txt`, `receipt.json` |

## Optional blind annotation, separate from scoring

```sh
for REC in sw140b_Coda_19 may23
do
  "$RUN/primary/bin/python" -IB experiments/early-arrival/blind.py \
    "$D" "$RUN/blind-$REC" --recording "$REC"
done
```

The coordinator keeps the key. Each reviewer gets only their own folder, without
this report, other reviews or hints about where to listen. Blank sheets are not
annotations. Each person gets 29 windows for the second-recorder check and
123 for the eight recordings on 23 May. The latter hides which files matter.
Do not first show these same reviewers the single-clip version. Each clip has
two seconds of context on each side, zero-padded at file edges. The central intervals
tile each source recording once. The builder verifies the sample values and order.
The task is to find trains in the full recording. Sender attribution would still
need independent acoustic or spatial evidence.


## What was known and when

This is exploratory reuse. The original analysis was local on base
`11415b77316a4847cb4148027d22f26735fd34e3`. For publication we copied its 32
commits in order onto `4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009` with the
same author and author dates. Each intermediate study tree matched byte for
byte. The first public push came **after** the results. The history documents
the order of the plans and tests but cannot demonstrate the time of scoring.

| Decision | Public copy |
|---|---|
| Original matched constraint and waveform plan | [`ea9dd9dcc`](https://github.com/astandrik/whales2human/commit/ea9dd9dcc19266ef1a4da6d7485986753c3f72ba) |
| First matched comparison | [`deff29735`](https://github.com/astandrik/whales2human/commit/deff29735219f9f6a6598bada1acd2aec1ee04cc) |
| Subsequent attempts to refute it | [`b56a11e21`](https://github.com/astandrik/whales2human/commit/b56a11e21068be567543e699d40e8388fb93b50e) |
| Forecast extension, after seeing matched results | [`a781265f4`](https://github.com/astandrik/whales2human/commit/a781265f44587e41219eec6f0ce2de14f2718b0d) |
| Cross-recorder search | [`b0e015f49`](https://github.com/astandrik/whales2human/commit/b0e015f49d2e42b2c9978c7020cc3a937b860ed6) |
| Omission challenge | [`0bc6885b9`](https://github.com/astandrik/whales2human/commit/0bc6885b97aac296d1dab32aa5e212df23d58548) |
| Continuous timing after discrete shifts | [`a89872ceb`](https://github.com/astandrik/whales2human/commit/a89872ceba5356588a6d26c0b803fa7e3447f623) |
| Tighter coverage and selective repair | [`9be3194b4`](https://github.com/astandrik/whales2human/commit/9be3194b464c63d9abfcd16c5e6f6eab2e4e5296) |
| Second rational verification | [`18d19c3e3`](https://github.com/astandrik/whales2human/commit/18d19c3e37562bf873250defd1058c45c8700de0) |
| Shrinkage after the transfer failed | [`7e70e1c87`](https://github.com/astandrik/whales2human/commit/7e70e1c87f2eed985475585e8f6d851f0539bb81) |
| Level and overlap checks | [`e8c18b6b6`](https://github.com/astandrik/whales2human/commit/e8c18b6b6ad99ccdb268b0ba8a04dd46dbc53a03) |
| Triage of the three accepted finds | [`c4389c8d7`](https://github.com/astandrik/whales2human/commit/c4389c8d75e79453776b8a6c5c15b4e83d5c735b) |
| Subdivision after the first uncertain case | [`3b8835c62`](https://github.com/astandrik/whales2human/commit/3b8835c62e9b80b819bf165a5e7c78ed73b1061c) |

[Whole-file deletion](influence-plan.md) was a later local sensitivity analysis.
Its English plan was transcribed after the results. It is included in the replay
so the joint failure cannot be mistaken for a uniformly robust forecast.
