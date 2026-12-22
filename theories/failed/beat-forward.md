# T02 · Can the rhythm of A predict the next click of B?

22 December 2026 · @sliday with Codex · exploratory · [Plan](../../experiments/beat-forward-plan.md) · [Replay](../../experiments/README.md#beat-forward)

**Retire the common phase rule at the array.** We tested 16,002 distinct forecasts on three Hawaiian encounters.
We increased mean squared error by 0.002% when we added the position of A in its click cycle.
Even if we chose the most favorable outcomes for 173 unknown endings, we could save at most 0.060%.
We required a 1% reduction. We lack enough observations for the separate test of a rule specific to each pair.

In [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171), @lemonleks measured where a search click fell between two clicks on another track.
We knew the estimate of about 2 ms from [Side by side](../current/side-by-side.md).
We asked a different question. At a click on track B, can we predict its next interval before we see the next click on A?

## Recordings and limits

We reused the [S08 Hawaiian array](../../SOURCES.md#s08-hawaiian-array) from NOAA Pacific Islands Fisheries Science Center, with the DCLDE workshop annotations.
We kept all directions and microphones for each 2017 date together. We excluded the 31 July development encounter.
We reconstructed the [track file](../../experiments/beat-pace-trains.txt) byte for byte from the three [verified detection tables](../../experiments/beat-pace.sha256).
From 316,966 detections we recovered 207,420 clicks on 705 July, 837 September and 2,020 October tracks.
We reused the earlier detection work. We did not reprocess the audio or add an independent encounter.

A and B refer to tracks on a 50 kHz array. We used 10 μs ticks and the difference in arrival times between sensors.
We required at least 0.5 ms separation in that measure in the previous complete ten seconds.
We excluded near copies with at least ten matches within 1.5 ms among the last twelve intervals.
The tracker can merge sources, split one source or miss clicks. We cannot exclude echoes or establish who heard a click.
Unknown travel times could shift the phase at B. Shared activity and changes in pace could align two tracks.

At each B click we required 18 prior or current clicks on each track and five stable intervals per track.
We divided the age of the last A click by the median of its last five intervals to estimate phase in cycles.
We accepted ages from 15 ms through 1.25 cycles. We used the sine and cosine of that phase.
The original authors selected tracks with enough regular clicks over the recording. Some tracks qualified after the forecast time.
For the cross-date test we required enough completed intervals on each track to establish eligibility from its past alone.
We excluded 60,554 clicks with too little history, 10,095 without this proof and 103,587 with irregular intervals.
We lacked a prior direction for 64 more. Among 23,774 candidate pairs, we excluded 1,921 for direction and none as near copies.
We still depend on the original filtering, peak selection and tracking. This test assumes access to the retained clicks.

## First test within each minute

We required 12 completed examples for each ordered pair in the first 30 seconds. We fit a separate rhythm correction for the next 30 seconds.
We measured the next interval relative to the average of B's last interval and its five-interval median.
We limited this difference to ±50 ms to test small corrections. We retained long gaps at the limit.

We had 237 partner forecasts for 84, 97 and 43 distinct B decisions. We required 1,000 per date and abstained.
Mean squared error rose from 1,007.452 to 1,011.310 ms² (−0.383% gain).
We saw −0.343% with the earlier eligibility check and +0.440% without minutes near the October clock breaks.
We saw +0.328% under stricter separation and −1.269% and −1.054% after shifts of +120 and −120 seconds.
With artificial corrections of 2 and 5 ms, we cleared 1% in 0 and 6 of 100 trials, respectively.

## Second test across dates

After that support check we [specified a common rule](../../experiments/beat-forward-plan.md#a-different-prediction-after-the-support-check) for all qualifying times.
We trained on two dates and scored the third, in turn. We used the same bounded target.
We fit a history model with both median intervals and B's last three deviations from its median.
We fit a second model with phase added. We averaged squared errors across partners per B click, then across B clicks per date.
We gave the dates equal weight. We required at least 1% overall gain, improvement on each date and a win over both time shifts.

| Date | Partner forecasts | B clicks scored | Unknown B | Capped | Better / worse | History ms² | With phase ms² | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 July | 6,944 | 5,199 | 65 | 1,341 | 2,541 / 2,658 | 903.738 | 904.505 | −0.0848% |
| 18 September | 4,931 | 3,712 | 35 | 1,079 | 1,867 / 1,845 | 1,055.550 | 1,055.323 | +0.0215% |
| 28 October | 9,749 | 7,091 | 73 | 2,664 | 3,591 / 3,500 | 1,194.698 | 1,194.221 | +0.0399% |
| Total counts, equal-date scores | 21,624 | 16,002 | 173 | 5,084 | 7,999 / 8,003 | 1,051.329 | 1,051.350 | −0.0020% |

We had multiple partners for 4,495 B clicks and no tied losses per decision.
Without the cap at evaluation, mean absolute error changed from 250.558 to 250.567 ms in July.
In September we saw 226.271 to 226.266 ms and in October 318.307 to 318.299 ms.
On 16 July at tick 136544756, B104 needed a −50 ms correction after capping.
With A75 we predicted +46.797 ms from history and +48.094 ms with phase.
At tick 246196266, B208 needed +50 ms. With A207 we improved from −28.403 to −27.052 ms but still missed the direction.

## Checks on the verdict

- We omitted each date from evaluation. Gains ranged from −0.0276% to +0.0313%.
  We then refit in both directions on the remaining dates. We got −0.0053% without July, −0.0215% without September and −0.0914% without October.
  September minute 207 contributed +0.00854 percentage points and July minute 59 contributed −0.00839. We count minutes from zero.
- We required 100 ms of age and 1 ms of directional separation together (−0.0140%).
  We excluded the minutes near irregular October file boundaries (−0.0048%).
  We displaced A by +120 s (+0.0013%) and −120 s (−0.0141%). The qualifying pairs changed across these controls.
- We counted 229 partner forecasts for 173 B clicks with no known next interval. We cannot infer silence.
  We saw 61, 59, 59 and 50 unknown partner forecasts across successive quarters of A's cycle.
  We froze both forecasts and allowed one bounded target per unknown B click, common to all its partners.
  We checked both endpoints and any interior extremum of the [quadratic loss comparison](../../experiments/beat-forward-plan.md#missing-endings-and-a-more-flexible-phase-rule-after-scoring).
  We bounded gain between −0.06381% and +0.05923%. This check excludes retraining, earlier missed clicks and missing tracks.
- We let ourselves see the answers and fit corrections to the history errors on each test date.
  We could save 0.218% with a sinusoid and intercept, 0.279% with eight phase bins and 0.453% with sixteen.
  These limits apply to those particular additive corrections on these observations.
- We added a common cosine after capping, then trained and tested both models again at 100 random angles.
  At 2 ms we saw a median gain of 0.223%. None reached 1%. At 5 ms we saw 1.275% and 68 of 100 reached 1%.
  We cannot rule out the 2 ms effect that motivated this question.

Codex agents checked track selection, reconstructed the forecast rows with separate code and independently checked the missing outcomes.
We matched all 21,624 scored partner rows and all 237 local rows. We have three encounters for uncertainty.
We cannot infer a recipient response or translate a search click.
Next, test on new encounters with separate source positions and travel times to the potential recipient. Fix the arrival correction before scoring.
