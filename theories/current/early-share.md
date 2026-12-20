# T02 · Can the other voice predict a small change in click spacing?

**We got a better forecast by repeating the wearer's last opening.**
The other voice reduced the movement model's error by 2.76%. We required 5%.
Even the best weight for this update, chosen with the answers visible, saved 3.05%.
The result remains inconclusive under the [plan](../../experiments/early-share-plan.md) at `c7150c9`.

## The forecast

At click one of a return, we predict how much of the opening will pass before click three.
For a 300 ms opening, click three at 180 ms gives a fraction of .60.
We know when the wearer started. We do not yet know the spacing of its next four clicks.

We used the [same steady returns](../failed/steady-beat.md) with an intervening call A.
P and Q are the wearer's previous calls. R is its return.
We used [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for times and labels
and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) for pressure and pitch.
We fitted two regressions on other dates using prior movement, call history, durations and pace.
One predicts the change from Q to R. The other predicts A's fraction.
If A exceeds its prediction by ten percentage points, we raise the forecast for R by one point.

## Held-out errors

We averaged squared errors within dates and gave each date equal weight. Lower is better.
The development sample covers 29 recordings. The later check covers nine.
We excluded row 3330 because its cue came after the 106a release cutoff.
We excluded row 3714 for the [133a clock disagreement](../failed/fast-departure.md).
The original selection lacked five usable clicks in five steady development returns and zero later returns.
We did not treat missing calls as silence.

| Sample | Returns | Dates | Repeat Q | Mean of P and Q | History and motion | Add A's unexpected fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 89 | 7 | **.00040917** | .00047400 | .00046891 | .00045598 |
| Later | 23 | 4 | .00226056 | **.00183681** | .00234713 | .00233594 |

| Tag | Returns | History and motion | Add A | Saving |
| --- | ---: | ---: | ---: | ---: |
| 106a | 2 | .00123205 | .00100122 | +.00023083 |
| 114b | 6 | .00006198 | .00009344 | −.00003146 |
| 119b | 2 | .00000288 | .00002069 | −.00001781 |
| 061b | 32 | .00105256 | .00111464 | −.00006208 |
| 078a | 5 | .00041209 | .00046123 | −.00004914 |
| 085a | 32 | .00020966 | .00018431 | +.00002534 |
| 090a | 10 | .00031114 | .00031631 | −.00000518 |
| 091a | 10 | .00054830 | .00068615 | −.00013785 |
| 097a | 3 | .00080112 | .00097165 | −.00017053 |
| 100b | 7 | .00737473 | .00704153 | +.00033320 |
| 134a | 3 | .00066437 | .00064443 | +.00001994 |

We gained on two of seven development dates. The largest gain came from a date with two returns.
After we omitted each date from the score, the saving ranged from −.00002339 to +.00002543.
Of 128 whole-date sign reversals, 60 matched or exceeded our gain.
When we removed 061b before the fits, the update raised error by 23.35%.
On those 57 returns, any positive weight increased mean error.

We trained on all seven development dates for the later check. The gain was 0.48%.
Of 16 sign reversals, seven matched or exceeded it. We required 30 forecasts across five dates.

## Could another call substitute for A?

We substituted the fraction from other A calls of similar duration in the same recording.
We excluded calls from overlapping triples. We kept the original inputs and predictions for A.
We used the mean error across alternatives per target. Some alternatives occurred after R.

| Sample | Targets with alternatives | No alternative | Dates with alternatives | Actual A | Substitute |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 58 | 31 | 5 | .00030463 | .00029663 |
| Later | 4 | 19 | 2 | .00115678 | .00113418 |

We found no advantage for the actual A in either comparison. The four later cases give little information.

## Sensitivity

| Restriction | Development gain | Later gain |
| --- | ---: | ---: |
| End the movement history one second earlier | +0.76% (89) | +1.43% (23) |
| Q ended before A, no opening clicks within 2 ms | +10.62% (26) | −7.17% (15) |
| Stable wearer pulses and a different pulse estimate for A | −8.75% (34) | +3.74% (4) |

Two clear sequences on 061b show the largest benefit and cost in development.
Both passed the pulse check. The table gives source rows with the header as row one.

| P / Q / A / R | Observed fraction | Baseline | With A | Result |
| --- | ---: | ---: | ---: | --- |
| 348 / 351 / 353 / 354 | .6551 | .7045 | .6981 | Largest gain in development |
| 398 / 401 / 403 / 404 | .4114 | .4834 | .4920 | Largest loss in development |
| 2976 / 2977 / 2978 / 2979 | .6524 | .4262 | .4314 | Largest later gain |
| 2691 / 2693 / 2694 / 2695 | .5463 | .5785 | .5842 | Largest later loss |

## Decision

We cannot support this update. We know the role labels from full recordings.
We lack independent locations and evidence that the wearer heard A.
For a new test, locate both sources and check that Q ended before A reached the wearer.
Use new dates with several other calls of similar duration per sequence.
Compare the actual cue with these alternatives and with the wearer's last opening.

[Replay the forecasts](../../experiments/README.md#early-share) · [Shared rhythm](shared-rhythm.md)
