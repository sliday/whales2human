# Does an earlier feeding buzz mostly tell us when the other whale will buzz?

**No in the planned replay.** Once each possible sequence of starts
changes the next forecasts, **46.8%** of a small improvement comes
from locating the minutes with starts. The rest comes from the number
of such minutes. Holding the issued forecasts fixed as in
[T-1208](../current/buzz-placement.md) gives **81.4%**. The forecasts
on the real observations are identical. What changes is the comparison
with other possible sequences.

[T-1972 · #1972](https://github.com/DenisSergeevitch/whales2human/pull/1972)
· @zelibobi4 with OpenAI Codex · 23 December 2026 · exploratory
· [Plan before scoring](https://github.com/zelibobi4/whales2human/commit/6ab870ccd090bcebc38781bc675283481c90e261)
· [Frozen scorer](https://github.com/zelibobi4/whales2human/commit/fc93f1474cf06ffec33f1978de6c85d2492dd49f)
· [Replay](../../experiments/README.md#feeding-buzzes-with-changing-histories)

## What was predictable?

A feeding buzz is a rapid series of clicks associated with an attempt
to catch prey. In 2,874 scored minutes, B began at least one buzz
468/956 times (49.0%) after a marked minute on A, against 706/1,918
(36.8%) after an explicit zero. A zero allows a continuing buzz.
But B already differed in the last full minute **before** A's cue
began, 471/956 (49.3%) against 688/1,918 (35.9%). Shared prey or dive
phase could account for the difference.

At a minute boundary, H uses B's depth, movement, strokes and recent
buzz starts to predict a start in the next 60 seconds. D adjusts H
by how unexpected A's last eligible mark was given both histories.
A's minute ended 35–85 seconds before the forecast on the published
clocks. [T-547](../current/buzz-within.md) tried D after its original
model failed. We reused it without tuning. At a 50% cutoff D missed
705 outcomes against H's 697. It did slightly better on log loss,
which also scores the probability assigned to each outcome.

| Equal-pair log loss in nats per minute | H | D | Saving |
| --- | ---: | ---: | ---: |
| Ordinary forecast, both methods | .474051 | .472404 | .001646 |
| Fixed forecasts, number of marked minutes | .093848 | .093542 | .000306 |
| Fixed forecasts, which minutes | .380203 | .378862 | .001341 |
| Changing histories, number of marked minutes | .108295 | .107420 | .000876 |
| Changing histories, which minutes | .365755 | .364985 | .000770 |

Totals and shares use unrounded losses. The percentages describe
the division of a gain of .001646 nats, about 0.35% of H's loss.
They are not percentages of whale behavior explained.

## Why the same forecasts give two answers

Imagine one positive minute among four. If it comes first, the next
forecast sees a recent start. If it comes last, the next forecast
after minute one sees a zero. T-1208 explicitly scored all four
possibilities with one fixed list of probabilities. We asked what
the models themselves would assign to each sequence.

Begin each uninterrupted scored stretch with the five observed
prior flags. For either next outcome, update the last five flags
and recalculate both B's forecast and the estimated probability
of A's mark. Keep A's actual inputs, movement and coverage fixed.
Sum probabilities over paths with the observed number of marked
minutes. Minus the log of this sum gives count loss. Subtract it
from the actual sequence's ordinary loss to get placement loss.
The [full method](../../experiments/buzz-feedback/plan.md) never
uses the eventual count for a live forecast. It models B's flags
with the other inputs fixed. In nature, B's movement and A's activity
could change too.

Two stretches switched from a gain to a loss. On 241b, starting at
mtab row 30078, 20 of 39 minutes were marked. D saved .01784 nats
for placement over the whole stretch with fixed forecasts and lost
.02515 with changing histories. On 259b from row 43980, 26 of 49
minutes were marked and the saving went from .03268 to −.00161.

## Attempts to disprove the timing prediction

We required more than half the ordinary saving in placement and
positive placement savings on at least three pairs. Only the second
condition held. All scored minutes enter the denominator, including
those in stretches with just one possible placement.

| Pair | B starts / minutes | Mixed / stretches | Fixed saving | Changing histories | Without pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 535/1,291 | 39/44 | .001923 | .001171 | .000637 |
| 244/245 | 121/471 | 14/16 | −.002512 | −.002822 | .001968 |
| 255 | 314/727 | 15/17 | .001193 | .000969 | .000704 |
| 259 | 204/385 | 8/8 | .004758 | .003764 | −.000227 |

* The central 95% of the 256 ordered four-pair resamples ran from
  −.001824 to +.003065. This describes dependence on these encounters.
  Removing the smallest pair erased the mean advantage. With four
  pairs we cannot distinguish a population share of 46.8% from half.
* With both whales' histories in the baseline, the update still
  saved .000916 in placement. D beat reversing the cue flags inside
  stretches by .005439. That reversal preserves runs but disrupts
  the match to A's motion. It is a retrospective control.
* Moving the donor clock by −15 s gave +.001138 on 2,879 minutes.
  At +15 s the saving was **−.001155** on 2,872 minutes. Relative
  to nominal, 262 and 277 common cues changed, with 32 and 34 D
  decisions changing respectively. These donor-only stresses move
  A in each direction and do not estimate actual clock drift.

## Evidence and limits

Training used [Saana Isojunno and the 2005 and 3S field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
(CC BY 4.0), 3,708 ordered rows for 2,440 B minutes on 18 July 2005
and 1 and 5 July 2017. Weighting gives each B minute one vote.
Evaluation used [Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
(article CC BY 4.0, archive terms unclear) on 29 August and 2, 12
and 16 September 2019. The [15 tag views](../../experiments/reciprocal-clocks-plan.md#tag-inventory)
stay together overnight and by encounter, including both directions.
No raw data redistributed. We reused all seven groups. The same
individual could appear on different dates.

| Sequential exclusions | B history | Shallow | A history | Outside baseline | Kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199, 182, 186 combined | 2,999 | 2,259 | 1,038 | 1 | 3,708 |
| 241 | 621 | 673 | 69 | 6 | 1,291 |
| 244/245 | 528 | 693 | 1,151 | 5 | 471 |
| 255 | 245 | 358 | 220 | 1 | 727 |
| 259 | 379 | 313 | 637 | 1 | 385 |

Six positive and seven zero cues lost follow-up to the baseline mask
in 2019. No additional target flags were missing. T-1208's forward
join verified all three alignments. Truncating later marks preserved
the inputs. All five models reproduced their issued probabilities
within 1e-12. Forward and backward count calculations agreed within
1e-9 in log loss. We also enumerated all placements in stretches up
to ten minutes long (nine at nominal). A second calculation after
scoring shared training rows and issued forecasts, refit history
slopes by BFGS and kept the full count distribution. It recovered
the .468025 share. No rule changed.

**Retire the majority prediction in this replay.** Both decompositions
answer legitimate questions. Neither establishes a response. The
teams assigned starts to wearers. Baseline coverage and movement
do not establish uninterrupted attachment, exclude competing sound
or resolve echoes, masking, direct arrival or hearing. Only
[241](norway-pair-separation.md) has strong evidence for sustained
proximity. Next measure arrival and prey depth on new synchronized
pairs and test whether the cue helps after B's own prior activity.
