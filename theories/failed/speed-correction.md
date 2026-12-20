# T01 · One ascent reverses the result

**A single near-surface call accounted for more than the entire improvement from click spacing.**
We forecast the presumed recipient's depth 20 seconds after click five on its tag.
We compared the same 137 openings as in the [paired motion study](paired-motion.md).

## The March 19 example

On 19 March 2015, the tag on sw078c recorded click five at a depth of 1.01 m.
At its speed over the previous two seconds, the wearer would rise 7.43 m in the next 20 seconds.
We measured a rise of 0.08 m. The wearer ended at 0.93 m.

| Forecast for this opening | Final depth | With a surface limit |
| --- | ---: | ---: |
| Continue at the same speed | −6.41 m | 0 m |
| Add a constant correction | −6.36 m | 0 m |
| Add the first two gaps' share | −5.50 m | 0 m |
| Use all four gap proportions | −1.80 m | 0 m |

We found this sequence at rows 1350 and 1501 in the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues).
The tags agreed on the opening. The annotators counted nine clicks on sw078a and ten on sw078c.
We cannot tell which count was correct. We used the first four gaps on sw078c.

## The comparison

We used [S06 pressure](../../SOURCES.md#s06-depth-and-posture) on each tag's own clock.
We used S01 and [S22](../../SOURCES.md#s22-retagged-dominica-codas) for the roles and shared openings.
The [plan](../../experiments/paired-motion-plan.md) records the first result before each follow-up.

We kept the speed projection fixed and fitted a correction on the other three dates.
First we allowed a constant offset. Then we let the offset vary with the fraction before click three.
Finally we used the first three gap fractions. Their sum determines the fourth.
We gave each date equal weight in both the fit and the score.

| Held-out sample | Calls | Speed | Constant | Fraction before click three | All gap proportions |
| --- | ---: | ---: | ---: | ---: | ---: |
| All openings | 137 | 7.469 | 7.647 | 7.702 | **6.101** |
| 29 April 2014 | 20 | 3.417 | 3.601 | **3.101** | 4.214 |
| 19 March 2015 | 6 | 10.191 | 10.036 | 8.901 | **4.518** |
| 31 March 2015 | 64 | 7.718 | 7.514 | **7.251** | 7.698 |
| 1 April 2015 | 47 | 8.552 | 9.436 | 11.555 | **7.974** |
| First call per run | 19 | 10.481 | **10.085** | 12.300 | 12.613 |
| Full matches | 133 | **5.337** | 5.398 | 5.934 | 6.466 |

We report mean squared error in m². Lower is better.
The four proportions reduced error by 20.21% against the constant, with gains on two of four dates.
We required gains on all dates. On the 133 full matches, the same correction raised error by 19.80%.

## The best possible fit on these calls

For this check we let the analyst use the outcomes to fit and score the same sample.
These are lower bounds on error for each linear rule with a fixed speed coefficient of one.
They do not estimate performance on new dates.

| Sample | Constant | First two gaps' share | All proportions | Best gain over the constant |
| --- | ---: | ---: | ---: | ---: |
| All 137 openings | 7.313 | 6.859 | 5.503 | 24.75% |
| First per run | 9.074 | 9.047 | 7.146 | 21.25% |
| Full matches | 5.319 | 5.313 | 5.150 | 3.18% |

On full matches, even the best linear correction missed our 5% target.
On all openings, the best gain ranged from 8.21% to 33.56% after we deleted each date in turn.

## Four partial matches

We removed each partial match in turn and repeated the held-out fits.
We used all gaps for the match check. Two views can share a click count but disagree on a later gap.

| Omitted S01 rows | Click counts | Gain from all proportions over the constant |
| --- | --- | ---: |
| 3419 / 3514 | 5 / 6 | +20.67% |
| 1350 / 1501 | 9 / 10 | −19.22% |
| 2102 / 2388 | 8 / 8 | +19.84% |
| 2103 / 2389 | 8 / 8 | +19.93% |

Before any refit, rows 1350 and 1501 contributed 1.903 m² to a total saving of 1.546 m².
The other 136 openings together cost 0.357 m². The six calls on March 19 each carry 1/24 of the total weight.

## Limit the forecast at the surface

We set negative final depth predictions to zero after each held-out fit.
We kept the measured depths, including two readings of −0.17 m and −0.08 m.
We tested the forecast limit without recalibrating the sensors.
Each rule predicted six negative depths across all openings and five on full matches.

| Sample | Speed | Constant | First two gaps' share | All proportions |
| --- | ---: | ---: | ---: | ---: |
| All openings | **4.748** | 5.034 | 5.311 | 5.086 |
| Full matches | **4.783** | 4.870 | 5.161 | 5.589 |

We chose this check after the first comparison. It explains how a forecast above the surface could inflate the apparent gain.
We cannot infer what the caller meant or whether the other whale heard the call.
On new dates, set the surface limit before scoring. Include examples far enough below the surface for a continued ascent.

[Replay](../../experiments/README.md#paired-motion) · [Code](../../experiments/speed_correction.py)
