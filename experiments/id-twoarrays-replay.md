# T-1600 replay

Use the [University of New Hampshire and JASCO ADEON archive at NOAA](https://doi.org/10.25921/0ysj-0c90).
Credit [Martin and Miksis-Olds](https://doi.org/10.6084/m9.figshare.16595684.v2)
for hourly detections, #1152 for the [hour ledger](adeon-onsets/hours.csv)
and #1060 for [the listener](adeon_listener.py). The manifest contains
only filenames, timing metadata and hashes. No audio is redistributed.

## Recording selection

Search BLE deployments 3 and 4 during their archive overlap in late
2019. For each non-flagged BLE hour in the ledger, include the listed
first file and next two from that deployment. Inspect each candidate
intersection with the other deployment using UTC filename times and
FLAC STREAMINFO sample counts. Use the union across deployments, deduplicate
pairs and require 150 seconds in common. A full header scan independently
found 22 overlapping pairs inside registered hours. Two at 11:06 and
11:46 UTC on October 31 belonged only to a flagged hour and were excluded.
The 20 retained pairs span six dates, with 150 seconds scored in each.
Six pairs fall within listed hours on both units. Presence at the hour
level cannot locate a specific animal or certify a click source.

[Manifest](id-twoarrays.csv) offset is AMAR384 start minus AMAR705 start
in nominal UTC seconds. Subtract it from AMAR705 elapsed times. The
first common instant is the AMAR384 file start for all pairs. Neither
this subtraction nor the subsequent lag search synchronizes hardware.
A measured lag can combine clock error, propagation and detector timing.

## Commands

From the repository root with curl, Python 3.11, NumPy 2.3.5,
SciPy 1.17.1 and SoundFile 0.13.1. Use empty audio and output folders.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_twoarrays_checks.py
python3 -IB experiments/id_twoarrays_fetch.py ../inputs/dual-audio
python3 -IB experiments/id_twoarrays_extract.py ../inputs/dual-audio ../inputs/twoarrays
python3 -IB experiments/id_twoarrays.py ../inputs/twoarrays
python3 -IB experiments/id_twoarrays.py ../inputs/twoarrays --guard
```

Default fetch checks SHA-256. To regenerate the screen from the public
bucket listing and check byte counts and provider MD5 metadata, append
`--screen` to the fetch command. Compare the resulting
`../inputs/dual-audio/pairs.csv` with the manifest. The extraction can
run separately with `first` and `second` appended to the extraction
command. Require both calibrations to pass before scoring. Each array
uses its own channels and full files. No geometry, arrival times,
species estimates or track boundaries pass from one to the other.
The grouping and bandpass filter use later audio in each file.

## Output

Each date and cyclic shift lists active track-window counts on both
recorders, eligible AMAR384 histories, selected links, repeat selections
of the same AMAR705 track within a window, all eligible test anchors,
anchors from linked histories, hits and matches on another track at
the chosen lag. One anchor can hit both selected and alternative tracks.
The selected and alternative counts do not measure verified identities.
For each shift the full link search runs again. The shifts are related
comparators and are not independent replicates. Omission rows show
equal-date hit rates across all eligible test anchors for aligned and
mean shifted windows, followed by their difference.

The separate header audit found a maximum duration of 538.996 s
across 2889 BLE files, supporting the 540 s candidate prefilter.
For the aligned specificity diagnostics, repeat both scoring commands
using id_twoarrays_specificity.py. Collision exclusion removes all
links to a multiply selected track in that window. Adjacent changes
use identical track indices on each side in two successive windows
of the same file pair.

## Later timing audit

Run the following on the same extracted times for the six diagnostic
pairs. Output gives date, anchors, winning lag in ms, hit count and
best count in the original range.

```sh
python3 -IB experiments/id_twoarrays_clock.py ../inputs/twoarrays
```

Append `--transfer` to each original, guard and specificity command
to omit the six screening pairs and shift the 705 time axis. A file
offset of 380 s becomes 329 s. The local search is still ±2 s.
The analysis starts at the same AMAR384 time and uses a different
part of the AMAR705 file.

## Automatic-only screen and replay

Download the original hourly ZIP from [Figshare](https://ndownloader.figshare.com/files/30718901)
as ../inputs/hourly.zip. Verify the 58 eligible pairs and first and
last selection using the pinned ZIP and worksheet hashes, the public
object listing and small FLAC header reads. The two extra manifest
line fields count the header as line one. No recalibration is used.

```sh
python3 -IB experiments/id_twoarrays_hours.py ../inputs/hourly.zip
python3 -IB experiments/id_twoarrays_fetch.py ../inputs/dual-extra --extra
python3 -IB experiments/id_twoarrays_extract.py ../inputs/dual-extra ../inputs/twoarrays-extra --extra
for mode in '' --transfer; do
  for guard in '' --guard; do
    python3 -IB experiments/id_twoarrays.py ../inputs/twoarrays-extra --extra $mode $guard
    python3 -IB experiments/id_twoarrays_specificity.py ../inputs/twoarrays-extra --extra $mode $guard
  done
done
```

With --extra all twelve pairs are scored in both modes. None supplied
the coarse timing correction.

## Timing audit without recordings

[Main marks](id-twoarrays-main-marks.tsv) · [Automatic-only marks](id-twoarrays-extra-marks.tsv) · [Exporter and reader](id_twoarrays_marks.py)

These tables contain detector outputs only from the [ADEON recordings](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
credited above. The main panel contains 74,353 marks in 40 files.
The extra panel contains 9,073 marks in 24 files, five empty.
Each row gives a recording, file-local track and comma-separated
integer sample increments since the preceding mark on that track,
starting at sample zero. Sum cumulatively and divide by 16,000 for
elapsed seconds before any clock correction. Dashes mark empty files.
No waveforms or verified individual IDs are included.

With a new output directory, run the following. Substitute the rebuilt
folders in the other scoring commands to check guards, clock search
and specificity. This verifies scoring conditional on extracted
tracks. Confirming the extraction still requires the source audio.

```sh
python3 -IB experiments/id_twoarrays_marks.py read ../audit1600
python3 -IB experiments/id_twoarrays.py ../audit1600/twoarrays --transfer
python3 -IB experiments/id_twoarrays.py ../audit1600/twoarrays-extra --extra --transfer
```

To regenerate the two tables from both audio extractions, run
`python3 -IB experiments/id_twoarrays_marks.py export ../inputs`.
Export checks exact equality of every restored time and label with
the extraction caches. All eight nominal and corrected score runs
with and without the guard reproduced their committed output blocks.
