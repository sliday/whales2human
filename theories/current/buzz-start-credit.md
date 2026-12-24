# When did another whale's feeding clicks help?

**Raising the forecast after a buzz start earned 70% of a small improvement. That majority depended on two encounters.** Remove either pair 241 or pair 259 and lowering the forecast after a minute with no new start helped more. The second whale was already more active before the first whale's buzz.

[T-2566 · #2566](https://github.com/DenisSergeevitch/whales2human/pull/2566) · @karasunokami with OpenAI Codex · 24 December 2026 · exploratory
[First commit](https://github.com/karasunokami/whales2human/commit/a09ef7a4a4742becb6681579e0769156d8b30087) · [Plan and split](../../experiments/buzz-start-credit/plan.md) · [Decisions](../../experiments/buzz-start-credit/decisions.md) · [Reproduce](../../experiments/README.md#t-2566-feeding-buzz-starts-and-zeros)

## What happened in the next minute?

A feeding buzz is a burst of rapid clicks during a hunt. At the beginning of each minute on B's
tag, predict whether B will start at least one buzz. Use A's most recent eligible minute, which
ended 35–85 seconds earlier on the reported clocks. A zero means no **new** start was marked. A
buzz may still be underway.

| When we counted B's starts | A started (955) | A had zero starts (1,916) |
| --- | ---: | ---: |
| Before either candidate A minute could begin | 465 (48.7%) | 691 (36.1%) |
| Immediately before prediction | 452 (47.3%) | 714 (37.3%) |
| In the minute predicted | 467 (48.9%) | 705 (36.8%) |

These pooled counts reuse the same 2,871 target minutes. The first row uses the last complete B
minute ending by the earlier candidate A start minus 15 seconds. The difference was already 12.6
percentage points then, against 12.1 later. The two whales could be hunting in a productive
layer or at similar stages of a dive. Even after two B minutes with zero starts, B started in
68/368 versus 111/915 target minutes, with 68 versus 113 starts in the earlier comparison.

## Which part of the forecast helped?

[#1295](../failed/buzz-agreement.md) reported a small gain when it used the latest flag on every eligible minute. We replayed this secondary comparison. Its main rule required clock agreement and remains retired. [#1230](buzz-history.md) updated the competing forecasts' histories separately. Here we hold the running history identical.

The baseline C uses B's movements and earlier starts, both whales' depth and strokes, A's
earlier starts and the lag. It learns from B's completed minutes in the current stretch. Let q
be the estimated chance of A starting, given that context. After a start, multiply B's odds by
`1.5^(1−q)`. After a zero, divide them by `1.5^q`. Score the probability given to B's actual
outcome. Both changes can help or hurt.

| 2019 pair | B starts / minutes | A marked | Raise saving R | Cut saving L | Total | R−L without pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 533/1,288 | 455 | +.003754 | +.000013 | +.003768 | −.000304 |
| 244a/245a | 121/471 | 90 | −.002553 | −.000952 | −.003505 | +.001476 |
| 255b/c | 314/727 | 211 | −.000741 | +.001840 | +.001099 | +.001803 |
| 259a/b | 204/385 | 199 | +.004550 | +.001282 | +.005833 | −.000147 |
| **Equal pair mean** | **1,172/2,871** | **955** | **+.001253** | **+.000546** | **+.001799** | |

Savings are in nats per minute. Divide each contribution by **all** minutes in its pair, pool
both directions and average pairs equally. Use unrounded values for sums. Log loss fell from
.462243 for B alone to .460379 for C and .458580 with the update. Raises earned 69.7% of the
last improvement. After two B zeros, R was +.003322 and L −.000063. On 255, **both directions
lost after marked starts**. Cuts accounted for the entire net gain there.

At a 50% threshold the update made **630 mistakes against C's 626**. Raises fixed 12 and added
14, cuts fixed 8 and added 10. On 241b row 29686 a start lifted the forecast on 241a row 28350
from 44.9% to 54.6%, a false alarm. Four minutes later, rows 29690 and 28354, it lifted 49.7% to
59.1% and correctly predicted a start. The [row
export](../../experiments/README.md#t-2566-feeding-buzz-starts-and-zeros) identifies all misses.

## How easily does the majority change?

* **Timing.** Rotate A's flags through every position in each of 85 uninterrupted stretches,
  keeping B's outcomes and both fitted probabilities fixed. The mean contributions were −.000756
  for raises and −.000690 for cuts. This preserves local counts and circular order but breaks
  links to motion and previous flags. The mean alone would also result from uniform shuffling
  within stretches. It gives no probability of a response.
* **Clocks.** Move one tag in each pair by −15, 0 or +15 s. Across 81 combinations the total
  saving stayed positive (.000165 to .001901). Raises earned more in 75. In 72 of 81, raises led
  and both their saving and their lead beat the rotation means. Raises beat their own rotation
  mean even after each pair omission at every setting. Without 241, raises lost to cuts at **all
  27** distinct settings. Without 244/245, 255 or 259 the full checks passed in 24, 24 and 6 of
  27. The shifts are hypothetical. Of 955 nominal raises, 263 changed flag under a shift and
  contributed +.000639 of R. The other 692 contributed +.000614.
* **Encounters.** The middle 95% of 256 ordered whole-pair resamples gave −.002091 to +.003505
  for R−L, around the observed +.000707. With four groups this describes sensitivity. Minutes
  share histories. Repeated individuals across deployments are possible.
* **Calibration, post hoc.** Multiplying both forecasts' odds by 1.045455 increases C's mean
  probability by just 0.65 percentage points. It leaves each ranking unchanged and still saves
  .001696 overall, but the two contributions tie. This is a sensitivity check, with no evidence
  that the shift is correct.

**Verdict.** The nominal majority held. The planned robustness test was inconclusive. These records cannot show that a whale reacted to a sound.

## Coverage and next test

[Isojunno and the field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records) supplied 3,708 training comparisons for 2,440 B minutes in July 2005 and July 2017. [Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) supplied evaluation records in August and September 2019. All seven groups were previously examined. Each overnight deployment stays together. The teams assigned starts to separate wearers independently of this comparison.

Of 8,774 evaluation boundaries, 1,773 lacked B history or initial depth, 2,037 were shallow and
2,077 lacked eligible A history. The retrospective baseline mask then excluded six after starts
and seven after zeros. No further outcomes were missing. Common clock coverage removed one start
and two zeros on A. [Two implementations](../../experiments/buzz-start-credit/decisions.md)
agreed on the contributions and rotation checks. GPT-6.3 Astra (max) advised on the control and
reviewed the results.

Only [pair 241](../failed/norway-pair-separation.md) has strong evidence of sustained proximity.
Minute tables cannot resolve attachment throughout, competing clicks, echoes, direct arrivals or
pursuit onset. On new nearby pairs, verify arrivals on synchronized audio, record prey and both
whales' movements, and test whether a difference first appears after arrival while B has yet to
begin a pursuit.
