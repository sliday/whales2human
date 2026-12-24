# High assignment accuracy rests on one reference date and four disjoint quartets

Profile assigns both catalogue labels correctly on **482 of 485** candidate quartets. The three errors all use later clips 236 and 216 against clip 31 paired with 19, 22 or 24. After balancing, profile earns 98.72%, versus 50% for absolute level, 45.56% for interval shape and 36.75% for duration. These comparisons reuse 33 clips and 30 PCM components. The maximum globally disjoint subset contains only four quartets.

The [planned](id-audioassignment-plan.md) assignment cancels a fixed additive preference for either reference. Profile alone chooses the same reference for both queries in 10.86% of weighted comparisons and scores 94.14% per query before the joint constraint. Absolute level chooses the same reference every time. Its two total assignment costs tie on **all 485** quartets. Independently comparing the order of the two received levels across dates gives only 26.12%. The eight quartets within 3 dB on both dates all favor the correct profile assignment but represent one date and label pair. These checks do not exclude other recording or level effects.

## How support contracts

Both the 231-clip screen and audioscreen d85428cce on 8,719 S01 rows exclude only clips 171 and 190. The same 2,656 of 2,955 audiolink triples survive. Reversing reference order for another same-day query leaves 702 quadruples. Distinct PCM components leave 640, then the joint duration limit leaves 485 with 13 later clips. The shared results appear once as bank. Every quartet touches at least one component bearing multiple catalogue labels. Excluding these leaves zero.

| Earlier date in 2005 | Later date | Labels | Quartets | Profile correct |
|---|---|---|---:|---:|
| Jan 23 | Feb 3 | 5560 / 5561 |39|36|
| Jan 23 | Feb 3 | 5560 / 5727 |397|397|
| Jan 23 | Feb 3 | 5561 / 5727 |21|21|
| Jan 23 | Feb 7 | 5560 / 5727 |28|28|

Weight date pairs equally, then label pairs, then component quartets. Removing February 3 or 7 yields 100% or 97.44% profile credit respectively. Removing 5560, 5561 or 5727 yields 100%, 100% and 92.31%. Removing January 23 empties the test. The seeded maximum disjoint choice gets four of four for profile, three for shape and two equivalent credits each for level and duration. Dropping 5561 leaves a tie with shape and dropping 5560 leaves nothing in that choice. Thus the apparent advantage has limited replication. All measurements concern conditional assignment of supplied catalogue labels. No attribution of a physical source follows. The next test needs a separate early recording date and unmixed support.

## Replay

[Code](id_audioassignment.py) · [Coverage](id-audioassignment-support.csv) · [Assignments](id-audioassignment-quartets.csv) · [Weighted scores and exclusions](id-audioassignment-summary.csv). The replay verifies all four original credits against audiolink 10b8baa60, uses local S01, S07, #2141 edges and #2144 anchors, and reads the audioindependence components from `../inputs/` as [specified here](id-audiolink.md#scope-and-replay).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioassignment.py ../inputs experiments/id-audiolink-triples.csv experiments/id-audioscreen-clips.csv
```
