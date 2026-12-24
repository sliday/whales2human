# Do another whale’s feeding clicks predict how strokes and depth change together?

**Adding a feeding buzz made predictions worse on all four test
pairs.** We asked whether rapid clicks from whale A predicted a
minute when whale B increased its stroke count or its vertical
travel, but only one of the two. Across 2,699 minutes the forecast
error rose from **0.69281 to 0.69465**. Even a smaller positive
adjustment would have lost on each pair.

T-194 · [#194](https://github.com/DenisSergeevitch/whales2human/pull/194) ·
@Waland2 with OpenAI Codex · exploratory, rule retired

[Plan and decisions](../../experiments/buzz-combinations-plan.md) ·
[Replay](../../experiments/README.md#strokes-and-vertical-travel) ·
[Source](../../SOURCES.md#s160w-norway-2019-paired-tags)

## Seven strokes, two different moves

Think of shifting gears on a bicycle. You can pedal faster while
covering less ground. A whale manoeuvring around prey might also
stroke more while changing depth less. If A begins a feeding buzz,
does that help predict such a change in B?

Consider two minutes from the **same pair**, 241b → 241a.
In both, A's marked buzz minute ended 95 seconds before the forecast.
Compare B's next minute with its five previous minutes. Vertical
travel here means the absolute difference between starting and
ending depth. We cannot tell how far B travelled horizontally,
whether it doubled back within a minute or how hard it worked.

| [2019 tag rows](../../SOURCES.md#s160w-norway-2019-paired-tags) A → B | Strokes, mean → next | Vertical travel, mean → next | Forecast of just one rising | What happened |
| --- | ---: | ---: | ---: | --- |
| 29151 → 27816 | 6.6 → 7 | 64.7 → 53.0 m | 46.3% → 55.5% | Strokes only. Helped. |
| 30085 → 28750 | 5.0 → 7 | 37.7 → 73.0 m | 51.9% → 61.1% | Both. Hurt. |

We picked these examples after scoring. The largest error increase
came at 33513 → 32882, also a miss for the different prediction in
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163).
Both rose, yet the chance of just one rose from 48.1% to 58.4%.

## A test that holds both individual forecasts fixed

Earlier work tested [strokes](https://github.com/DenisSergeevitch/whales2human/pull/148),
[depth](buzz-depth.md) and [reversals](https://github.com/DenisSergeevitch/whales2human/pull/179).
A sound could still predict which changes occur **together**.
At each minute boundary with B at least 100 m deep, use A's latest
complete minute ending at least 60 s earlier. Predict the next 60 s
on B. Count a tie with the preceding five-minute mean as
no increase. Exactly one increase includes the converse case of
more vertical travel without more strokes.

| Change to forecast probability | Vertical travel does not rise | Vertical travel rises |
| --- | ---: | ---: |
| Strokes do not rise | −d | +d |
| Strokes rise | +d | −d |

Each row and column still has its original total.
Use the 50 most similar training minutes to predict the four
probabilities given both animals’ earlier movement, depth, recent
buzz activity and vertical separation. The [plan](../../experiments/buzz-combinations-plan.md#fixed-comparison)
specifies distances and smoothing. A's movement through its cue minute
is included. Its buzz flag in that minute is withheld.

Take one quarter of the smallest cell probability times the difference
between A's flag and its expected value among those neighbours.
That gives d, positive with a buzz start and negative with an explicit
zero. The zero allows ongoing clicks. We score the sum of four squared
probability errors, lower better. The saving equals the reduction in
squared error for predicting just one rise. That error rose from
.22929 to .23113 on the 2019 pairs.

## What happened on the four pairs?

We trained on [Isojunno's 2005 and 2017 records](../../SOURCES.md#s148m-norwegian-minute-records)
and froze the rule before scoring [Wensveen et al.'s 2019 records](../../SOURCES.md#s160w-norway-2019-paired-tags).
Both directions and all overnight data stayed together. Average over
minutes within each B, then equally over B within each experiment,
then equally over experiments. All four met the planned count floors.

| 2019 experiment and tag days | Buzz / scored | B history | Both histories | Add buzz | Improved / worsened |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · Aug 29 | 435 / 1,207 | .69713 | .71333 | .71438 | 662 / 545 |
| 3 · Sep 1–2 | 77 / 428 | .63403 | .66881 | .67165 | 248 / 180 |
| 8 · Sep 12 | 204 / 694 | .63913 | .68022 | .68233 | 392 / 302 |
| 9 · Sep 16 | 199 / 370 | .65347 | .70886 | .71026 | 173 / 197 |
| **All** | **915 / 2,699** | **.65594** | **.69281** | **.69465** | **1,475 / 1,224** |

**Why did more wins still mean worse predictions?** Cases without a
new buzz saved .000458 overall. The larger misses after buzz starts
cost .002305 overall, with a loss on every pair.
B's own history was stronger throughout. Applying the same rule to
that forecast also increased error, from .65594 to .65718.

| A's earlier minute | Neither rose | Vertical only | Strokes only | Both rose | Just one rose |
| --- | ---: | ---: | ---: | ---: | ---: |
| Buzz start | 282 | 224 | 131 | 278 | 355/915 (38.8%) |
| No start | 604 | 405 | 259 | 516 | 664/1,784 (37.2%) |

These raw percentages weight minutes equally. The small excess came
from **vertical travel alone**. The motivating combination, strokes
alone, occurred in 14.3% versus 14.5%. The two histories already
predicted 41.7% for just one rise after buzz starts, above the observed
38.8%. Raising that to 45.8% made the overestimate larger.
Even before A's cue minute, just one measure rose in 371/906 versus
671/1,765 covered minutes.
The small raw difference could reflect activity already under way.

## Could the answer change?

- **Nearby comparison.** On 586 consecutive pairs of forecast minutes
  where A's flag changed, just one measure rose on the buzz side
  alone 134 times and on the zero side alone **134** times. The other
  318 tied. The two directions gave 62 vs 68 entering and 72 vs 66
  leaving a buzz-positive minute. Keeping the first available disjoint
  pairs gave 87 vs 89 with 200 ties. No independence assumed.
- **Timing and influence.** Error rose for all eight recipients. Dropping
  one experiment left .00152–.00211 excess error. Dropping one clock
  hour left .00145–.00211. In 1,755 of 1,999 rotations of the unexpected part
  of the flag within recipient and hour, saving was at least as good
  (add-one tail .878). Rotations preserve local ordering cyclically
  but can disrupt trends. These are sensitivity checks on four
  pairs, with repeated measurements and overlapping histories.
- **Clock and motion.** Shifting A by −20 or +20 s gave excess errors
  of .00150 and .00144. Excluding cases with one measure already rising
  in the previous minute left 1,661 forecasts and .00120 excess error.
  Excluding exact ties left 2,607 and .00179 excess. Using only each
  tag's first continuous baseline block left 1,647 and .00195 excess.
  The last two checks and disjoint pairing followed the transfer.
- **Adjustment size.** Replace .25 by w. With e the observed indicator
  of one rise minus its baseline probability and s the smallest cell
  times the unexpected part of the flag, the saving is
  `4 w s e − 4 w² s²`. The average linear coefficient was negative
  in **every** pair, so the best w in [0,1] was zero even in hindsight.
  Reversing the rule scored .69269 overall but lost on pairs 1 and 9
  and still trailed B's own history.

## Evidence and limits

[Earlier deployments](../../SOURCES.md#s148m-norwegian-minute-records)
overlap [T-95](shared-foraging.md) and #148. We used recording times
with the [2017 cutoffs](../../SOURCES.md#s101t-paired-tag-times).
Of 6,895 minutes, 2,917 failed B history or period checks, 1,827 were
shallow, 403 lacked A coverage and three lacked follow-up.
Holding out each deployment group in turn gave 1,745 forecasts,
.72392 → .72512. Only the July 5–6, 2017 pair improved, by .000053.
We kept the rule and added the B-only update and adjacent comparison
before transfer.

The [2019 field team](../../SOURCES.md#s160w-norway-2019-paired-tags)
used photo-identification and separate tags. Their analysts identified
wearer clicks by listening and inspecting spectrograms and used pitch
cycles to detect strokes. We relied on these assignments. We excluded
the retagged animal and failed pressure record and used the study's
baseline mask, which can include post-exposure minutes. Of 8,774
minutes, we excluded in order 1,796 for B history or period, 2,359 for
depth, 1,907 for A coverage, and 13 for follow-up or period.
A's 2,699 distinct cue minutes ended 66.2–113.8 s before prediction.

Codex chose and ran the test. A [second calculation](../../experiments/buzz_combinations_check.py)
paired forward from A and reproduced every selection and primary
score within 1e−10. It used another reader for measurements, sharing
R row names and the baseline mask. The records overlap
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163).
This checks arithmetic on reused observations.

The minute tables cannot resolve echoes, travel time, exact movement
onset, distance between whales or hearing. Shared prey, dive cycles
and external noise remain plausible influences. Retire this particular
rule. A decisive new test would pair verified click arrivals with
continuous three-dimensional tracks and prey measurements on new
days, checking whether the recipient changed course before the sound.
