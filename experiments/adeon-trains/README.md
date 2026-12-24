# Click trains of sperm whales in 624 ADEON recordings

@yesetsissenov with Claude Code (Opus 5.6) · [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857) · 23 December 2026 · a by-product of [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545)

**8,719 click trains with time, direction, pace and level, from 79.5 hours of public four-channel sound off the south-eastern United States.** If you need to know when sperm whales were heard and from where, you can start here and skip 14.7 GB of audio. A train is a chain of clicks from one direction. It is a piece of one whale's clicking at best, and often less.

- [trains.csv](trains.csv): one row per train.
- [files.csv](files.csv): one row per recording, also the 71 without a train, with its path, MD5 and a checksum of its clicks.
- [SHA256SUMS](SHA256SUMS): checksums of both.
- [dates.csv](dates.csv): the 63 dates and sites used here (`dev`), the 56 that stay closed (`held`), and 78 others with whales marked (`marked`). From the lists of #1545 and [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524).
- [adeon_trains.py](../adeon_trains.py) rebuilds rows from the public sound and compares.
- [Pulse spacing](../adeon-spacing/README.md), more columns for these trains: the gap between the pulses of a click, a measure of whale size. 692 trains have a value. Same `file` and `train`.

## Which rows to use

| `echo` | Trains | What it is | Use |
| --- | ---: | --- | --- |
| `no` | 3,437 | Steady for at least one minute and not a repeat of a longer train | The tracks of #1545. Start here |
| `yes` | 2,025 | Repeats a longer train (`echo_of`) at one lag, mostly a reflection | Leave out when counting whales |
| `untested` | 3,257 | Too short or irregular for the echo test, median 34 clicks | Clicks were heard from there. Not a count of whales |

## Good for

- finding minutes with one, two or many clicking whales, and recordings to listen to
- following directions within a recording
- click pace of whales within a recording, and how it differs between encounters
- testing another detector or tracker on the same files

## Not good for

- **How often whales are there, or when they are absent.** The recordings were chosen from hours that ADEON's worksheets mark with sperm whales. No train means that this program found none.
- **Season, region or trends.** 582 of the 624 recordings are from one site, Blake Escarpment (BLE). One encounter, 28 October to 4 November 2019, holds 43% of the `echo = no` rows. All of those rows come from 26 encounters.
- **Counting whales.** One whale leaves several rows, and whales less than about 6.5° apart share one.
- **Timing between two whales.** Single clicks are not in the table.
- **Codas and buzzes.** The program looks for steady clicking.
- **Compass bearings, range or depth.** Directions are relative to the recorder, whose heading we do not know.

## How good is it?

`python3 -s -E experiments/adeon_trains_quality.py` prints these numbers and the counts above from the tables, [planted.csv](planted.csv), [shifted.csv](shifted.csv) and [look.csv](look.csv).

**Missed trains.** We cut 92 trains of loud whales out of their recordings, click by click, and laid them 150 times into a recording of the same recorder from another encounter, at five levels. The median row has 19 dB with `echo = no` and 16 dB with `untested`.

| Level over noise | Came back as a train (95% range) | Its clicks that are in the train | In two or more pieces |
| ---: | ---: | ---: | ---: |
| 12 dB | 84% (78 to 90) | 22% | 53% |
| 15 dB | 97% (95 to 99) | 50% | 49% |
| 18 dB | 98% (96 to 100) | 71% | 37% |
| 22 dB | 98% (96 to 100) | 83% | 31% |
| 26 dB | 98% (96 to 100) | 88% | 24% |

A planted whale counts as back if at least 70% of the clicks of some train are its own. Few whales are missed, but a faint one loses most of its clicks and often breaks into pieces. At 12 dB half of the trains are `untested`. About 1% were wrongly called an echo. With another train within 15° (19 of the 150 cases), 85% came back, against 96 to 98% without. Half of the trains that came back have a direction within 0.4° of the planted one and an interval within about 0.02 s, but in one of twenty the direction is off by about 6.5° or more, and in one of twenty the interval by about 0.13 s or more. **These numbers are optimistic:** we could only plant whales that the program had already followed, without the clicks it had missed.

**Invented trains.** The blind look below is our only real measure. We also delayed the channels against each other by 1 to 3 s in 100 recordings. No click and no train was left, against 1,314 trains. This only shows that unrelated noise on the four channels does not pass as a click. It says nothing about trains that mix two whales or hold real sounds of something else.

**A blind look.** A fresh model of the same family judged 60 pictures without knowing the direction or the mix of cases. It saw the times, levels, waveforms and spectrum of the marked clicks.

| Pictures | Called one regular source | Called sperm whale clicks |
| --- | ---: | ---: |
| Table, `echo = no` | **18 of 22** (95% range 61 to 93%) | 22 of 22 |
| Table, `echo = untested` | **6 of 14** (21 to 67%) | 11 of 14, 3 unsure |
| Laid whales, known to be one | 11 of 12 | 12 of 12 |
| Two whales mixed on purpose | 0 of 6 | 6 of 6 |
| Random clicks of a recording | 0 of 6 | 6 of 6 |

So expect about one in five `echo = no` rows to hold clicks of a second source, and more than half of the `untested` rows. No person has checked the pictures.

## Columns of trains.csv

| Column | Meaning |
| --- | --- |
| `recorder` | Site and deployment: BLE3, BLE4 (868 and 900 m deep), SAV3, SAV4 (790 and 814 m) |
| `file`, `train` | Recording and number of the train in it. The file name holds the start in UTC |
| `start_s`, `end_s` | First and last click, seconds from the start of the recording. The program skips the first 5 s |
| `clicks` | Clicks found. A train needs 18, and then repeats within 30 ms are dropped, so 9 rows have 16 or 17 |
| `interval_s` | Median of the regular intervals. An interval is regular if it is within 25% of the median of its neighbours, which must be 0.3 to 2 s |
| `regular` | Share of regular intervals. Low values mean missed or foreign clicks |
| `azimuth_deg` | Median direction in the plane of the recorder's two horizontal arms, from the arm of channel 2 towards the arm of channel 4. Not a compass bearing |
| `elevation_deg` | Median angle above that plane |
| `click_error_deg` | Median distance of a click from the median direction of its 10 s. Random error only |
| `drift_deg` | Angle between the first and the last 10 s |
| `level_db` | Median peak over the noise, 1.9 to 7.4 kHz. Not a source level and not calibrated |
| `spectrum_db` | Median level at 1 to 4.5 kHz over 6.5 to 7.8 kHz. Rows under 6 dB are left out as not sperm whale |
| `steady_minutes` | Minutes with at least 15 usable changes of interval |
| `echo`, `echo_of` | See above, and the longer train that it repeats |
| `echo_minutes` | For `echo = no`: steady minutes in which it and another such train repeat each other all the same |
| `nearest_deg`, `near_15` | Mean angle to the nearest other train during their common 10 s bins, echoes included, and 1 if under 15°. That holds for 78% of rows. Such trains can swap clicks |
| `tilt_uncertain` | 1 for all of BLE3. Its lean seems to have changed from about 2° to 18° between November 2018 and the end of October 2019. We have not corrected it, so do not compare its angles between dates |

**Known traps.** The clocks of BLE3 and BLE4 differ by 51 s (we and [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) found this separately). No two rows here come from both at once, but remember it when you add other recordings. Recordings last 5 or 9 minutes with gaps between them, so a train that touches an edge was cut there.

## Is anything reserved in here?

No. #1545 planned to ask whether one whale's click shifts another's next click. It ended as a result about methods and is not scored. Its 549 held-out recordings stay closed for the timing of clicks between whales. They are not unseen: #1255 scored 73 of them, and #1524 searched them for codas.

- **By recording.** All 624 recordings are development files of #1545, listed there by name and MD5. We opened no held-out recording for this table.
- **By encounter.** Dates of one site at most two days apart are one encounter, whichever recorder heard them. We joined all 197 dates in [dates.csv](dates.csv) this way. Our 63 dates and sites form 43 encounters. None of these holds a reserved date, and the nearest reserved date is 8 days away. So no train had to be removed. The self-test fails if this changes.
- **Under the first split of #1545 it was different.** Then 23 of our dates, with 4,710 of the 8,719 trains, shared an encounter with a held-out date. #1545 has since taken those held-out dates out of its reserved set, so they are neither reserved nor in this table.
- **By content.** A push between whales needs the time of every click, and the table has none. We did not compare the clicks of two whales, except to find echoes.

Eight days separate encounters, not whales. Some whales may be on both sides.

These dates have been looked at many times. Use them to build a method, not to confirm a finding. [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) by @abarsegov gives position and speed per minute for whales in 152 of the same recordings by another method, and [#1523](https://github.com/DenisSergeevitch/whales2human/pull/1523) lists 407 of them.

## Rebuild and compare

Run in bash from the root of a clone. `$D` is an empty folder outside it. No key is needed.

```sh
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3 soundfile==0.14.0
export OPENBLAS_NUM_THREADS=1
"$D/env/bin/python" -s -E experiments/adeon_trains.py                          # 3 random recordings, about 70 MB
"$D/env/bin/python" -s -E experiments/adeon_trains.py --check all --procs 4    # all 624, 14.7 GB pass through
```

Expect `3 of 3 recordings give the same rows`. We ran the full check twice. On the machine that built the table, 624 of 624 give the same rows, with clicks the same bit for bit. On another processor all 624 give the same rows, but only 26 the same checksum of clicks, probably from rounding. So `clicks differ` after `the same` is no fault. The program checks each download against its MD5 and keeps no sound. The detector is that of [T-1152](../../theories/current/adeon-onsets.md) by @weals-theater, unchanged. The tracker and the echo rule are those of #1545, and the `echo = no` rows equal its own tracks in all 624 recordings.

## Source, terms and credit

Sound: University of New Hampshire and JASCO Applied Sciences. 2020. ADEON Raw Passive Acoustic Data. NOAA National Centers for Environmental Information. https://doi.org/10.25921/0ysj-0c90, accessed 22 December 2026. Principal investigator Jennifer Miksis-Olds, with BOEM, ONR and NOAA.

The [archive page](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data) names no licence. It asks for the citation above, gives no warranty and leaves the user responsible for the use of the data. **Please cite ADEON whenever you use this table.** No sound is included.

Hours with sperm whales: Martin and Miksis-Olds, [hourly presence worksheets](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. We used them to choose recordings and copy no rows. Our tables and programs fall under the [licence of this repository](../../LICENSE).
