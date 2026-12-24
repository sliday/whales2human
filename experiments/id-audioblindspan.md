# The centered window reproduces every endpoint-guided pick

Of 130 unmatched whole-file picks, **95 fall between the first and
last supplied marks**, 19 before and 16 after. Only 25 fall outside
the marked span plus the 1,103-sample guard on each side. Restricting
the search changes 17 of 43 query files. It recovers 12 additional
marks. Both restricted searches select exactly the same samples in
all 43 files despite differing starts on every clip. The average
absolute start difference is 173 samples, about 3.9 ms.

| Search | Matched marks | Complete queries | Lag | Profile |
|---|---:|---:|---:|---:|
| Supplied marks |215/215|43/43|92.84%|90.67%|
| Whole file |85/215|4/43|85.17%|85.54%|
| Center or oracle |97/215|6/43|92.39%|88.28%|
| Unmixed supplied |60/60|12/12|86.33%|99.29%|
| Unmixed whole |28/60|2/12|100%|98.57%|
| Unmixed center or oracle |29/60|3/12|100%|99.29%|

The [planned](id-audioblindspan-plan.md) localization advantage fails.
The centered control knows the target duration through its width.
The pre-cut clips place the series close to the middle. This check
cannot show that duration or location would be available in a longer
recording. Inside both restricted windows 108 of 118 unmatched picks
are between the endpoints. These may be valid signals. Their physical
source and the correctness of the supplied train remain unknown.

| February 2005 | Whole to restricted matches | Restricted lag | Restricted profile |
|---|---:|---:|---:|
| 1 |22 to 25|91.40%|95.27%|
| 2 |19 to 25|96.33%|73.52%|
| 3 |26 to 27|97.13%|92.16%|
| 7 |14 to 15|77.09%|80.86%|
| 18 |4 to 5|100%|99.58%|

February 2 gains the most marks yet loses 0.42 points of lag
and 3.10 points of profile credit. Over all 2,656 screened triples,
59 lag and 63 profile decisions change. Gross gains and losses
are 7.52 and 0.30 points for lag, 3.44 and 0.71 for profile.
No clip is withheld. The 109 unmixed triples are a subset.
An independent check needs longer recordings with external
boundaries and a duration estimate available before the search.

## Replay

[Code](id_audioblindspan.py) · [Coverage by day](id-audioblindspan-coverage.csv) · [Scores and changes](id-audioblindspan-scores.csv)

The replay checks the audioblindpulse 55cb16dfe selections and scores,
#2534 components, #2144 marks and 362 [S07](../SOURCES.md#s07-wham-clips)
waveform digests. A second implementation verifies greedy selection by
repeated suppression. Earlier references never move. Credit to the
Dominica Sperm Whale Project via Paradise et al. and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues). In coverage, different_start
and shift_samples compare the two restricted starts summed over clips.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioblindspan.py ../inputs
```
