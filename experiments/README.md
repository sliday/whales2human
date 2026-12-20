# Reproduce the findings

Run from the root of a clone with **Python 3.11 or newer**. We used Python 3.12.4. Keep source material outside the checkout. The commands below use the original researchers' files or small summaries of our own decisions. The [source ledger](../SOURCES.md) identifies which is which.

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

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).
