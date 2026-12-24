# T-1878 · Fixed-phase peaks passed in 7 of 15 HAT files and none of the 11 planned files

[#1878](https://github.com/DenisSergeevitch/whales2human/pull/1878) · [First plan commit](https://github.com/weals-theater/whales2human/blob/79cebe50fa7c40727a13d55a9f6bbef623c4112d/experiments/buoy-second/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/buoy-second/plan.md)

**Keep the screen as a diagnostic.** No JAX, VAC, BLE or WIL file passed in the original eleven. In a separate post-score extension the same screen passed on 7 of 15 HAT dates. The source is unidentified. The original station comparison missed its prediction. The strongest flagged file in that panel had 7 fixed hits against 4 drifting and a minimum of 24.

The September JAX example in [#1152](../../theories/current/adeon-onsets.md) had good agreement between peak detectors but possible interference from active sounders. A strong disturbance repeating at one fixed phase of a recorder second should recur in a narrow gate learned from earlier peaks. We tested this single mechanism in the eleven previously retained files. They were selected for other analyses, so the sample is enriched for noteworthy clips.

### Held phase within each file

In each second take the largest summed squared change across four channels. Use seconds 10 through 69 to choose the 30 ms gate with most hits, then count its hits over 120 later seconds. The decoy gate advances 10 ms each second. Uniform phases give an expectation of 3.6. A flag requires ≥24 fixed hits and ≥12 more than the drifting control. The phase is the middle 10 ms bin in recorder time, numbered from zero.

| Station | UTC date and file start | Phase | Fixed | Drift |
| --- | --- | ---: | ---: | ---: |
| JAX | 2020-09-29 22:41:01 | 0 | 1 | 1 |
| JAX | 2020-12-11 04:41:01 | 56 | 7 | 4 |
| VAC | 2019-03-28 13:41:39 | 63 | 5 | 6 |
| VAC | 2019-05-24 23:41:39 | 60 | 2 | 1 |
| VAC | 2020-04-13 02:42:11 | 27 | 6 | 4 |
| BLE | 2018-12-08 21:06:18 | 30 | 5 | 4 |
| BLE | 2019-10-28 18:06:18 | 30 | 4 | 5 |
| BLE | 2019-10-28 18:46:18 | 2 | 2 | 3 |
| WIL | 2019-07-15 15:54:54 | 94 | 5 | 4 |
| BLE | 2020-03-22 04:39:58 | 48 | 4 | 4 |
| BLE | 2020-07-06 05:59:56 | 49 | 5 | 5 |

All eleven files had coverage through second 190. The two October BLE cuts count as one date. JAX and VAC reached 0/5 dates against the required 3/5, with 0/5 on BLE and WIL. Removing any one date leaves both fractions zero. HAT was also designated a sounder site but has no retained file in this panel.

As a post-score software control, a pulse in the final phase bin every second gave 120 fixed and 3 drifting hits. This verifies wraparound only. Subdominant signals, other periods and unlogged clock changes could evade the screen. These peaks need not come from a whale. The September case still needs a direct instrument check.

### Post-score extension to all 15 HAT recordings

**Seven of 15 HAT files passed on seven distinct UTC dates.** The maintainer reported the HAT result during review of [#1878](https://github.com/DenisSergeevitch/whales2human/pull/1878#pullrequestreview-6474082373), before our recount. We applied the unchanged file rule to every HAT entry in the [#1152 inventory](../../experiments/adeon-onsets/files.csv). All 15 had 120 evaluation seconds. A pass requires at least 24 fixed hits and at least 12 more fixed than drifting hits. These dates are separate from the planned comparison. Its negative result is limited to the eleven JAX, VAC, BLE and WIL files above.

| HAT file stem | Phase | Fixed | Drift | Pass |
| --- | ---: | ---: | ---: | --- |
| AMAR501.20190104T100105Z | 27 | 2 | 7 | no |
| AMAR501.20190405T010105Z | 23 | 16 | 1 | no |
| AMAR501.20190927T160105Z | 0 | 40 | 3 | yes |
| AMAR378.20191031T120101Z | 15 | 9 | 2 | no |
| AMAR378.20200127T220103Z | 68 | 4 | 2 | no |
| AMAR378.20200204T170103Z | 27 | 5 | 6 | no |
| AMAR378.20200209T010101Z | 9 | 2 | 4 | no |
| AMAR378.20200210T070101Z | 30 | 3 | 4 | no |
| AMAR378.20200316T200103Z | 18 | 14 | 3 | no |
| AMAR378.20200411T040101Z | 21 | 26 | 3 | yes |
| AMAR378.20200506T010101Z | 2 | 38 | 2 | yes |
| AMAR378.20200609T070103Z | 30 | 40 | 2 | yes |
| AMAR378.20200722T180101Z | 38 | 44 | 3 | yes |
| AMAR378.20200811T030101Z | 32 | 41 | 4 | yes |
| AMAR378.20200901T210103Z | 28 | 40 | 3 | yes |

Of 15 HAT files on distinct dates, 7 pass, 8 fail and 0 are short.

One of three deployment 3 files and six of twelve deployment 4 files passed. The latter six are all the sampled HAT dates from 11 April through 1 September 2020. The gate was learned separately in each recording. These detections show repeated peaks at a stable phase within a file. They do not identify the source. The [array geometry check](../../experiments/adeon-onsets/calibration.csv) passed for HAT3 and failed for HAT4. This screen uses no estimated bearings. Instrument operation logs and time alignment to individual peaks are needed to test a sounder explanation.

Use the same [SAON archive](../../SOURCES.md#saon-adeon-onsets) and download procedure with all 15 HAT basenames in `$FLAC`. Run `python3 -I experiments/buoy-second/extra.py "$FLAC"` from the repository root. The script checks file sizes and the [pinned SHA-256 values](../../experiments/adeon-onsets/audio.sha256). We also applied the original scorer and the separate integer-PCM recount to these files. All three calculations agreed on every phase, fixed count and drift count.

## Reproduction of the planned panel

University of New Hampshire and JASCO Applied Sciences (2020), ADEON, NOAA NCEI doi:10.25921/0ysj-0c90 under the NCEI archive terms. The original comparison uses eleven FLACs pinned in experiments/adeon-onsets/audio.sha256. No source material is distributed. Set FLAC to a directory containing the eleven [SAON recordings](../../SOURCES.md#saon-adeon-onsets) in the plan, using their original basenames. Append the path in [the inventory](../../experiments/adeon-onsets/files.csv) to [the NOAA bucket](https://storage.googleapis.com/noaa-passive-bioacoustic/). Both scripts check [the original hashes](../../experiments/adeon-onsets/audio.sha256).

From the repository root use Python 3.14 with NumPy 2.5.5 and SoundFile 0.13.1.

```sh
python3 -I experiments/buoy-second/run.py "$FLAC"
python3 -I experiments/buoy-second/check.py "$FLAC"
```

An integer-PCM pass reproduced all eleven phases, fixed counts and drifting controls. A synthetic boundary pulse also passed the circular-window check. Codex wrote both calculations and checked them on the same inputs. This verifies arithmetic only. All recordings were already examined. No new encounter or change to translation progress.

**Next step.** Retain the screen as a diagnostic. Check HAT instrument logs against individual peak times before attributing or excluding any signal.
