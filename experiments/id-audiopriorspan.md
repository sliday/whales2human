# The historical width loses marks despite a centered crop

The [planned replacement](id-audiopriorspan-plan.md) falls short.
Centering the prior median window on each file improves the two
acoustic scores over a uniform start of the same width, yet recovers
only 81 of 215 marks. Whole-file search recovers 85. The oracle
recovers 97. No test-day duration enters the historical median.

| Screened queries | Both endpoints inside | Marks | Complete | Lag | Profile |
|---|---:|---:|---:|---:|---:|
| Whole file |43|85|4|85.17%|85.54%|
| Marked span + guard |43|97|6|92.39%|88.28%|
| Historical width centered |14|81|4|87.05%|88.07%|
| Historical width random |1.29|74.20|0.42|82.37%|84.45%|

Across 43 queries and 2,656 frozen triples, historical width fits
only 14 complete target spans at the center. Scores can remain
high despite losing endpoints. Without February 7 in any trial
role, median-window lag credit falls to 89.54% versus 91.36% for
whole-file search. Results retain all queries. The random placement
averages include 0.0042 expected refusals with zero credit.

| February 2005 | Earlier clips | Width in samples | Matches | Lag | Profile |
|---|---:|---:|---:|---:|---:|
| 1 |40|48,715|19/45|71.54%|94.81%|
| 2 |63|50,395|22/45|90.43%|73.50%|
| 3 |74|50,642|20/95|96.21%|91.59%|
| 7 |101|52,058|15/25|77.09%|80.86%|
| 18 |114|51,601|5/5|100%|99.58%|

The 12 unmixed queries have 109 trials. Historical centering recovers
22/60 marks against 28 whole, 29 oracle and 20.76 random. Lag and
profile score 90.00% and 99.29% centered, versus 100% and 98.57%
whole, 100% and 99.29% oracle, 84.90% and 96.01% random.

## What the crop provides

All 43 WAV lengths equal the S01 duration plus one second within
one sample. The marked midpoint lies on average 173 samples
(3.9 ms) from the file center. Moving only the window position
while preserving each width reduces expected endpoint coverage
from 14/43 to 1.29/43. This isolates position sensitivity within
these pre-cut files. Even the random control is confined to a file
selected around a coda. The method still receives the rhythm class,
five-click count and a nearby crop. Transfer to continuous audio
requires testing event localization in uncut recordings including
intervals without a target. No source attribution follows.

## Replay

[Code](id_audiopriorspan.py) · [Clip diagnostics](id-audiopriorspan-clips.csv) · [Scores, coverage and omissions](id-audiopriorspan-summary.csv)

The program partitions all 1,923,508 valid starts into intervals
with fixed greedy selections and checks each interval's endpoints
by direct search. Counts average uniformly within file. Drop_day
omits the query date and drop_any omits the date in any trial role,
keeping the original historical widths. Inputs include #2141,
#2144, audioscreen d85428cce and audioblindpulse 55cb16dfe, reusing
Dominica Sperm Whale Project materials via Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) and Paradise et al.
[S07](../SOURCES.md#s07-wham-clips).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopriorspan.py ../inputs
```
