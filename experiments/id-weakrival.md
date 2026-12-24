# The selected lag outscored a competing track's lag in 18 of 23 cases

Local [plan](id-weakrival-plan.md) · [Code](id_weakrival.py) · [Support](id-weakrival-support.csv) · [Attrition](id-weakrival-summary.csv) · [Comparisons](id-weakrival-contrasts.csv) · [Dates](id-weakrival-dates.csv)

The mean absolute correlation on channels 1, 3 and 4 was 0.325
at the original lag and 0.126 at a competing track's lag.
The difference remained positive after removing each date.
**Only three files contributed the 23 eligible comparisons.**
No other B track cleared the same early match rule for the
original A track. Each competitor used an early link from a
different A track to a different B track in the same block.
This tests timing specificity against another active track's
delay, without resolving competing early fits for one track.

## Matched reference support

Keep [weakarray](id-weakarray.md) timings. Rebuild all early
links including tracks without later marks. Require four unique
early pairs per link and separate prediction centers by more
than 30 ms. The nearest eligible rival among ungrouped cases
was 32 ms away. Use the same A waveform under both predictions.
Each link supplies its own [weakassign](id-weakassign.md)
early channel offsets. Search only on channel 2.

| Transfer cases | Start | Distinct disjoint rival | Comparable B track state | Equal channel 2 peak count |
|---|---:|---:|---:|---:|
| Ungrouped |89|45|40|23|
| Chosen-track positives |694|333|7|6|
| No nearby peak |7|2|2|0|

For ungrouped cases neither prediction may have any nearby
SW track mark. For positives both predictions need marks on
their respective tracks. No clock-screen cases qualified.

## Held-channel comparison

| Date | Queries | Blocks | Chosen | Rival | Wins |
|---|---:|---:|---:|---:|---:|
| Oct 30 |7|4|0.253|0.120|5|
| Oct 31 |7|5|0.401|0.165|4|
| Nov 5 |9|5|0.321|0.094|9|

Average within block, then equally by file and date. The
ungrouped difference was +0.199 (+0.213 pooled), +0.180 to
+0.232 after date omissions. The [11.02,13) time guard retained
ten cases, seven wins and +0.212. All six positive controls
favored the selected lag (+0.416). Only one guarded positive
remained. Rival peaks may differ in strength. Early track
construction used all channels and later samples. Repeated
tracks and recordings preclude independent identity claims.

## Replay

Use the [weakarray](id-weakarray.md) environment, #1600 audio
and #1622 peak tables. Credit University of New Hampshire and
JASCO [ADEON recordings](https://doi.org/10.25921/0ysj-0c90)
and Martin and Miksis-Olds [hourly detections](https://doi.org/10.6084/m9.figshare.16595684.v2).
Run `python3 -IB experiments/id_weakrival.py ../inputs` after
weakarray, optionally specifying its support CSV as a second
argument. The 28 targets shared with weakassign had identical
held-channel means. All tables matched on repeat.
