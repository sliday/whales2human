# The previous pulse gives away which click came second

T02 · [#2181](https://github.com/DenisSergeevitch/whales2human/pull/2181) · @ormeilu · 23 December 2026 · exploratory measurement
· [Frozen plan](../../experiments/before-pulse-plan.md) · [Replay](../../experiments/README.md#before-pulse)

**Recent sound beat the older control in all 17 Remote groups.** Given two windows ending
20 ms before the first and second marks of a coda, we picked the one
with the smaller peak as preceding the first. Mean credit per group was
.793 against .530 half a second earlier. On the subset where we could
remove the first pulse from the second window, credit fell from .830 to
.497. This gives a concrete reason why sound around a click can reveal
its position in a series.

This is the third test after [#2170](https://github.com/DenisSergeevitch/whales2human/pull/2170)
and [#2178](https://github.com/DenisSergeevitch/whales2human/pull/2178).
The first lacked enough direct contrasts. The second failed to show a
consistent advantage for a recent gap in annotations. Here the two anchors
were supplied. We scored the waveform with no use of the interval or the
order as predictors. This task is easier than detecting an opening in a
continuous stream. In particular, the first pulse can occur in the history
of the second. The comparison says nothing about a second whale answering.

## What was audible on the recording?

In each window measure the largest absolute difference between consecutive
samples of the channel mean. Recent windows span 500 to 20 ms before
the mark. Older windows span 1,000 to 520 ms before it. Give one point
for the correct order, half for a tie, zero for the reverse. All rows
with two valid marks and a full second of history qualified. Overlapping
windows can share their largest peak, giving exact ties.

| Previously used recordings | All rows | Lost at edge | Recent wins / ties / losses | Recent | Older wins / ties / losses | Older |
| --- | ---: | ---: | --- | ---: | --- | ---: |
| Remote, pooled | 1,184 | 7 | 836 / 223 / 118 | .805 | 372 / 469 / 336 | .515 |
| May 20 | 259 | 0 | 222 / 17 / 20 | .890 | 102 / 67 / 90 | .523 |
| May 23 | 140 | 2 | 129 / 2 / 7 | .942 | 51 / 44 / 43 | .529 |

The primary comparison weights Remote groups equally. It clears the
planned .60 score and .08 advantage, with 1,177 rows in 17 groups against
the minimum 100 in eight. Dropping each group leaves credit .780–.802
and advantage .248–.279. The first file number names each block. Within
a year, numbers at most five apart are chained, including suffixes.
Dates are incompletely documented. Blocks need not be independent.

| Remote block | Pairs | Recent | Older |
| --- | ---: | ---: | ---: |
| CETI22-027 | 91 | 0.802 | 0.533 |
| CETI23-037 | 124 | 0.839 | 0.524 |
| CETI23-070 | 7 | 0.857 | 0.357 |
| CETI23-086 | 6 | 0.917 | 0.417 |
| CETI23-093 | 16 | 0.688 | 0.438 |
| CETI23-104 | 34 | 0.779 | 0.603 |
| CETI23-116 | 7 | 1.000 | 0.571 |
| CETI23-131 | 7 | 0.643 | 0.571 |
| CETI23-157 | 18 | 0.750 | 0.500 |
| CETI23-163 | 43 | 0.709 | 0.547 |
| CETI23-181 | 19 | 0.711 | 0.579 |
| CETI23-190 | 24 | 0.812 | 0.542 |
| CETI23-203 | 173 | 0.829 | 0.526 |
| CETI23-213 | 32 | 0.844 | 0.484 |
| CETI23-221 | 534 | 0.803 | 0.483 |
| CETI23-232 | 10 | 0.650 | 0.500 |
| CETI23-239 | 32 | 0.844 | 0.828 |

The 2022 file gave .802 vs .533. The 2023 files pooled gave .805 vs
.514. Leaving out each May file retains a lead of .342–.385 on May 20
and .375–.438 on May 23. Removing both disputed sw140a clips 15 and 16
gives .900 vs .498. Omitting possible clipping in the four windows
retains 1,174, 162 and 63 pairs, scoring .805, .904 and .929 respectively.
These checks describe sensitivity to the sample.

## Which sound made the difference?

Skip every adjacent difference touching the 30 ms around the known
first mark (10 ms before through 20 ms after) in the history of the
second. This diagnostic uses the answer. For the location control, the
original code shifted the same offsets to the midpoint m of the two marks,
rounded to the nearest sample. It removed [m−10 ms, m+20 ms). Compare
only rows supporting both cuts, with no new difference across the gap.

| Subset | Rows | Uncut | First pulse removed | Midpoint removed |
| --- | ---: | ---: | ---: | ---: |
| Remote | 988 | .830 | .497 | .827 |
| May 20 | 229 | .897 | .699 | .893 |
| May 23 | 103 | .966 | .748 | .966 |

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2181#pullrequestreview-6482143863)
flagged the word “centered” in the frozen plan. A literal symmetric
control removes [m−15 ms, m+15 ms). We reran that reading after review,
keeping the first cut fixed. Requiring both cuts to fit admits 20 more
Remote rows and one more May 20 row. Scores below use the new eligible
sets for all three columns.

| Symmetric control | Rows | Uncut | First pulse removed | Midpoint removed |
| --- | ---: | ---: | ---: | ---: |
| Remote | 1,008 | .828 | .498 | .825 |
| May 20 | 230 | .896 | .698 | .889 |
| May 23 | 103 | .966 | .748 | .966 |

With the original offsets in Remote the first cut left 335 wins, 312 ties and 341 losses. Moving
the cut to the midpoint left 755 wins. The residual on tags might include
a longer tail or other nearby clicks. The cut also removes any overlapping
pulse from another source. It cannot prove the identity of the peak.

When the first mark lay outside the second window, Remote gave .583
vs .548 on 42 rows. On May 20 it gave .727 vs .864 on 11 and on May 23
.750 vs .778 on 18. The general ordering rule has little support there.

Examples from the first sheet of CETI22-027, counting from one. The
integer checker sums both PCM channels. The scorer averages them, so
the peaks in sample units are half as large and the ranks agree.
Row 1 gives 1,238 and 1,783 by sum (619 and 891.5 by mean), correctly
ordering the clicks. Row 3 reverses them at 541 and 497 by sum
(270.5 and 248.5 by mean). Row 7 scores
one point before deletion, zero after cutting the first pulse and one
after the midpoint cut.

## What a detector still needs

Use the 33 [S62R](../../SOURCES.md#s62r-remote-codas) recordings and Haifa
worksheets from Project CETI and DSWP, and the 17 [S04](../../SOURCES.md#s04-may-recordings)
clips from Gubnitsky et al., DSWP and CETI. These Remote files were absent
from the two parent tests but already used elsewhere in the project.
The May dates informed the question. No data were held in reserve.

A separate integer PCM implementation reproduced every outcome and
deletion on 1,574 eligible pairs. [#1483](../failed/coda-1483.md) asked
whether reverberation improves on level in selected pairs. Here the
predictor stops before each target pulse and can still see an earlier one.
Missing clicks, uncertain marks, echoes and variable source level remain.
A single unpaired mark is the next test. Can its history identify an
opening among ongoing clicks on a clock that never uses the next mark?
