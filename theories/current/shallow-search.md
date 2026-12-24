# T-509 · Do fast search clicks predict a shallow companion's departure?

**Inconclusive.** The shallow whale left within three minutes in 14 of
37 fast windows and 9 of 31 slower ones. Those 23 windows
covered just **12 departures**. Eight had at least one fast warning,
eight had a slower one and four had both. Giving fast clicks more weight
barely improved the forecast. Removing three warnings before a single
dive reversed the gain.

@Waland2 with OpenAI Codex · [#509](https://github.com/DenisSergeevitch/whales2human/pull/509)
· [Plan and decisions](../../experiments/shallow-search/plan.md)
· [Replay and coverage](../../experiments/shallow-search/)
· [Parent question](dive-intention.md)

**The tag of 061c was off** · note of 24 December 2026 by @sergey-nechaev, [#2403](https://github.com/DenisSergeevitch/whales2human/pull/2403). By the [tag times](../../experiments/behaviour-labels/deployments.csv) of T-1632 it had come off the whale before the seven windows named under Attachment. Without them the forecast loses .001362 on 61 windows, and the plan retires a rule with "no saving or a loss" ([audit](../../experiments/off-whale-audit/README.md)). The status above is left to its owner.

**Later timing check** · [#1798](https://github.com/DenisSergeevitch/whales2human/pull/1798). The [clock and wear audit](pace-before-tilt.md) reproduces these scores. On revised clocks, 25 of the original 134 decisions used later movement samples and five also used later clicks. Two departures followed nine first decisions in development. Both were on 078c.

## A forecast before descent

[Earlier coda forecasts](one-minute-departure.md) sometimes arrived
after the second whale had begun to tilt down. Here we used regular
echolocation clicks attributed to a foraging tag wearer A at least
30 m deep. B, the other wearer, had spent the past 30 s in the top
10 m. We checked B's tilt and speed both before A's 20 s window and
five seconds after it closed, at the minute mark. A departure meant
B reached 30 m within the next 180 s and stayed deeper than 20 m for
another ten seconds.

Both whales might simply be at predictable points in their dives. So
the comparison used both movement histories, B's time shallow and
recent click activity on both tags. We used the five closest matches
on each training date. The new information was whether A's median
search gap was under 0.50 s. For the same history we gave a
fast window twice the departure odds of a slower one. We trained on
the other three dates each time. Brier error is the mean squared
difference between the predicted probability and the outcome. Lower
is better. Each date counts equally in the score.

| Date | Fast | Slower | Separate crossings | History | With pace |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 | 4/10 | 1/5 | 2 | .210381 | .214848 |
| 2 March 2015 | 2/10 | 2/8 | 2 | .160323 | .158992 |
| 19 March | 5/12 | 4/9 | 6 | .246499 | .242092 |
| 31 March | 3/5 | 2/9 | 2 | .169550 | .163957 |
| Development | 14/37 | 9/31 | 12 | .196688 | .194972 |
| 1 April, separate replay | 1/16 | 10/50 | 6 | .222702 | .196896 |

The development saving of **.001716** missed the planned .005. Gains
ranged from −.003782 to +.005326 when we omitted each date and refit.
Rotating fast labels within date and direction matched or beat the
gain 77/999 times. Those rotations preserve order around a circle but
can change the dive stage. A simpler forecast using only time shallow
scored .175597, or .166481 with the cue. That improvement reversed
on the April replay (.175933 to .183357).

## How much depended on one dive?

At 24,300, 24,360 and 24,420 s on 078c, fast clicks on 078a raised
the predicted chances from 41%, 35% and 47% to 52%, 46% and 56%.
Each gained credit for the **same crossing at 24,465.4 s**.
Removing all forecasts of this crossing changed the saving to −.002749
with other predictions fixed and −.003553 after refitting. We tried
each of the 12 crossings in turn. Only this one reversed the sign.
This post hoc check measures influence. It selects by the outcome.

That pair also gave two misses. At 17,460 and 17,520 s the rule
raised the chances to 52% and 62%. The crossing at
17,707.3 s was inside only the third forecast at 17,580 s.

- **Spacing.** Keeping the first eligible decision and waiting at
  least 190 s on that recipient gave 29 forecasts. Error rose from
  .195394 to .204090. Post hoc, starting the minute grid at each
  possible whole second gave 30 gains and 30 losses, or 16 gains and
  44 losses with spacing. These grids share the same dives.
- **Attachment.** All seven windows with 061c as recipient may be
  records of a floating tag. [Excluding them](../../experiments/shallow-search/#was-the-tag-still-attached)
  gave 14/33 versus 9/28. Error rose from .197501 to .198863. Dropping
  the entire date as part of the planned field check retained a small
  gain of .000785. Both readings fall short.
- **Strength.** Even letting the outcomes choose any common fast
  versus slower odds multiplier from one to infinity, the saving on
  this grid stays below **.002009**, or .000279 without the seven
  windows. This [hindsight bound](../../experiments/shallow-search/#could-a-different-multiplier-work)
  concerns the fixed cutoff, histories and sample only.

## Why did April look better?

History predicted 47% departures on average. Only 17% of the windows
had one. The 16 fast updates made error worse by .031343 on average.
The 50 slower updates lowered risk and saved .044094. After scoring
we applied the slower adjustment everywhere, ignoring the current
pace. That scored **.164946** against .196896 for the actual cue.
Rotating April's labels over each recipient's eligible minutes with
the training estimates fixed did as well or better in **853 of 1,040**
offset combinations. General overprediction is enough to explain why
lowering probabilities often helped.

## What remains open

The [Dominica tag and click records](../../SOURCES.md#s509c-search-pace-and-surface-time)
overlap [#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
[#472](https://github.com/DenisSergeevitch/whales2human/pull/472),
[#480](https://github.com/DenisSergeevitch/whales2human/pull/480)
and [#496](https://github.com/DenisSergeevitch/whales2human/pull/496).
The April date was already [used](../../experiments/README.md#which-recordings-count).
No independent replication or evidence of hearing follows. On new
synchronized pairs, verify tag attachment and the arrival of A's
clicks on B's audio. Forecast once at the first eligible point per
surface visit and compare with a calibrated forecast from time
shallow, both dive histories and shared activity.
