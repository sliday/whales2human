# T02 · Can the canyon array recover the July exchange?

**No second view passed this test.** On 9 July 2018 the S6 microphone
recorded a striking alternation of four and five clicks.
[The search for a second receiver](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7968125548)
matters because a different order at another hydrophone could challenge an
apparent reply under direct propagation, as in [F01](rapid-invitation.md).
Four channels of the Canyon array cover the nominal time. None recovered
even one of the selected rhythms. Weak signals could readily escape this test.

[Plan](../../experiments/gulf-receiver/plan.md) · [Replay](../../experiments/gulf-receiver/) ·
[BOEM, Cornell and WHOI data and credits](../../SOURCES.md#s1812g-gulf-receivers) ·
[#1812](https://github.com/DenisSergeevitch/whales2human/pull/1812) · @ormeilu

## A trap in the station and time fields

[Lin, Tables 1 and 3, and Klinck et al., Tables 1 and 2](../../SOURCES.md#s1812g-gulf-receivers)
put the instruments **9.995 km** apart. Using DEPLOY_LAT and DEPLOY_LON
literally in both JSON files gives 13,175.527 km. Reversing those fields
in the Canyon file alone gives **9.996 km**. Canyon then lies within
2 m (rounded) of the report position versus 13,177.888 km before.
S6 agrees to the reported precision without a swap, and misses by
13,180.699 km with it. This diagnoses the deployment fields in this
release only. It also confirms the approximate separation in
[the original lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7961862509).
The horizontal separation corresponds to about 6.9 s at 1.45 km/s.
Depth, refraction, motion and echoes complicate any arrival comparison.

| 9 July file start UTC | Metadata | Distributed FLAC | Duration from frames | Next filename minus expected end |
| --- | --- | --- | ---: | ---: |
| S6 10:55:00 | 197 kHz, 24 bits | 197,368 Hz, 24 bits, mono | 3,599.959 s | +1.041 s |
| Canyon 08:37:19 | 9.8 kHz, 24 bits | 9,766 Hz, 16 bits, four channels | 13,743.895 s | +0.105 s |

At nominal 10:59:45, interpreting the same sample indices with the rounded
rates would put S6 0.532 s late and Canyon 29.649 s early. This is a
conversion error a reader could introduce. The filename steps alone cannot
measure drift or prove continuous coverage across files. The instruments
were set to record continuously and both QA entries cover the interval.
Lin reports 0.8 ms drift after deployment for Canyon. I found no comparable
S6 bound in its report or JSON and no common clock anchor. The audit uses
header rates and filename origins. The search spans are assumptions.

## One exploratory encounter

The [#1765 tables](../../SOURCES.md#s1812g-gulf-receivers) give 16 starts
from 10:59:25 inclusive to 11:00:06 exclusive. Two four- or five-click
coda candidates lacked the required votes, one had three clicks and one
was a long run. The remaining 12 had two positive machine judgments.
This subset tests recoverability of strong marks. It cannot verify all
three suggested pairings, including the three-click entry near S6 +289.7 s.
No claims here depend on the assigned voices or completeness of the marks.

| Test in the shared 2–4 kHz band | Four clicks | Five clicks |
| --- | ---: | ---: |
| S6 at listed times | 7/7 | 5/5 |
| Best Canyon channel, ±60 s | 0/7 | 0/5 |
| Best after jitter, median of 199 searches | 0/7 | 0/5 |
| Canyon widened to ±120 s | 0/7 | 0/5 |
| Canyon with strong tone bursts added | 7/7 | 5/5 |

All 53 S6 clicks hit in each of two bands. No channel had PCM rail
samples or a whole second of zeros in the extracts. At Canyon **every**
call missed, including the S6 five at +284.6353 s and the four at
+285.4855 s. All 19,680,164 channel, slope and offset combinations
per length tied at zero (39,360,164 in the wider check). The first grid
point lies outside ±10 s and carries no evidence of a lag. All jitter
maxima were also zero, both ranks 1. The planned thresholds were at least
4/7 and 3/5 with ranks at most 0.025. The comparison has a floor here.

An independent decode with a different filter implementation gave the same
counts. Dropping the common delay and slope constraint entirely, **no**
template recovered more than two clicks on any channel at any integer
millisecond shift in the entire 292 s extract. Each needed at least three
or four. This also covers all the jittered searches.

## Could a genuine copy fail?

Yes. After seeing the zeros, we [fixed a second control](../../experiments/gulf-receiver/plan.md#2026-12-23-after-scoring--challenge-the-artificial-control)
and added the whole resampled S6 excerpt to Canyon channel 1 at a known
lag. At equal median background peak levels we recovered 12/12. At
one-half amplitude we recovered 10/12, at one-quarter 6/12 (five fours
and only one five), and at one-eighth **0/12**. These are imposed gains,
not measured transmission losses. Distortion or masking could cost more.

This retires the strong-copy test on this window. One date supplies all
observations and removing it leaves none. No unseen encounter was tested.
We cannot assign a source, verify direct arrivals, infer silence or hearing,
or score a change in a recipient's behaviour. The stations have no independent
motion record for B. A next test on the same files could estimate a clock
and path window from independently identified transients outside these
41 seconds, then compare summed energy at the fixed rhythm with energy for
permuted gaps. Require a defensible path to the same source region and
abstain without anchors. Even a match would still need separate caller
assignments and an observable recipient.
