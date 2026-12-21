# Reproduce the findings

Run from the root of a clone with **Python 3.11 or newer**. We used Python 3.12.4. Keep source material outside the checkout. The commands below use the original researchers' files or small summaries of our own decisions. The [source ledger](../SOURCES.md) identifies which is which.

[Combined results for T01 and T02](combined-findings.md)

## Start with one file

This reproduces the Dominica part of [W01](../discoveries/closing.md) and [F03](../theories/failed/one-click-left.md) from [Sharma et al.](../SOURCES.md#s01-dominica-dialogues). It needs no model, account or third-party Python package.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/closing.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

Expect **115 eligible**, 41 without a forecast, **71/74** correct within two clicks. With close same-date comparisons, the result is 52/54 versus 32.67 expected. The exact one-click forecast gives 34/54 versus 7.83. Compare the [Pacific reversal](../theories/failed/one-click-left.md).

## Other recordings

Keep `D` set as above. Make a folder for each archive you choose. Pass one or more options to [closing.py](closing.py). For the CSV files it checks SHA-256 before reading. Preserve the original bytes and line endings.

| Option | File or directory under `$D` | Expected within two | Matched vs expected |
| --- | --- | ---: | ---: |
| `--pacific` | [S02](../SOURCES.md#s02-pacific-codas) `S02/pacific_coda_data.csv` | 268/285 | 123/129 vs 105.17 |
| `--galapagos` | [S03](../SOURCES.md#s03-galapagos-codas) `S03/codasp.galapagos.20260423.csv` | 10/13 | No matches |
| `--may` | [S04](../SOURCES.md#s04-may-recordings) `S04/` with the worksheets below | 4/4 | 2/2 vs 0 |
| `--birth` | [S05](../SOURCES.md#s05-birth-encounter) `S05/Haifa_annotations.csv` | 79/84 | 72/76 vs 42.17 |

Example after downloading the [main Pacific CSV](https://osf.io/download/9hwmj/?version=2) from the credited archive and placing it in `$D/S02`.

```sh
python3 -I experiments/closing.py --pacific "$D/S02/pacific_coda_data.csv"
```

For the optional May replay, use `xlrd==2.0.2` in a virtual environment. The first worksheet gives click arrival times from column five onward. The 27 files follow the pattern `sw140a_Coda_2.xls`.

- `sw140a` numbers 2, 3, 15, 16
- `sw140b` numbers 7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38
- `sw143a` numbers 1 through 9

We omit `sw140b` numbers 19, 21 and 26 as overlapping views. The [input checksums](inputs.sha256) use paths relative to `$D`. The launch inputs cover 27 spreadsheets, five source CSVs and 12 W02 tag files. T01 adds the S22 table and 11 tag files. The scripts do not fetch or execute source code.

To compare checksums for the files you have, run this from the checkout on macOS or Linux. Change the source prefix to the collection you are checking.

```sh
grep '  S04/' experiments/inputs.sha256 | (cd "$D" && shasum -a 256 -c -)
```

## Which recordings count

The [Dominica dialogue file](../SOURCES.md#s01-dominica-dialogues) has 13 dates. Its development dates are 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. The six remaining dates from 2015-04-01 onward have already been scored. [F04](../theories/failed/dive-state.md) preserves the result. They cannot provide another unseen test. Do not select settings on them.

One event can appear on multiple tags. W01 keeps the first view of equal-length Dominica or May sequences whose gaps differ by less than 2 ms on different recorders that day. A study assigning calls to wearers must instead exclude disputed credits. Never count multiple views as independent evidence. The dialogue table is a partial annotation. An empty interval cannot establish silence.

## Dive forecasts

[W02](../discoveries/dive.md) has two levels of reproduction.

```sh
python3 -I experiments/dive.py
```

The [45 derived events](dive-events.csv) have source row locators and three binary decisions. `fast` means the fifth click arrived under half a second from the first. `descending` means prior downward speed reached 0.9 m/s. `away` means at least 20 minutes to the next sustained visit to the top 10 m. This script recomputes **42 sound hits, 43 movement hits and 26.24 expected**. It counts every possible reassignment of fast labels within a tag and compares whole dates separately.

For the original sensor replay, download the first 12 S06 files in [inputs.sha256](inputs.sha256) from [Jacobs et al.](../SOURCES.md#s06-depth-and-posture). Put them in `$D/S06`. Together they occupy about 577 MB. Install NumPy and SciPy in an isolated environment. The example also installs the optional May reader.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy scipy xlrd==2.0.2
.venv/bin/python -I experiments/dive.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --tags "$D/S06"
.venv/bin/python -I experiments/closing.py --may "$D/S04"
```

We ran the pressure replay with NumPy 2.4.6 and SciPy 1.15.3. It reconstructs the three decisions on all 45 original rows. It replaces the first pressure sample, stops before possible tag release, and requires complete coverage. This run keeps the sample fixed. It cannot test the original caller assignments or independently reselect the excursions. The medians in the report come from the original continuous-time analysis.

## Listener depth

[F05](../theories/failed/fast-listener.md) uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file) and the [S06](../SOURCES.md#s06-depth-and-posture) v2 tag files from [Dive forecasts](#dive-forecasts). Download the listed files manually to the same external `D` directory. The listener script checks SHA-256 against [inputs.sha256](inputs.sha256). It reads eleven of the twelve sensor files. The third-ranked 078b contributes only to the annotation inventory. No manual row selection or audio interpretation is needed to reproduce these calculations.

From the root with those inputs, run the following in a fresh virtual environment. Tested with Python 3.14.8 on macOS.

```sh
python3 -m venv "$D/listener-env"
"$D/listener-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
"$D/listener-env/bin/python" -I experiments/listener.py "$D" --details
```

[listener.py](listener.py) prints exclusions and, with `--details`, the disposition of each non-focal opening, the two predictions and both error flags at 0.5. Row numbers include the header. `first` and `fifth` indicate the first failed motion check. Positive `delta_m` means deeper. The [plan](listener-plan.md) defines the ridge fits and date split. [Further controls](listener-checks.md) reuse these dates. Expect the following before the date deletion checks for each run.

| Run | Deeper / scored | Brier gain from adding fast |
| --- | ---: | ---: |
| Primary | 2/37 | −.00001585 |
| Allow underway | 14/77 | +.01454037 |
| Alternate view | 2/35 | +.00111044 |
| Alternate allowing underway | 14/73 | +.00050714 |
| Isolated | 1/32 | +.00123607 |
| Isolated allowing underway | 5/58 | +.01338635 |

For a direct spot check, take dialogue rows 420, 904 and 466 on `sw15_061bprh10.mat`. Set `i = floor(10 * (TsTo + ICI1 + ICI2 + ICI3 + ICI4))`. With zero-based indices, subtract the median of pressure samples `i-4` through `i` from the median of `i+196` through `i+200`. Expect **+3.4735, +5.2650 and −4.1724 m**, respectively. A separate local recount using sliding medians, direct timestamp searches and augmented least squares matched all six sets of rows, depth changes and forecasts at printed precision. This is a calculation check on the same data. The command above runs the published analysis only.

## Departure coverage

Start with the [W02 control](../discoveries/dive.md#hold-earlier-movement-fixed).
It uses the 45 local decisions and the standard library.

```sh
python3 -I experiments/dive_conditional.py
```

Expect 42 sound hits against 40.80 within tag and prior descent.
Both forecasts score 43/45 with each date held out. We use the majority
outcome in each training group. Ties use the descent flag. For probability
estimates we use (long trips + 1) / (trips + 2). Empty joint groups use
the movement group. We average squared errors within dates, then across dates.

For [T01](../theories/failed/fast-departure.md), use the same S01 file
and 12 W02 tags as above. Add the [S22 table](../SOURCES.md#s22-retagged-dominica-codas).
We used Python 3.12.11, NumPy 2.4.6 and SciPy 1.15.3.

```sh
mkdir -p "$D/S22"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S22/dswp-2014-2016-retagged-maor-2025.csv"
.venv/bin/python -I experiments/departure.py "$D" --details
```

Expect **87** primary departures, **1 before** and **16 after**.
The [independent count](departure-events.csv) uses zero-based samples and
one flag per window. We counted fast and slower fifth clicks, fast fifth
clicks from possible other voices (`other`) and first clicks at any tempo.
We used sorted windows, consecutive runs and decimal times for the
independent count. We compared all 87 rows after we selected the exits.
The two calculations share recordings. An incorrect flag or exit stops the replay.

Use `--details` for exit samples, exclusions, source rows and false alarms.
Source rows count the header as row one. For the exploratory alerts we
used the last 50 depth samples through click five on 10 Hz tags.
We required 120 s of history and 360 s of follow-up. Expect 3/92 fast
and 21/361 slower hits. The [plan](departure-plan.md) separates the
original test from the later checks.

For the additional checks, put all 23 S06 files in `$D/S06`. The
[version 2 archive](https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2)
includes the files in [inputs.sha256](inputs.sha256). Select the listed
MAT files by name. The replay checks their hashes before use.

```sh
.venv/bin/python -I experiments/departure.py "$D" --extra --details
```

Expect 0 before and 7 after on 43 departures from the spent dates,
apart from `sw133a`. The script reports both clocks for that tag.
We used 12.5 Hz for `sw133b` and `sw134a`, and 10 Hz elsewhere.
We applied W02 release limits where available and used file end elsewhere.

## Depth and elapsed time

Use the [departure inputs](#departure-coverage) for the 12 original tags.

```sh
python3 -I experiments/depth_clock.py "$D"
```

Expect 16 fast starts and 85 of 160 rotations at least as favorable for depth.
We compared the same 16 marks in both tables. See [the errors by date](../theories/current/depth-clock.md).

## Depth and detection

Use the [departure inputs](#departure-coverage) and the same environment.
Run these commands from the repository root.

```sh
.venv/bin/python -I experiments/visibility.py "$D" --details
.venv/bin/python -I experiments/visibility.py "$D" --extra --details
python3 -I experiments/other_tag.py "$D" --details
python3 -I experiments/missed_ascents.py
```

The first command requires 12 tags. The second requires all 23.
We matched the time in each 5 m band across the two legs of a dive.
See the [plan](visibility-plan.md) for the selection rules.
Expect 15 fast descents versus zero fast ascents in 77 primary pairs.
On the later dates expect six versus zero in 37 pairs.
On `sw103a` expect zero versus one in six pairs.

We checked the [per-dive counts](visibility-events.csv) with a separate
calculation. We sorted pressure samples in groups of five for the trailing
median. We scanned for shallow visits and used decimal times for arrivals.
The two calculations agreed on the source rows for all 609 comparisons,
including repeat checks of the same dives. Use `--details` for the
source rows and exclusions. Count the header as row one.

The CSV has one row per tag and dive. We used S01 except on `sw103a`,
where we used S22. We kept `sw133a` outside the later group (`spent`).
Sample numbers start at zero. Divide `samples_per_side` by `hz` for seconds.
Each flag indicates at least one mark in the retained samples.
We used arrival times for first clicks (`start`) and fifth clicks
(`fast` or `slow`). A zero cannot establish silence.

The last two commands use the standard library. For the companion check,
use both annotation tables. We took pressure limits from the 12 W02 files.
We excluded openings within 120 seconds of an exit on their own tag.
We matched four gaps with differences under 2 ms, then under 1 ms.
We required a unique peak in one-second bins and at least five
one-to-one matches. We compared the peak with shifts of 1–10 seconds.
Expect three tag pairs and 12 windows between clock anchors, with zero
companion starts. See the [clock offsets and limits](../theories/current/dive-visibility.md#did-another-tag-pick-up-a-missing-call).

For the [hypothetical misses](../theories/current/dive-visibility.md#how-many-missed-fast-ascents-would-change-the-result),
use the local CSV alone. We tried all date allocations through the first
failure of the sign test. To minimize the mean, we assigned misses to the
smallest dates first. Expect two misses for the statistical cutoff,
five for the ten-point target and nine for a reversal.

## Descent phase

Use the [departure inputs](#departure-coverage) and the same environment.
Run the commands from the repository root. Omit `--extra` for the
12 original tags. Use all 23 files for the full check.

```sh
.venv/bin/python -I experiments/phase.py "$D" --extra --details
.venv/bin/python -I experiments/phase.py "$D" --extra --details --forecast
```

In the first comparison, expect 14 versus 18 on 81 dives and seven
versus nine on 38 later dives. In [phase-events.csv](phase-events.csv),
we record both minutes even when rates differ. Use `status=matched`
for the main comparison. The `source` column identifies the table.
The [plan](phase-plan.md) gives time boundaries and speed limits.

The second command uses only the first minute for its forecast.
We scored 68/85 and 36/40 with either fast openings or any start.
In [phase-forecast.csv](phase-forecast.csv), `high` means ≥1.3 m/s,
`fast`, `start` and `fifth` refer to minute one, and `target` marks
a fast fifth in minute three. We used S01 for the CSV and checked
S22 on the same recordings. See the [errors](../theories/failed/descent-phase.md).

## Caller context

Use the same inputs. Include all depths.

```sh
.venv/bin/python -I experiments/caller_context.py "$D" --extra --details
```

Expect 11 hits and seven false alarms on the original 18 fast openings
after gaps in the annotations. Use [the plan](context-plan.md) for role
checks and [the report](../theories/failed/caller-context.md) for exclusions.
In [context-events.csv](context-events.csv), `row` refers to S01.
Count the header as row one. Use `strict=1` for the main sample.
The `descending` flag requires a prior rate of at least 0.9 m/s.

We compared two calculations for all 148 phase records, 125 forecasts
and 863 retained calls. The second analyst used decimal times, sorted
pressure windows and direct scans of consecutive samples. The commands
check the resulting classifications. No manual annotation is necessary.
We use one-sided sign reversals of whole dates for each stated direction.
They assume the signs are exchangeable under the comparison.
We kept the [later dates](#which-recordings-count) separate in all three tests.

## Caller identification

Set `D` as above. Retrieve [S22](../SOURCES.md#s22-retagged-dominica-codas)
with the [departure instructions](#departure-coverage). Use the older
[S01 catalogue](../SOURCES.md#s01-dominica-dialogues) in addition.
Run the following commands at the repository root with Python 3.11 or newer.

```sh
mkdir -p "$D/S01"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01/DominicaCodas.csv"
python3 -I experiments/identity.py "$D"
```

We checked file versions against [inputs.sha256](inputs.sha256).
We used the standard library. The [plan](voices-plan.md) distinguishes
the initial two-candidate comparison from the later tests.
We verified 63 original pairs against a [separate calculation](identity-pairs.csv).
Each row gives two labels, their test counts and balanced accuracy
for four gaps, duration and the proportions of the four gaps.

Expect 66.94% for four gaps and 64.14% for duration on 23 dates.
We used seed 1701 for 1,999 shuffles and refitted the held-out profiles.
We got a one-sided fraction of 1/2,000. For later dates, expect 71
correct on 368 familiar calls with the full roster.
The selective rule gives 46 correct on 130 answers across 383 calls.
Use `--details` for source rows and individual decisions.
Count the header as row one. See [errors and coverage](../theories/failed/caller-identification.md).

Use `python3 -I experiments/identity.py "$D" --drop-disputed` to omit both conflicting labels from the older catalogue.
Expect 914 test calls across 63 pairs and 66.63% on raw gaps.
The original pair table applies to the primary run.

## Paired motion

Use the [departure inputs](#departure-coverage), including the two additional files for 091a and 091b.
The [plan](paired-motion-plan.md) names the eight tags. We used the [original checksums](inputs.sha256).

```sh
python3 -I experiments/paired_motion.py "$D" --details
python3 -I experiments/speed_correction.py "$D"
```

Expect 137 shared openings, 133 full matches and 19 runs.
The [first test](../theories/failed/paired-motion.md) gives mean squared errors of 8.590 and 9.668 m².
The [speed comparison](../theories/failed/speed-correction.md) gives errors in this order.

1. Continue the speed from the previous two seconds.
2. Add a constant.
3. Use a constant and the share before click three.
4. Use a constant and the proportions of the four gaps.

Use `held` for predictions on other dates and `bound` for fits on the same observations.
Use `bounded` for held-out predictions with a surface limit. Expect 4.748, 5.034, 5.311 and 5.086 m².

## Coordinated turns

Use the [paired motion inputs](#paired-motion) with Python 3.12.11, NumPy 2.4.6 and SciPy 1.15.3.
Run from the repository root. The [synthetic tests](test_coordinated_turns.py) need no recordings.

```sh
python3 -IB experiments/test_coordinated_turns.py
python3 -IB experiments/coordinated_turns.py "$D" --details
```

Expect six passing tests. The [plan](coordinated-turns-plan.md) defines the signed scores and the control with unequal times.
The [analysis](coordinated_turns.py) uses the same ten input checksums as paired motion.
The four mean squared errors cover zero, previous coordination, movement history and movement with click spacing.
Expect 1.899, 2.709, 2.035 and 1.985 on 137 calls.
Expect 146 of 999 rotations to match or exceed the gain.

Use `case` for the date, caller, S01 and S22 row pairs, gap fraction, simultaneous score, unequal score and difference.
The last three values give the movement forecast, updated forecast and error saved.
Use `plot` for the tag, seconds from the local first click and one-second score in the [chart](coordinated-turns.png).
Use `chronology` for the start of each negative sequence.
Expect [one reversal](../theories/failed/coordinated-turns.md) after individual omissions, at S01 rows 1350 and 1501.

## Vertical gap

Use the [paired motion inputs](#paired-motion) and the same Python environment.
Run the [vertical gap test](vertical-gap-plan.md) from the repository root.

```sh
python3 -I experiments/vertical_gap.py "$D" --details
```

Expect 137 shared openings on four dates and 910 of 999 rotations at least as good as the original.
Read the first five errors as unchanged depth, speed, movement history, recipient update and caller update.
The [mean squared errors](../theories/failed/vertical-gap.md) are 1.866, 2.941, 4.569, 5.364 and 4.330 m².

## Gulf range

Use Python 3.12.11 and an external directory for [SWSS](../SOURCES.md#s174g-gulf-trio) and [LATTE](../SOURCES.md#s344l-three-tag-distances).
Run these commands from the repository root. The [analysis](gulf_range.py) checks both PDF hashes before extraction.

```sh
G=$(mktemp -d)
python3 -m venv "$G/env"
"$G/env/bin/python" -m pip install numpy==2.4.6 pillow==13.0.0 pypdf==7.4.2
curl -fLsS 'https://espis.boem.gov/final%20reports/3041.pdf' -o "$G/swss.pdf"
curl -fLsS 'https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/7720/A_description_of_LATTE_outputs_with_appendices_V2.pdf?isAllowed=y&sequence=3' -o "$G/latte.pdf"
"$G/env/bin/python" -I experiments/gulf_range.py "$G"
```

We set the axes and symbol template by inspection. Replay needs no manual marks.
Expect panel order B, C, A and an offset of 37,732 seconds.
Each `case` gives the minute since midnight, the tag, seven errors in metres and the saving against movement.
The first three errors compare unchanged distance, movement and the [planned approach](gulf-range-plan.md) on two distances.
The next four compare movement, the marked tag, the alternative tags and all pairs on three distances.
Expect 29 decisions with errors of 65.17, 57.42 and 59.05 m on the two distances.

Each `clock` line gives the shift in seconds, sample, count, two movement comparisons and three errors across all pairs.
The last four values give the best grid reduction, its error, the lower error bound and the maximum percentage gain.
Expect an upper bound of 4.87% across the 21 settings.
The [reversal check](../theories/failed/gulf-range.md) gives three cases in 73 later minutes and two in 40 earlier minutes.

## Paired voices

Use the [departure environment](#departure-coverage), both annotation
tables and the 12 original pressure files. Run from the repository root.

```sh
.venv/bin/python -I experiments/paired_voices.py "$D" --details
```

We rebuilt the 87 exits and the three [clock offsets](#depth-and-detection).
We counted 17 matching fast openings on five paired departures.
Twenty displaced offsets per comparison gave no matches.
Expect only one departure with a candidate caller. The next mark
retained the same role. In the output, W denotes wearer credit,
N denotes another role and ? denotes an unresolved label.
We report clock residuals in seconds. See [source rows and exclusions](../theories/current/paired-voices.md).

Separate implementations agreed on 265 pair scores across the six
identity comparisons and 252 windows across the two tables and three clock settings.
These counts include repeated checks of the same observations.

## Paired starts

```sh
python3 -I experiments/paired_starts.py
```

[W03](../discoveries/paired-starts.md) uses [19 derived opportunities](paired-starts.csv). The `earlier` and `later` columns refer to source row numbers or local reconstructed May tracks. `lag_ms` is the delay from the earlier to the later start. `margin_ms` subtracts the earlier voice's first gap from that delay. `both_split` records whether both new calls met the split-five definition.

The script rotates outcomes cyclically within each recording, preserving their order. Expect **3/4 versus 0/15**, a mean of 0.98 among the four under rotation, and **3/8** at 300 ms. The rotation replay takes the acoustic analysis as input. A new interpretation of the tracks should preserve the original scoring alongside the proposed change.

## Fourth click

[W04](../discoveries/fourth-click.md) comes with [counts by source and day](fourth-by-day.csv). Each row records the number of sharp and mild openings, the number in each group reaching seven, the matched subset and its reference. The reference is stored in sixths because a case can have one, two or three comparison calls. Divide the sum of `expected_sixths` by six.

```sh
python3 -I experiments/fourth.py
```

The four Caribbean groups give **51/107 versus 34/1,293**, with **48/99 versus 12 expected** after matching. The summary replay does not regenerate the original pairings or the reassignment of clicks hidden by overlap. Use [the selection rules](../discoveries/fourth-click.md) and [sources](../SOURCES.md) to challenge those steps.

## Third click forecast

[T-88](../theories/failed/third-click.md) uses the [S01 file above](#start-with-one-file), checked by SHA-256. Use Python 3.11+ with the standard library. Run from the repository root, with `D` still set as above.

```sh
python3 -I experiments/third_click.py "$D/S01/sperm-whale-dialogues.csv" --cases
```

Expect **509** forecasts on seven dates. Average each date's absolute errors equally. History misses by **22.951 ms** and adjusting for the other voice by **25.502 ms**. The best single weight in hindsight saves **0.144491 ms**. The [plan](third-click-plan.md) fixes the comparison. [Additional checks](third-click-challenge.md) are exploratory.

The final CSV section gives every scored case. `p,a,b` are source row numbers counting the header as 1. Times there are microseconds. Add a quarter of `surprise_us` to `base_us` and compare with `actual_us`. The next two fields show absolute misses. `clear` flags the retrospective collision check. Omit `--cases` for totals only. No manual choices are needed to replay the annotations.

### Third click on four other dates

The [transfer](third-click-transfer-plan.md) needs the same S01 file plus the [27 S04 sheets and S05 CSV](#other-recordings), all outside the clone. Keep [S19A](../SOURCES.md#s19a-retagged-deployment) in the original replay folder `S88A`. This folder name predates the shared source ID adopted in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37). For the optional waveform check, download the 13 FLACs in [this manifest](third-click-audio.sha256) from the [S04 audio folder](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) into `$D/S04`. Keep the original bytes and filenames.

```sh
mkdir -p "$D/S88A"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/S88A/$f"
python3 -m venv "$D/third-env"
P="$D/third-env/bin/python"
"$P" -m pip install xlrd==2.0.2 numpy==2.4.6 soundfile==0.13.1
"$P" -I experiments/third_click_transfer.py "$D" --audio --cases
```

Tested with Python 3.12.3. Without `--audio`, only xlrd is required. The inputs are checked against SHA-256. Expect **750** primary cases, **44.706 → 44.148 ms** against **41.873 ms** for repetition, and **29 of 84** waveform passes. The [report](../theories/failed/third-click.md#four-separate-dates) explains why the transfer failed.

With `--cases`, the final table gives the recording, row numbers, timings in microseconds and displaced cue where available. For May, rows refer to sheet one. The last 20 cases (`sw140a`) are the separate alternate view. They never enter the primary score or its rotation. `within` is the weakest within-call waveform correlation and `margin` is P–B similarity minus the larger of P–A and A–B. Blank cells mean no comparison. No manual reassignment of marks is required.

## Ongoing trains

[T-11](../theories/failed/overlap.md) needs the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file), all 27 [S04](../SOURCES.md#s04-may-recordings) sheets and the [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV from [Other recordings](#other-recordings) under the same external `D`. The script checks the launch hashes. With Python 3.11+ run from the root

```sh
python3 -m venv "$D/overlap-env"
"$D/overlap-env/bin/python" -m pip install xlrd==2.0.2
"$D/overlap-env/bin/python" -I experiments/overlap.py "$D" --details
```

[Plan and checks](overlap-plan.md). Expect 38 tagged pairs, 24 complete (12 vs 12 breaks) and 382 birth pairs, 181 complete (120 vs 125). Each `pair` line gives date, recording, recipient row, click number, entrant row, reference row, entrant lead in ms, exposed and reference outcomes, then the earlier check if possible. Rows include the header. One means a break. `end` and `conflict` are unknown. A separate local recount using full timestamp arrays and a direct match search agreed on all 420 pairs and their outcomes. No manual matching required.

## Recipient acceleration

[T-18](../theories/failed/acceleration.md) tests a [fixed increase](acceleration-plan.md)
in the forecast of movement by the whale wearing the tag. Use the
[S01 download above](#start-with-one-file) and seven [Jacobs et al. S06
version 2](../SOURCES.md#s06-depth-and-posture) files. In the archive's
Files list download these individual MATLAB files into `$D/S06`.
See [S18](../SOURCES.md#s18-tag-fields) for the acceleration fields.

```text
sw14_106aprh10.mat  sw14_114bprh10.mat  sw14_119aprh10.mat
sw15_061bprh10.mat  sw15_078aprh10.mat  sw15_085aprh10.mat  sw15_090aprh10.mat
```

From the repository root, with `D` set as above, use a clean Python 3.13
environment. Tested with 3.13.14. The [script](acceleration.py) checks all eight files against
[inputs.sha256](inputs.sha256). No manual event selection is required.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install numpy==2.4.6 scipy==1.15.3
.venv/bin/python -I experiments/acceleration.py "$D" --events
```

Both comparisons use mean squared log error averaged equally across dates.

- **Fixed +25% adjustment, 64 fast openings.** The adjustment improved 26
  forecasts and worsened 38. Error rose from **0.399618** with prior movement
  and activity to **0.428788** with the adjustment.
- **Fitted effect, all 376 eligible cases.** The sensitivity analysis estimated
  the effect of a fast opening on the training dates and evaluated it on the
  held-out date in each fold. Error was **0.393783** at baseline and
  **0.393778** with the fitted effect.

The rotation upper tail for the fixed rule is **0.5086**. Two further rotations
challenge subsets on the same dates. Omit `--events` to hide the individual
rows. Each row gives the S01 locator (header is row one), fast status, absence
of nearby competing marks, whether all four gaps reach 15 ms, the recent to
earlier activity ratio, observed log activity, three log forecasts and gain.
Negative gain marks a loss. This reconstructs the test given the published
role labels, processed sensors and W02 release cutoffs.

## Two-buoy pace test

[Plan](array-pace-plan.md) · [analysis](array_pace.py) · [result](../theories/current/array-pace.md).
Use [S09](../SOURCES.md#s09-whalesonic). Place the six original HDF5
files named in the [sample manifest](array-pace.sha256) in an external
directory `D`, or use the [optional range reader](array_download.py)
below with curl. It requests selected chunks from ETH, stores about
3.1 GB of decoded arrays outside the checkout and skips existing files.
The analysis validates every slice. Tested on Python 3.14.8.

```sh
python3 -m venv "$D/array-env"
P="$D/array-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 h5py==3.16.0
# Omit both download commands if using complete local HDF5 files.
"$P" -I experiments/array_download.py "$D"
"$P" -I experiments/array_download.py "$D" --transfer
"$P" -I experiments/array_pace.py "$D" --details
"$P" -I experiments/array_pace.py "$D" --transfer --details
"$P" -I experiments/array_pace.py "$D" --reset --details
"$P" -I experiments/array_pace.py "$D" --transfer --reset --details
```

Manifest keys are the recording stem, recorder, start second and length
in seconds. Hash the C-order little-endian float32 sample bytes, channel
order Tetra-A, B, C, Top under `recorders/Rec-*/channels`, 100 kHz,
before filtering and without an array header. Each `trial` line reports
date, minute start in seconds, two local path IDs, latest A, B anchor,
B return, two witness offsets, observed and baseline gaps, A and B
fractional changes, full witness flag and witness return. Times and
gaps after path IDs are sample indices or differences within the minute.
Offsets are witness minus primary, measured at latest A and estimated
from B history. Expect 32 development and 25 transfer cases, transfer
MAE 45.340 → 45.955 ms, rotation tail .691. The optional reset changes
coverage, leaving the same scored cases.

## Entry and movement

[Plan](entry-motion-plan.md) · [analysis](entry_motion.py) · [results](../theories/current/entry-motion.md).
Keep `D` outside the checkout. Use the [S01 dialogues](#start-with-one-file).
From [S06 v2](../SOURCES.md#s06-depth-and-posture) put eight MAT files
in `$D/S06`. Their names are `sw14_106aprh10.mat` and the corresponding
files for 14_114b, 14_119b, 15_061b, 15_078a, 15_085a, 15_090b and
16_103a. Add the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV.
Every input is SHA-256 checked. Tested on Python 3.14.8.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/motion-env"
"$D/motion-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
"$D/motion-env/bin/python" -I experiments/entry_motion.py "$D" --details
```

Expect 399 development and 15 transfer cases, savings −.004194
and +.007085, refitted rotation tails .881 and .033. The conditional
transfer tail is 2/10. Each `trial` line gives tag, REC, wearer and
other CSV rows (one-based with header), seconds since other start,
observed log movement, baseline, update and squared-error saving.
Offsets in samples label the earlier-motion and clock controls.

## Vertical array

[Plan](vertical-plan.md) · [detector](vertical.py) · [independent check](vertical_check.py) · [result](../theories/failed/vertical-order.md).
Download the `mergedwav` files from [S06 v2](../SOURCES.md#s06-depth-and-posture)
into an external directory `D` with the [original names](vertical.sha256).
The scripts check SHA-256 before opening audio. File 005 alone suffices
for the short check. All 30 take about 5.15 GB. Tested on Python 3.14.8.

```sh
python3 -m venv "$D/vertical-env"
P="$D/vertical-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/vertical_check.py "$D" --file 5
"$P" -I experiments/vertical.py "$D" --file 5 --details
# Full deployment
"$P" -I experiments/vertical.py "$D" --details
"$P" -I experiments/vertical_check.py "$D"
"$P" -I experiments/vertical.py "$D" --details --without-geometry
```

Expect file 005 span 59.6701 ms at full rate, 59.6667 ms in the
detector. Full run 28 files with channel 2 zero, 2,699 matches, 1,432
geometry vetoes, one series, no pair. Ignoring geometry gives eight
series, still no eligible pair. Peak indices and lag vectors in
`train`, `wide` and `strong` rows are zero-based 72 kHz samples within
file, channels 1, 3, 4, 5 relative to 3. The next entries are signs
for 1, 4 and 5, minimum absolute correlation, largest absolute rival
and span in milliseconds. Use `--file` only for individual checks.
Rotations are informative only with at least two eligible series.

## Pacific arrival test

[Plan](pacific-arrival-plan.md) · [analysis](pacific_arrival.py) · [results](../theories/current/pacific-arrival.md).
Use [S08](../SOURCES.md#s08-hawaiian-array). Set `D` to an empty
directory outside this checkout. The sample uses about 5.2 GiB.
Python 3.14.8, libsndfile 1.2.2. The script checks the FLAC hashes.

```sh
python3 -m venv "$D/pacific-env"
P="$D/pacific-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
while read -r hash file; do
  curl -fLsS "https://storage.googleapis.com/noaa-pifsc-bioacoustic/${file%%_*}_FLAC/$file" -o "$D/$file" || exit 1
done < experiments/pacific-arrival.sha256
"$P" -I experiments/pacific_arrival.py "$D" --details
"$P" -I experiments/pacific_arrival.py "$D" --transfer --details
"$P" -I experiments/pacific_arrival.py "$D" --extra --details
"$P" -I experiments/pacific_arrival.py "$D" --reverse --details
"$P" -I experiments/pacific_arrival.py "$D" --reverse --transfer --details
```

For manual sample auditing, look up species 46 in Species_Lookup,
match the planned detections in 1705_OdontoceteDetections and
1706_OdontocetesDetections to the respective VisualSightings and
Array sheets in the [workbook](../SOURCES.md#s08-hawaiian-array).
No manual click labels needed. Times in trial rows are 100 kHz ticks
from file start. Columns give file, condition, A and B path IDs,
latest A and B, median gap of B, projected B minus projected A,
last B gap, observed gap, possible masking, then alternative
separation and observed gap at the opposite end of the array.
Expect 72 pairs, four close forecasts at 26.455 ms MAE before and
after shifting, 26/30 wider forecasts scored. Zero pairs on the other
dates or with reversed channels.

## Bottom pressure test

[Plan](bottom-pressure-plan.md) · [analysis](bottom_pressure.py) · [results](../theories/current/bottom-pressure.md).
Use [S09](../SOURCES.md#s09-whalesonic). Set `D` to an empty directory
outside the checkout. The ten original FLACs use about 3.1 GiB.
Skip the downloads if the files and `channels.yaml` are already
there. The optional [buoy check](bottom_buoys.py) uses public byte
ranges via curl. Omit `--remote` to read the original HDF5 in `D`.
Python 3.14.8, libsndfile 1.2.2. All sample hashes are checked.

```sh
python3 -m venv "$D/bottom-env"
P="$D/bottom-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 h5py==3.16.0
url=https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones
while read -r hash file; do
  curl -fLsS --retry 2 "$url/flac/$file" -o "$D/$file" || exit 1
done < experiments/bottom-pressure.sha256
curl -fLsS "$url/channels.yaml" -o "$D/channels.yaml"
"$P" -I experiments/bottom_pressure.py "$D" --transfer --details --audit
"$P" -I experiments/bottom_pressure.py "$D" --next --details --audit
"$P" -I experiments/bottom_pressure.py "$D" --extra --details --audit
"$P" -I experiments/bottom_buoys.py "$D" --remote --bounds
```

The first command includes development. Expect 27/32 transfer
forecasts verified, 20/26 on the next file and 43/55 on extra
dates. The December 19 gain flips from +.001111 to −.006296
under the alternative pulse check. Zero of four buoys corroborate
the candidate. No manual pulse decisions needed for replay.

Trial lines give day (`next` means December 19 at 22:10), A and B
path IDs, three A and three B arrival times, B period, number of
sensors showing a rise on A, B and earlier A, baseline probability,
status and observed gap (zero for missing). Times and gaps use
50 kHz ticks from file start. The audit prints B reference time,
candidate triplet, shifted sensor offset in ms in the shift field,
timing errors and waveform correlations. On a `supported` line the
shift follows the B reference tick and error is in ticks. Rejected
peaks name the sensor, tick, RMS/background ratio and competing
peak offset. Buoy lookup uses Tetra-A at 100 kHz on each recorder
from 852 to 874 seconds, hashing little-endian float32 bytes.

## Later repertoire

[Plan](later-repertoire-plan.md) · [analysis](later_repertoire.py) · [results](../theories/failed/later-repertoire.md).
Set D to an empty directory outside this checkout. Python 3.14.8
and curl. The script checks the hashes of [S01](../SOURCES.md#s01-dominica-dialogues)
and [S82R](../SOURCES.md#s82r-recording-identifiers).

```sh
mkdir -p "$D/S01"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install openpyxl==3.1.5
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01/DominicaCodas.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx -o "$D/Results.xlsx"
"$D/env/bin/python" -I experiments/later_repertoire.py "$D" --details
```

Expect 80 issued, 18 without later observations. Savings .00417042
on 21 early targets and −.00390470 on 41 later ones. Rotation tails
.006 and .924. Details give unit, recipient, both dates, counts,
target fraction, five forecasts, saving, companion counts and number
of unknown calls in shared recordings. No manual matching.

## Close lead

[Plan](close-lead-plan.md) · [analysis](close_lead.py) · [result](../theories/current/close-lead.md).
Use [S09](../SOURCES.md#s09-whalesonic) and [S87M](../SOURCES.md#s87m-norway-annotations).
Set D to an empty external directory. Allow about 4 GB of space.
Tested with Python 3.14.8, curl and libsndfile 1.2.2. The
[reader](lead_download.py) fetches public ranges. Add `--local`
to its two calls to use full original HDF5 files already in D.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 h5py==3.16.0
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv; do
  curl -fsSL --retry 2 "$url/$f/content" -o "$D/$f" || exit 1
done
"$P" -I experiments/lead_download.py "$D"
"$P" -I experiments/close_lead.py "$D" --details
"$P" -I experiments/lead_download.py "$D" --transfer
"$P" -I experiments/close_lead.py "$D" --transfer --details
"$P" -I experiments/lead_local.py "$D"
```

[Checksums](close-lead.sha256) for WAV and CSV use file bytes.
For NPY use the decoded little-endian float32 sample bytes,
no header. IDs 0–9 follow FILES in the reader, then the buoy letter.
IDs 2 and 4 lack a primary channel and are skipped. Local checks
use A, B, C, Top in that order on each of three buoys.

Expect zero residual ticks on the 28 alignment checks. Trial lines
give path A and B reference ticks, signed leads on buoys B, C, D,
median and observed interval (zero for missing), all in 10 µs
ticks relative to excerpt start. Error order follows the results
table. Expect 12 manual-supported forecasts, 15 automated, one
later, zero primary transfer and three additional. The nine
extra channels in the [local check](lead_local.py) give no buoy
passing all criteria. No manual matching.

## Shared foraging

[Plan](shared-foraging-plan.md) · [analysis](shared_foraging.py) · [results](../theories/failed/shared-foraging.md).
Use [S23](../SOURCES.md#s23-norway-sonar-states) and [S95T](../SOURCES.md#s95t-norway-deployment-clocks).
Use an empty external directory D, Python 3.14.8 and curl.
Table 1 clock values are in the script. No manual matching.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
file=spermwhale_sonar_state_series.csv
curl -fsSL --retry 2 "https://zenodo.org/api/records/5014421/files/$file/content" -o "$D/$file"
"$P" -I experiments/shared_foraging.py "$D/$file" --details
```

Expect 7,182 training rows and 654, 652 and 658 target minutes.
Brier .06676689 to .06695817, shift tail .864. The ten-minute
alternative saves .00017082 and the joint upper tail is .194.
Each minute line prints tag, target and two donor window starts
in seconds since midnight July 18 UTC, cue, outcome and the six
probabilities in the order of the forecast table. Donors are
alphabetical excluding the recipient. All source hashes checked
by the script for the input CSV.

## Next opening

[PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5) uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file) and all 27 [S04](../SOURCES.md#s04-may-recordings) worksheets from [Other recordings](#other-recordings) under the external directory `D`. The script verifies their hashes. No audio or manual reassignment is needed. From the root with Python 3.11+ run

```sh
python3 -m venv "$D/gap-env"
"$D/gap-env/bin/python" -m pip install xlrd==2.0.2
"$D/gap-env/bin/python" -I experiments/next_gap.py "$D" --details
```

[Expected scores](../theories/failed/latest-gap.md) after the source audit are 213 returns at 46.4600 and 34.9210 ms (216 alternate). The script first prints 47 candidate links with 90 flagged rows across tags, then both original runs, both audited runs and the two unchanged May runs. Original scores are 215 returns with context and updated errors of 44.3280 and 32.8560 ms, then 61 May returns at 37.1698 and 44.6194 ms. Details include row numbers (header = 1), unscored issues, time from A2 to B1 and all errors. The [plan](next-gap-plan.md) includes the secondary checks. Only the first eligible cue after the previous wearer start counts, even when the five seconds elapse unscored. A separate recount by grouping on the next wearer start and computing errors directly from the five locators agreed across the four runs.

## Spectral entry test

[Plan](spectral-entry-plan.md) · [analysis](spectral_entry.py) · [results](../theories/current/spectral-entry.md).
Set `D` outside the checkout. Put eight [S06 v2](../SOURCES.md#s06-depth-and-posture)
sensor files under `$D/S06`. Use `sw14_106aprh10.mat` and corresponding
files for 14_114b, 14_119b, 15_061b, 15_078a, 15_085a, 15_090a and
16_103a. Download the [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S58B](../SOURCES.md#s58b-spectral-labels) tables as follows.
All inputs are SHA-256 checked. Tested on Python 3.14.8.

## Paired opening test

[Plan](paired-opening-plan.md) · [analysis](paired_opening.py) · [results](../theories/current/paired-opening.md).
Use an external directory `D` with [S01](#start-with-one-file) and
the 27 [S04](#other-recordings) sheets above. Put the [S19A](../SOURCES.md#s19a-retagged-deployment)
file directly in `D`. For the second run add [S05](#other-recordings)
and copy the 33 paired [S62R](../SOURCES.md#s62r-remote-codas) original
WAV and XLS files to `$D/Remote`. Use the source files without spreadsheet
conversion or renaming. See the [additional checksums](paired-opening.sha256).
Tested with Python 3.14.8 and libsndfile 1.2.2.

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
for f in codamd.csv codasp.csv; do
  curl -fLsS "https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/$f"
done
python3 -m venv "$D/spectrum-env"
P="$D/spectrum-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/spectral_entry.py "$D" --details
```

Expect 464 manual forecasts, development savings −.000420, transfer
unavailable. Automatic selection gives 407 plus seven, savings −.000939
and +.001589. Each trial line reports tag, recording, S19A rows
(count the header), manual and automatic categories, type, seconds
from anchor end to next start, observed switch, baseline and updated
probabilities and Brier saving.

python3 -m venv "$D/paired-env"
P="$D/paired-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$P" -I experiments/paired_opening.py "$D" --details
"$P" -I experiments/paired_opening.py "$D" --anonymous --details
```

Expect 174 development and 75 transfer pairs, savings −.004097 and
+.000627. The second run gives 23 and 213 remote pairs with two and
34 waveform passes respectively, and 2,203 birth pairs. Trial rows
give day, recording, A and B rows (one-based including any header),
roles (1 wearer, 0 pooled others, −1 unknown), lag, A and B gaps
in seconds, baseline and updated quick probabilities, and Brier
saving. Audio rows give recording, row pair, minimum within-series
and maximum between-series correlations. Remote sheets have no header.

## Late returns

[Plan](late-return-plan.md) · [analysis](late_return.py) · [date scores and counterexamples](../theories/failed/late-return.md)

Set `D` outside the checkout. Use the [dive environment](#dive-forecasts) with NumPy and SciPy.
We used Python 3.12.11, NumPy 2.4.6 and SciPy 1.15.3.
Download the [S19A annotations](../SOURCES.md#s19a-retagged-deployment) into that directory.

```sh
mkdir -p "$D/S06"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
```

Put these original [S06 version 2](../SOURCES.md#s06-depth-and-posture) files under `$D/S06`.
Use names like `sw14_106aprh10.mat`. The last tag uses `sw16_134aprh13.mat`.

- Development uses 14_106a, 14_114b, 14_119b, 15_061b, 15_078a, 15_085a and 15_090a.
- The later check adds 15_091a, 15_097a, 15_100b, 16_103a, 16_115b, 16_133a and 16_134a.

Run the first command for development. Use the second for the complete replay.

```sh
.venv/bin/python -I experiments/late_return.py "$D"
.venv/bin/python -I experiments/late_return.py "$D" --details --later
```

We check [launch](inputs.sha256), [table](paired-opening.sha256) and [additional](late-return.sha256) checksums.
Expect 460 development returns, 79 cues and mean savings of −.00593722.
Expect 106 later returns, seven cues and −.00056074.
We found reciprocal triples at rows 3607–3609 and 2687–2689.
The two samples have one tag per date. We use companion tags for checks.

For `case` lines read set, tag, previous B, current B, last A and next B rows.
Count the header as row one. Zero for A means no marked cue.
Then read seconds from projected beat, delay and pulse flags, baseline probability and updated probability.
For `unknown`, the last number gives the baseline probability. Zero for the target means no return within the horizon.
The pulse score uses the original denominator and raises odds only for cues that pass the retrospective check.
In `clock` lines A means nonwearer, B means wearer, and a dash marks an unresolved match on that recorder.
In `pulse` lines read tag, row, pulse estimate in ms, reference count, reference median and status.

We checked 566 predictions, 144 unscored decisions and 25 clock comparisons against separate calculations.
These checks use the same recordings. We made no manual timing adjustments.

## Early share

Use the [late return inputs](#late-returns) and the [steady beat selection](#steady-beat).
The [plan](early-share-plan.md) specifies how we forecast the fraction before click three.

```sh
python3 -I experiments/early_share.py "$D" --details
```

Expect 89 development forecasts and 23 later forecasts. The added fraction reduced error by 2.76% and 0.48%.
Read each `case` as sample, tag, P/Q/A/R rows, observed fraction, baseline, expected A, A residual, update and saving.
The last flags indicate separate openings and distinct pulse estimates.
The `ceiling` rows give the best weight and its saving after we saw the answers.
See [date scores and counterexamples](../theories/current/early-share.md).

## Steady beat

[Plan](steady-beat-plan.md) · [analysis](steady_beat.py) · [scores and counterexamples](../theories/failed/steady-beat.md)

Set `D` outside the checkout. Use Python 3.11 or newer.
Fetch the [S19A table](../SOURCES.md#s19a-retagged-deployment) for the first two samples.
We used Python 3.12.11 and the standard library for these commands.

```sh
mkdir -p "$D"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
python3 -I experiments/steady_beat.py "$D"
python3 -I experiments/steady_beat.py "$D" --details --later
```

For May, retrieve the [27 launch worksheets](#other-recordings) into `$D/S04`.
Use the [original FLAC files](../SOURCES.md#s04-may-recordings) with matching names in that folder.
We need 140a/2,3,15,16, 140b/11,12,13,14,25 and 143a/1–7,9.
We check [workbook](inputs.sha256), [T-88 audio](third-click-audio.sha256) and [additional audio](steady-beat.sha256) checksums.
Use these commands for the full check.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy==2.4.6 xlrd==2.0.2 soundfile==0.13.1
.venv/bin/python -I experiments/steady_beat.py "$D" --details --later --may
```

We tested these package versions with Python 3.12.11.
Expect 331, 75 and 41 steady returns. Expect 90, 24 and seven partner forecasts.
We found no large change in 255, 57 and 15 comparable five-click triples.
May includes two dates. We show 140a as a separate view of May 20.

- `case` gives the tag, P/Q/R rows, beat group, two periods in seconds, cue status and last A row (zero if absent).
  Then read Q and R spans, change, lower bound and flags for count, duration, collision-free clicks and pulse agreement.
  May row labels contain tag, file number and worksheet row. Count headers as row one.
- `forecast` gives tag, R and A rows and five errors in the printed order.
  `distance` gives sample, R row, distances to Q, P, equal gaps and A, then decoy count and mean distance.
  `contrast` gives sample, R, distances to Q and A, duration match, source check and mean distances to other Q and A calls.
- `audio` gives R row, wearer and two-role flags, weakest within-call and weakest between-call correlations for the wearer.
  `neighbor` gives the row in 143a/5, role, start relative to row 7, span in seconds and distance to row 7.
  `vs-return` compares the peak estimate with the interval bounds. Use the larger of the two lower bounds.

Separate implementations checked the selected calls and scores on the same recordings.
We did not move marks by ear. We kept the original labels even where the waveform check failed.

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).
