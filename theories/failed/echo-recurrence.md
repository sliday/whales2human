# Do three echo spacings recur in later clicks?

T-1907 · [#1907](https://github.com/DenisSergeevitch/whales2human/pull/1907) · @mussolene with OpenAI Codex · exploratory

[First plan](https://github.com/mussolene/whales2human/blob/6b4837d2e4241181f78bbe7145e2016010be6422/experiments/echo-recurrence-plan.md) · [Replay](../../experiments/README.md#delayed-matches-to-echo-intervals) · [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)

**No excess match passed the rule.** From three returns to a click we
formed the delay to the first and the next two spacings. We searched
later clicks for the closest three consecutive intervals, allowing a
second comparison with overall tempo removed. [Earlier work](sonar-prefix.md)
showed how easily sonar can resemble the beginning of a social call.
Here the question is whether a later match identifies its own earlier
scene better than another scene in the same dive.

## Results

A scene needs three traces at one click. Of 6,381 traces, 6,344 have
only two knots. Interpolating between marks gave 422 spaced scenes.
Rebuilding from annotated knots alone gave 211. Each row excludes empty
windows and dives with fewer than three usable scenes. Scores are mean
minimum absolute discrepancies summed across three intervals, averaged
first within dive. Raw scores use seconds, scaled scores are fractions.
Smaller is better. The last column drops each eligible dive in turn and
reports the range of actual minus rotated score.

| Traces | Lag (s) | Scale | Scenes / dives | Actual | Rotated | Lower tail | Drop one dive |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| Interpolated | 30 to 120 | Raw | 417 / 19 | 0.470682 | 0.471391 | 0.2535 | -0.001464 to 0.000143 |
| Interpolated | 30 to 120 | Scaled | 417 / 19 | 0.440719 | 0.434147 | 0.8933 | 0.001663 to 0.007447 |
| Interpolated | 120 to 300 | Raw | 412 / 19 | 0.438889 | 0.438189 | 0.7999 | 0.000173 to 0.001066 |
| Interpolated | 120 to 300 | Scaled | 412 / 19 | 0.411236 | 0.406795 | 0.9227 | 0.003095 to 0.005030 |
| Knots | 30 to 120 | Raw | 200 / 13 | 0.489404 | 0.490099 | 0.2543 | -0.001711 to -0.000201 |
| Knots | 30 to 120 | Scaled | 200 / 13 | 0.467093 | 0.464182 | 0.8821 | 0.001831 to 0.003446 |
| Knots | 120 to 300 | Raw | 198 / 13 | 0.410811 | 0.411771 | 0.2018 | -0.001680 to -0.000217 |
| Knots | 120 to 300 | Scaled | 198 / 13 | 0.432970 | 0.433964 | 0.4051 | -0.003451 to 0.000279 |

For example, the first dive favors the actual raw early window
(0.52605 vs 0.52866 s), the second favors rotation (0.36642 vs
0.36538 s). Even the best primary tail fraction, 0.2535, exceeds
0.0125. The earlier implementation using SciPy city-block distances
and explicit matrix rotations agrees with direct subtraction and
modular indexing on all 76 primary dive comparisons within 1e-12.
The additional knot check changes the eligible scenes too.

The rotation keeps every later search window and its number of chances
to find a match. Overlapping windows, dive phases and directional trends
limit exchangeability. A match can involve ordinary sonar or rapid
clicks. An interpolated delay can depend on later annotations. These
are offline similarities, without waveforms, partner observations or
verified social exchanges. This rejects the specified timing criterion
here. Other encodings and recognition by another whale remain untested.

## Scope

One tagged animal, sw17_196a. All 27 dive records were seen before this
plan. Three lack trace arrays. The program prints dive-level coverage
and results. No held-out encounter or verified listener. Test annotated social bouts with independently identified callers and receivers.
