# T01 · A better depth gap can hide a worse recipient forecast

**We found a 17.4% increase in mean squared error for the vertical gap after we added click spacing, from 4.569 to 5.364 m².**
We retire this update on the 137 shared openings. In 25 of the 63 individual improvements, we predicted the possible recipient's depth less accurately.

On 31 March 2015, the tag on sw090a recorded a final depth of 68.131 m.
Our first forecast missed by 0.007 m. With the spacing cue it missed by 0.299 m.
Yet the second forecast reduced the error in the gap from 2.002 to 1.696 m.
It partly offset a 2.00 m error in our forecast for the other whale.
See [S01](../../SOURCES.md#s01-dominica-dialogues) rows 2184 and 2472, with the header as row one.

## What we predicted

We used the [same four pairs](paired-motion.md) and knew the earlier depth results before we [set this test](../../experiments/vertical-gap-plan.md).
[S01](../../SOURCES.md#s01-dominica-dialogues) and [S22](../../SOURCES.md#s22-retagged-dominica-codas) credited A with the call.
At click five on B's tag, we predicted the absolute difference in depth 20 seconds later.
We used the [fixed clock offsets](../../experiments/paired-motion-plan.md#one-observation-per-shared-opening) to locate that instant on both [S06](../../SOURCES.md#s06-depth-and-posture) records.
Of 333 candidate pairs in S01, we excluded 51 with two wearer labels and 116 with two nonwearer labels.
We excluded 26 with competing marks and three with conflicting assignments. All 137 remaining openings had coverage.

We projected each whale's last two seconds of vertical speed forward.
We fitted corrections on the other three dates from both movement histories, recent activity and opening duration.
At each stage we limited predicted depths to zero or deeper. We kept the measured depths.
To update B alone, we added the first two gaps' share of the first four to B's correction and kept A's forecast fixed.
We also tested adding this share to A's correction alone.

## Errors in the absolute gap

We averaged squared errors within dates. Lower values are better. The last row gives each date equal weight.

| Date | Openings | No motion | Speed | History | Update B | Update A |
|---|---:|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 20 | 0.513 | 3.220 | 9.496 | 9.344 | 9.740 |
| 19 Mar 2015 | 6 | 4.391 | 0.909 | 1.750 | 4.740 | 0.747 |
| 31 Mar 2015 | 64 | 1.958 | 5.385 | 5.825 | 6.186 | 5.636 |
| 1 Apr 2015 | 47 | 0.604 | 2.250 | 1.204 | 1.187 | 1.196 |
| **Mean, m²** | **137** | **1.866** | **2.941** | **4.569** | **5.364** | **4.330** |

Updating B improved 63 gaps, worsened 72 and tied twice.
The error for B's own depth rose from 7.840 to 9.353 m².
Updating A alone reduced gap error but raised A's depth error from 5.957 to 6.153 m².
We checked the 25 conflicting improvements after scoring.

We replaced each projected endpoint in turn with its observed depth.
We averaged the reductions in the gap across both replacement orders to allow for depth crossings.
The two contributions sum to the projected gap minus the observed gap.

- **Largest benefit.** On rows 3451 and 3545, projected speed gave a 2.570 m gap. We measured 0.479 m.
  A accounted for 0.312 m of the difference and B for 1.780 m.
  The spacing update reduced the forecast from 2.772 to 1.934 m.
- **Largest cost.** On rows 1350 and 1501, both speed projections reached the surface.
  We measured a 1.238 m gap. A accounted for the entire excess under this split.
  The spacing update increased the forecast from 3.630 to 6.014 m.
  The tags disagreed on the [click count](speed-correction.md#four-partial-matches).

## How much depended on the sample?

We required a 5% reduction against history.
Among 133 full matches, the error fell by 0.16%, from 4.113 to 4.107 m².
With the first opening in each of 19 runs, it rose from 5.944 to 6.239 m².
Omitting each date in table order and refitting gave savings of −1.628, −1.273, −0.401 and +0.017 m².
Only removing [1 April](https://github.com/DenisSergeevitch/whales2human/pull/488), with its disputed clock, gave a positive saving.
Rotating the cue within date and caller direction matched or beat the gain in 910 of 999 trials (corrected fraction .911).

[#49](https://github.com/DenisSergeevitch/whales2human/pull/49) found a five-second example where the possible caller supplied most of the actual decrease.
Our split compares the observation with projected speed over 20 seconds.
[#112](https://github.com/DenisSergeevitch/whales2human/pull/112) and [#798](https://github.com/DenisSergeevitch/whales2human/pull/798) tested movement toward a caller's depth.
The absolute gap cannot identify the mover. It cannot establish horizontal approach or hearing.
On new pairs, measure both locations independently and score each animal's movement before interpreting a change in separation.

An independent calculation with decimal times, direct medians and augmented least squares reproduced the 137 rows and rotation count.
The two calculations use the same recordings. [Code](../../experiments/vertical_gap.py) · [Plan and command](../../experiments/vertical-gap-plan.md) · [T01](../current/dive-intention.md)
