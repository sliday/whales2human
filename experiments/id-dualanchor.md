# No stable winner for timing a pulse on two recorders

[Plan](id-dualanchor-plan.md) · [Results and omissions](id-dualanchor-results.txt)
· [Early links](id-dualanchor-links.csv) · [Sample indices](id-dualanchor-intervals.csv)

On two BLE bottom landers the absolute maximum moved 692 of 802
distinct receiver marks from their envelope anchor. Across 296 matched
intervals the envelope gave smaller disagreement 133 times, tied 67
and lost 96. **The planned robustness criterion failed.** The envelope
advantage in mean interval agreement was 22.94 µs, smaller than the
62.5 µs sampling period. Comparing relative interval patterns favored
the absolute maximum. Neither observation establishes arrival accuracy.

## Transfer panel

The [#1600 archive](id-twoarrays-replay.md) includes two recorders
with separate clocks. We reused its coarse 51 s correction and selected
tracks and lags on early automatic marks only. Among 530 later adjacent
intervals on previously linked tracks, 296 had unique partners at both
ends, adjacent on the second track, versus five when predicting 0.5 s
later. Matches span 71 track links in 56 blocks on 11 of 14 file pairs.
Automatic full-file clustering can use later data. Conditioning on these
matches may favor the original marks.

Mean absolute interval disagreement in µs, weighting equally within
each level from link to block to file to day. Channel numbers start at 1.

| 2019 date | Intervals | Original | Envelope | Absolute |
|---|---:|---:|---:|---:|
| Oct 28 | 3 | 5921.88 | 6093.75 | 6031.25 |
| Oct 29 | 9 | 340.28 | 414.93 | 342.01 |
| Oct 30 | 60 | 469.26 | 440.14 | 502.61 |
| Oct 31 | 104 | 1112.31 | 1086.77 | 1138.18 |
| Nov 2 | 51 | 1617.56 | 1621.52 | 1704.43 |
| Nov 5 | 69 | 1375.14 | 1386.46 | 1462.69 |
| Equal dates | 296 | 1806.07 | 1840.59 | 1863.53 |

Removing any one date left a 10.94–42.11 µs advantage for the envelope.
It also persisted under both illustrative clock stresses (+100 and
−100 ppm, 25.74 and 18.05 µs), centering the absolute search on original
marks (17.94 µs), and channel 3 (122.96 µs). Two checks reversed it.

- Tightening the original coincidence gate to 5 ms gave 972.05 versus
  945.21 µs over 247 intervals. Dropping Oct 28 reversed this again.
- For 191 adjacent interval pairs on five dates, compare the first
  interval divided by the sum of both across receivers. This removes
  constant time scaling. Mean absolute difference in millionths was
  1647.18 versus 1595.84. The direction held after each date omission.
  Oct 28 had no usable pairs. Both the endpoint and coverage differ.

Separately the six clock-screen files contributed 46/67 intervals on
three days versus three shifted. Envelope and absolute losses were
1585.37 and 1626.49 µs on channel 2, 1562.20 and 1458.53 on channel 3.
Shared endpoints, propagation, movement, multipath and mistaken links
can drive disagreement. These automatic sequences cannot establish a
shared coda, species, emitter or human marking precision.

## Replay

Credit University of New Hampshire and JASCO ADEON
[recordings](https://doi.org/10.25921/0ysj-0c90), Martin and Miksis-Olds
[hourly detections](https://doi.org/10.6084/m9.figshare.16595684.v2),
the #1060 listener and #1600 manifest and marks. Follow the
[existing audio instructions](id-twoarrays-replay.md) for the 40 main
files under ../inputs/dual-audio. Use Python with NumPy, SciPy and
soundfile. The first command needs a fresh output directory.

```sh
python3 -IB experiments/id_twoarrays_marks.py read ../audit2214
python3 -IB experiments/id_dualanchor.py ../inputs/dual-audio ../audit2214/twoarrays > experiments/id-dualanchor-results.txt
```

Both CSVs and result text reproduced byte-for-byte from restored
timing tables versus original caches. In the interval table stamp
identifies the first file in the manifest. Positions are zero-based
within later A and full B track slices in a block. Sample indices use
each original file's own clock. Each endpoint contributes original,
envelope, absolute and symmetric-search samples. The links table counts
all eligible intervals including misses. File, block and link counts
in the text include only groups with at least one matched interval.
