# Two channels agreed 26 times, including one shared error

T-2169 · @alitsvin with Codex · [Plan 94e85a3a2](id-partitiontag-plan.md) · [Code](id_partitiontag.py) · [Support](id-partitiontag-support.csv) · [Decisions](id-partitiontag-decisions.csv) · [Counts](id-partitiontag-results.txt)

**The planned comparison passed, with little support beyond level.**
On 27 overlapping pairs from one stereo tag, both channels reproduced
the same two worksheet rows 25 times without a supplied group size.
Both made the same error on clip 1217. On clip 1309 only channel two
was correct. Repeating the analysis 30 ms earlier produced 20 identical
wrong splits. Agreement between channels provides weak evidence by
itself because they share the same recording.

| Search and input | Both correct | Same wrong | Different wrong | Just one correct | Mean both correct across clusters |
|---|---:|---:|---:|---:|---:|
| 127 spectral |25|1|0|1|94.72%|
| 127 log RMS |23|2|1|1|86.11%|
| 127 earlier |0|20|7|0|0%|
| 35 spectral |26|1|0|0|97.50%|
| 35 log RMS |26|0|1|0|95.83%|
| 35 earlier |0|14|12|1|0%|

There were no ties. The unrestricted spectral lead over level ranged
from 0.37 to 14.81 percentage points after dropping each cluster.
Both-correct counts for clusters 0, 1, 2 and 5 were 9/10, 2/2, 8/9
and 6/6 for spectra versus 10/10, 2/2, 7/9 and 4/6 for level. The
smallest cluster gets the same weight as the largest. With the 4+4
constraint the gain reversed after dropping cluster 5.

## What was measured

Transfer [#2163](https://github.com/DenisSergeevitch/whales2human/pull/2163)
to sw061b on March 2, 2015. The [#914 sequence join](stereo_caller_label.py)
is inferred. A half-second margin places the supplied times on a
common stereo clock. Use positive overlap, the first two and last
two isolated marks per row and one common crop as specified in the
plan. Of 56 complete overlapping pairs, 39 supplied four isolated marks
per row and 29 fit the crop margins. These came from 29 separate
components after connecting overlapping padded crops transitively.
Two clipped, leaving 27. No identical channels, constant or duplicate
cuts were found. Exact-cut checks can miss shifted or partial copies.

At each mark, subtract the mean from 10 ms starting 2 ms before the
timestamp. Apply a Hann taper and unit-normalize the 3–20 kHz FFT
magnitudes. Independently search each channel's unordered partitions
by minimum total squared distance to group means. Reversed-order
direct centroid computation checked the pairwise implementation.
A and B in the CSV refer to groups in time order, with the first mark
always in A. The recordings always supply two rows of four selected
marks even under unrestricted search.

Whole-crop absolute channel correlations ranged from .758 to .992,
median .935. Removing the crop at or above .99 left both correct on
24/26 versus 22/26 for level, with the same shared spectral error.
[#2160](https://github.com/DenisSergeevitch/whales2human/pull/2160)
describes the channel dependence. No separate recordings, caller
identification or independent confirmation of source is available.

## Level and alignment challenges

[Plan c13e394da](id-partitiontag-control-plan.md) · [Code](id_partitiontag_control.py) · [Per clip](id-partitiontag-control.csv) · [Counts](id-partitiontag-control.txt)

All 27 pairs have one wearer credit and one other credit. On 26,
every mark from one row exceeded the other row in RMS on both
channels. The credited wearer was quieter on both channels of clip
1366. Sorting levels into two sets of four restored 26 pairs. Spectra
solved the single pair with overlapping levels. That one case cannot
establish an advantage once the level difference is removed.
Level could have affected the original annotation.

Moving all cuts 1 ms earlier without changing eligibility reduced
unrestricted spectral recovery to 23/27 versus 24/27 for level.
Equal-cluster rates were 89.44% and 88.89%. Three of 26 spectral
agreements now shared an error. Moving 1 ms later gave 25/27 versus
23/27 and one identical spectral error. No shifted trial clipped.
The constrained comparison remained at 26/27 each in both shifts.
The planned primary result depends on timestamp placement.

## Replay

Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), Assayag
et al. [S19A](../SOURCES.md#s19a-retagged-deployment). Use the #914
input layout. The scripts verify 220 files, write the CSVs and print
the summaries. Python 3.11 with NumPy, SciPy and soundfile.

```sh
set -o pipefail
python3 -IB experiments/id_partitiontag.py ../inputs | cmp - experiments/id-partitiontag-results.txt
python3 -IB experiments/id_partitiontag_control.py ../inputs | cmp - experiments/id-partitiontag-control.txt
git diff --exit-code -- 'experiments/id-partitiontag-*.csv'
```
