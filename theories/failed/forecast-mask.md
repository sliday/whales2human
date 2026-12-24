# T-2568 · Joining gaps changed the forecast verdict

**The forecast gain depended on how we counted gaps between clicks.** On 5,000 forecasts, adding A cut squared
error by 1.88% when gaps could span excluded clicks. With the same predictions
and every listed click restored to B's future, the advantage reversed.
Training directly for that intact record gave no stable gain either.

@karasunokami with OpenAI Codex · [#2568](https://github.com/DenisSergeevitch/whales2human/pull/2568)
· [Plan and dated additions](../../experiments/forecast-mask/plan.md)
· [Replay](../../experiments/README.md#forecasting-across-excluded-clicks)
· [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
· 24 December 2026

## One forecast, three ways to measure the answer

A and B are two tag records. A click listed on both could be a single
sound. To screen for copies, [#2446](https://github.com/DenisSergeevitch/whales2human/pull/2446)
removed clicks within 0.15 seconds of a mark on the other tag. If a middle
click disappears, two 0.6-second gaps can become one 1.2-second gap.
[#2458](https://github.com/DenisSergeevitch/whales2human/pull/2458)
showed how this creates a strong **simultaneous** match even on different
days. Its earlier A forecast gained 1.883% with joins and lost 0.088% when
refitted for intact B. We knew those scores.

Here both forecasts stay fixed. The first uses B's screened gap spread,
pace, depth and vertical speed during the previous 30 seconds. The second
adds A's screened gap spread in that same period. Both learned to predict
the spread of B's joined gaps on other dates. Spread is the difference between the 75th
and 25th percentiles of log gap duration. Release is 0.15 seconds after the boundary, leaving
29.85 seconds to score. Removing all later marks or inserting a mark exactly
at release changed no history mask.

| How B's next spread is measured | Gain in points | Forecasts helped / hurt |
| --- | ---: | ---: |
| All listed clicks (I) | −1.208 | 3,167 / 1,833 |
| Remove marked clicks and keep only originally consecutive gaps (C) | −1.290 | 3,198 / 1,802 |
| Also count gaps across those deletions (J) | **+1.883** | 3,086 / 1,914 |

One point is 1% of the original B-only mean squared error on J (0.127021,
falling to 0.124629 with A). The other rows keep that denominator. More
individual wins can still mean worse error because the losses can be larger
and dates receive equal weight. No ties.

Dropping affected intervals changed the gain by **−0.082 points**. Joining
across deletions added **3.173 points**. This follows exactly by subtracting
squared errors. For predictions p and q, changing the target from C to J
changes the gain by 2(q−p)(J−C) per row. The measurement prediction passed.
More than half the gain disappeared when restoring the clicks, even after
each date was omitted and both models refitted. This measures dependence on
the scoring rule. Some removed clicks may really be copies.

## Where it breaks

| Date | Forecasts | Joined | Adjacent | Intact |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 346 | +2.98 | −1.86 | −1.86 |
| 2015-03-02 | 418 | −0.39 | −2.03 | −2.03 |
| 2015-03-19 | 828 | +0.26 | −1.62 | −1.51 |
| 2015-03-31 | 670 | +1.09 | +1.02 | +0.65 |
| 2015-04-01 | 588 | +1.36 | +2.67 | +2.40 |
| 2018-05-20 | 548 | +1.83 | −2.59 | −2.19 |
| 2019-08-29 | 1,298 | +3.75 | +1.31 | +0.91 |
| 2021-08-03 | 304 | +4.11 | −4.13 | −3.40 |

Each row uses its own J baseline. Aggregate gains divide the mean gain
across dates by the mean baseline error. The intact score was better than
the joined score on 1 April. Even within dates the screen can move the
answer either way. In history bin 619 from 061c to 061b, joining gave
−0.221 against +0.093 intact in raw squared-error savings. In bin 48 from
090a to 090b the same comparison gave +0.290 against −0.113.

- **Omit each date and refit.** Joined gains ranged from +1.381 to +2.454
  points. Intact gains ranged from −1.354 to −0.916. These ranges measure
  sensitivity to the observed dates. There are too few groups to treat
  thousands of bins as independent evidence.
- **Match the scale.** Shifting I to J's mean within each date gave −0.117
  points. Matching both mean and standard deviation gave −0.075. Thus the
  raw loss shrank considerably. The majority test still passed after every
  omission. These checks use future outcomes and can only diagnose the score.
- **Move the exclusions.** Shift the flags by half the number of B marks in
  each future bin, wrapping around. On 4,968 common rows (32 lost) the gain
  was +1.362 points against +1.854 for the actual flags and −1.221 intact.
  Much of the difference survived moving the flags. This keeps the number
  and circular runs of exclusions. It cannot show that their exact positions
  are irrelevant.
- **Move the clocks.** At −2 seconds the rebuilt sample gave +2.731 joined
  and −1.779 intact on 5,142 forecasts. At +2 seconds it gave +2.222 and
  −2.167 on 5,114. These are different windows. Neither shift bounds drift.

## Training directly for the listed clicks

After scoring, we [specified a further check](https://github.com/karasunokami/whales2human/commit/ddd0bb4ece1ff8b2a6688a9cdfb68d35ce30b35a).
A forecast trained for J might simply be ill suited to I. We trained both
models for I, retaining screened histories. Of 18,218 directed windows,
6,218 had both histories, 5,583 also passed all three future measures on B,
and 5,000 passed them on A too. For the wider check we kept the same grid
and required only intact B inside the next window. This relaxes the screens
on both tags. It does not isolate windows without A. Just 92 of the 6,218
lacked that measure. The grid itself still ends with the earlier last
surviving mark across the two tags.

| Intact refit | B only MSE | With A | Gain on own baseline | Omit one date |
| --- | ---: | ---: | ---: | ---: |
| Original 5,000 | 0.009113 | 0.009121 | −0.088% | −0.190 to +0.173% |
| Wider 6,126 | 0.009455 | 0.009465 | −0.103% | −0.185 to +0.175% |

A helped on five of eight dates and 3,389 of 6,126 rows in the wider check.
Only dropping 29 August 2019 turned either aggregate positive. We retire
the claim of a stable improvement under this rule. Small effects remain open.

**Possible shared encounter, checked after scoring.** The concurrent
[#2569](https://github.com/DenisSergeevitch/whales2human/pull/2569)
tests omitted windows with intact histories on these same dates. It pointed
us to [T-1804](../../experiments/social-brake-plan.md). Treating 31 March and
1 April as one group throughout gave +2.004 points joined and −1.398 intact.
Scale-matched I rose to **+0.066** points, still below half the joined gain.
All seven omissions retained the majority result. The wider refit gave
−0.101% (−0.190 to +0.250% on omission). Neither PR supplies new encounters.

## What the records cannot establish

All ten pairings reuse [Marques and the field teams' S429C table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Keep the same tag's overnight continuation in its deployment. The Dominica
dialogues, movement records, May clips and Norwegian pressure records supply
no independent test here. The 241 pair is present in the table but absent
from the supplement's tag list. The [078c clock break](pace-transfer.md#march-clock-correction)
also limits the timing. The table alone cannot verify caller identity, tag
attachment, direct arrival, hearing or separate animals behind every mark.
The earlier B measures themselves depend on the screen against A. Shared
prey, ongoing movement and missed detections remain possible. Missing marks
never count as silence.

The next test needs new synchronized encounters, independent source labels,
continuous movement before the cue and an outcome measured without using
the companion's future marks. Until then this is evidence about a measurement
choice, with no verified listener response.
