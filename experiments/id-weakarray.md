# A missing track mark often had an ungrouped peak and excess waveform similarity

Local [plan](id-weakarray-plan.md) · [Code](id_weakarray.py) · [Timing](id-weakarray-support.csv) · [Paired contrasts](id-weakarray-contrasts.csv) · [Days and omissions](id-weakarray-summary.csv)

On the 14 transfer recording pairs of [#1600](id-twoarrays.md),
694 of 810 later AMAR384 marks matched the early-selected AMAR705
track within 10 ms. Exclude another 20 matching only other tracks.
Of the 96 without a nearby mark on **any** automatic SW track,
89 already had an ungrouped channel 2 peak from #1622. The
positive waveform result mainly concerns gaps in track coverage.
It does not establish recovery below an amplitude threshold.

## Fixed timing search

Freeze the 51-second coarse correction and each early [2,7)
track and lag. Use channel 2 at 16 kHz on both arrays. The median
absolute residual on the 694 matched controls was 63 samples
(3.94 ms), with 90th percentile 82 (5.13 ms). Use the same
±160-sample gate for the correlation search. For each filtered
10 ms A cut maximize absolute Pearson correlation against B
over 321 positions. Compare ±250 and ±500 ms shifted searches
under the same missing-mark rule, or all four shifts for positives.
Average shifts per query, then queries within block, blocks within
file, files within date and dates equally.

| Transfer [8,13) | Marks | Files | Dates | Target | Shifted | Difference | Query-weighted difference |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chosen track match |694|11|6|0.590|0.370|+0.220|+0.284|
| No SW track mark |96|10|5|0.548|0.353|+0.195|+0.156|
| Also no channel 2 peak |7|4|3|0.547|0.334|+0.213|+0.127|

The last row is a subset with stricter control eligibility.
Omitting October 30 removes a single high-contrast observation
and reduces its mean excess to 0.033. November 2 alone had
negative excess on this subset. The primary 96-mark comparison
remained positive after each date omission (0.179–0.214).
October 29 had only positive controls.

The early lag search can inspect some B times used in the test.
In [11.02,13) the positive excess persisted for 255 confirmed
timing matches (+0.220) and 37 missing track marks (+0.168,
0.145–0.191 across omissions). Only two had no ungrouped peak
(+0.005). The six separate clock-screen files contributed
112 positives (+0.175) and 20 missing (+0.114) on three dates.
Full-file tracking, repeated candidate tracks, selection of
positive controls by timing and propagation all limit inference.
No physical synchronization, caller or species is established.

## Replay

Credit University of New Hampshire and JASCO
[ADEON recordings](https://doi.org/10.25921/0ysj-0c90),
Martin and Miksis-Olds [hourly detections](https://doi.org/10.6084/m9.figshare.16595684.v2),
#1152, #1060 and [#1600 replay](id-twoarrays-replay.md). Use
the manifest FLACs in dual-audio and the bundled main timing
table. Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile
0.13.1. To generate #1622 channel 2 peak caches if missing,
then run the comparison from the repository root:

```bash
python3 -IB experiments/id_peakquality_data.py experiments experiments ../inputs second
python3 -IB experiments/id_weakarray.py ../inputs
git diff --exit-code -- experiments/id-weakarray-*.csv
```

All FLAC hashes and channel counts are checked. Direct window
correlations agreed with rolling moments within 1e-8. Recounting
from the original twoarrays NPZ track times confirmed all sample
classifications independently of the bundled time table.

## Does the alignment persist on other channels?

[Channel checks](id-weakassign.md) hold the channel 2 alignment
fixed after early offset corrections. On 83 ungrouped cases with
a comparable shifted peak, channels 1, 3 and 4 averaged 0.355
versus 0.134 for controls. Only 43 of 83 aligned within 1 ms of
a peak. This limits attribution to the nearby detection.

## Selection and overlapping events

[Count and level matching](id-weaklevel.md) kept 23 of 83 cases.
On the same subset, excess held-channel similarity changed from
0.156 to 0.151. A [competing lag](id-weakrival.md) supplied a
different test on 23 cases from three dates. The chosen lag won
18 times, but the rival belonged to another first-array track.
[Excluding overlapping windows](id-weakambiguity.md) left 71 of
83 cases and an excess of 0.224. Repeated tracks and files still
limit independence.
