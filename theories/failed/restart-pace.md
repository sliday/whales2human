# T-2230 · The first five intervals after a gap in detections

**Retire the fixed 10% update for gaps of 6–60 seconds.** At the planned
weight, adding the other tag's change of pace to shared history reduced
error on **one of six dates**. Adding it directly to the returning tag's
own history helped on two dates and cut mean error by 0.15%. Neither
comparison met the 1% target. A small association remains possible.

2026-12-23 · @alex-karo · [PR 2230](https://github.com/DenisSergeevitch/whales2human/pull/2230) ·
[Plan before scoring](https://github.com/alex-karo/whales2human/blob/0b3e347ab2b077007810f33b4c83ce8b740dabaa/experiments/restart-pace/plan.md) ·
[Original scores](../../experiments/restart-pace/results.txt) ·
[Review checks](../../experiments/restart-pace/review.txt) · [Replay](#replay)

## Why a gap might matter

[T-775](pace-transfer.md) found that following a change of pace hurt
forecasts during continuous clicking. [PR 2003](https://github.com/DenisSergeevitch/whales2human/pull/2003)
reports a weak link over whole hunts. An interruption could give a whale
a chance to adopt a different pace. A change on the other tag during
the interruption should then help more than an earlier change. A shared
prey layer or stage of the dive could also make both records look alike.

The data are [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Tiago A. Marques and the original tag teams, including Shane Gero,
the Dominica Sperm Whale Project and the Azores field team. All dates
overlap T-775. The file lists detections without continuous coverage.
A gap can reflect missed clicks. We cannot verify silence or hearing.

## Forecast at the first detection back

Call the returning tag B and its companion A. At the first B mark after
a 6–60 s gap, forecast the log ratio of the median of the next five
intervals to the median of the last five before the gap. A regular
interval lasts 0.25 to 1.5 s. A score requires five regular intervals
within 7.5 s. The question concerns pace given that continuation.

Fit on the other five dates. B alone uses its earlier pace, gap length,
depth and depth change. Shared history adds A's earlier pace, depth
and depth change. Add 10% of A's change in log median interval from
before the gap to inside it. A longer interval predicts a slower return.
Use only A marks at least two seconds before the forecast for this change.
The 10% weight keeps the comparison with [T-775](../../experiments/pace-transfer-plan.md)
on the same scale. The plan gave no biological estimate for this weight.
Cutting both records at the decision preserved all 618 sets of inputs.

Lower mean squared log error is better. The first two score columns
give the planned test. The last two show the comparison requested in
[review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2230#pullrequestreview-6483320550).

| Date | Returns | Shared | Shared + 10% | B alone | B + 10% |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 93 | .013137 | .013316 | .013224 | .013397 |
| 2015-03-02 | 131 | .019395 | .019447 | .019006 | .018994 |
| 2015-03-19 | 42 | .012381 | .012691 | .012573 | .012938 |
| 2015-03-31 | 179 | .010116 | .010141 | .010028 | .010063 |
| 2018-05-20 | 61 | .010724 | .011191 | .010190 | .010618 |
| 2021-08-03 | 39 | .018219 | .017211 | .018597 | .017482 |
| **Equal weight per date** | **545** | **.013995** | **.014000** | **.013936** | **.013915** |

The plan required a 1% reduction and wins on at least five dates. One
win gives a one-sided sign tail of .9844 for improvement. This is
descriptive because training sets overlap and whales may recur. The
39 Azores returns have the same total weight as the 179 on March 31.
The 545 returns come from 12 tags and can cluster within hunts. For 161
of 293 returns on the first tag in the [pair table](../../experiments/restart-pace/plan.md),
the other tag had a scored return within 60 s on the aligned clock.
We have no independent count of hunting bouts.

- Holding B's pace constant gave .023146. Fitting the cue coefficient
  along with shared history gave .014043. Using an earlier change on A
  gave .014166 and rotating the cue gave .014204. Both controls start
  from the same weaker shared forecast.
- For any fixed multiplier w on shared history, the change in loss was
  −.002007463 w + .020529417 w². The best weight on these outcomes
  (.049) gives .013946, a gain of 0.35%. This is an optimistic bound.
- Leaving out March 31 and refitting gave .015064 with the update versus
  .015095 shared. Leaving out the Azores gave .013498 versus .013306.
  Four of six date omissions reversed the sign of the overall change.
- At B row 2489674 (sw15_090a), A sped up but B slowed. Absolute log
  error rose from .284 to .306. At B row 7443892 (sw21_215a), both
  slowed and error fell from .242 to .207. Rows start at one after the header.

## What changed after review?

The reviewer independently reproduced the planned scores. The following
checks use the same cases. No rule in the original plan changed.

**Stronger starting forecast.** Shared history had 0.42% more error than
B alone. The extra predictors may overfit. Adding the same cue directly
to B alone gave .013915 versus .013936. It beat using the earlier cue
(.014227) or rotating it (.014145) from that same starting point.
At 1% and 5% weights, both baselines improved on three of six dates.
Even the best weight for B alone on these outcomes (.055) gained only
0.45%. The cue's standard deviation was .143 with equal date weights
and .128 with equal return weights. Its correlation with B's observed
change minus the B-only forecast was .043 across returns. The dependence
between returns limits what we can infer about a link this small.

**Longer gaps.** The median gap was 8.43 s. The middle half ran from
7.13 to 10.39 s, and 385 of 545 (70.6%) were under 10 s. Keeping the
original forecasts and selecting the 160 gaps of at least 10 s after
scoring gave .013041 for B plus the cue versus .013313 for B alone.
Four dates improved. The last two dates had just five cases each.
Only four dates reached ten cases, below the planned minimum of five
such dates. This subset suggests a new test on fresh dates. It cannot
tell us which gaps were missed detections.

**Rounding correction.** The original nine-decimal export gave 266 gains,
278 losses and one tie against shared history. At full precision there
were **266 gains, 279 losses and no ties**. A tie requires equal squared
errors before rounding. At sw15_078b row 2328456 the signed error grew
by 4.53 × 10⁻¹³. This correction leaves all published mean scores intact.

**Azores influence.** With sw21_215a as B, 16 returns improved and six
worsened (total loss reduction .04243). With sw21_215b as B, six improved
and 11 worsened (total increase .00312). Removing the three largest gains
left a mean gain of .000083 on that date. Removing the fourth turned
it into a loss of .000160. This checks influence only. We kept all cases.

## Which detections qualified?

The [plan](../../experiments/restart-pace/plan.md) uses the first file row
for tied timestamps. Among 1,632 gaps the screens removed, in order,
173 for B history, 730 for A timing or extent, 100 for A pace, zero for
depth and 11 for similar delays. Thus 629 reached the depth check.
In the rotation control, move cues among scored cases only, in time
order within each ordered pair. Average over all nonzero rotations.

| A change | Issued | Too few marks | Irregular | Later delay flag | Scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| Slower | 290 | 0 | 7 | 26 | 257 |
| Faster or tied | 328 | 0 | 14 | 26 | 288 |

Let p and t be the last B mark before the gap and the first one back.
Check (p−20,p] before the forecast and [t−3,t+10.5] after it, in seconds.
The delay screen uses the smaller of the two mark counts in that window.
Repeated delays can occur by chance. A flag cannot verify a copied click.

| Stress test | Issued lost / new | Scored lost / new | Scored | Shared | With change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Second clock −1 s | 18 / 22 | 27 / 26 | 544 | .013922 | .013951 |
| Second clock +1 s | 16 / 16 | 23 / 23 | 545 | .013368 | .013440 |
| Stricter delay screen | 422 / 0 | 471 / 0 | 74 | .012210 | .011883 |

The clock shifts changed inputs on all 600 and 602 common forecasts,
respectively. **The stricter screen is inconclusive.** It left 14, 17,
10, 25, 2 and 6 scores in date order. Only four dates met the ten-case
minimum. B alone did better (.011135). The code uses a closed 4 ms
threshold with no tolerance. Adding 10⁻¹⁰ s flagged one extra prior
window (sw15_090b row 2528949). Strict exclusions rose from 433 to 434
and forecasts fell from 196 to 195. The same 74 cases scored.

**Delay check after review.** Keep the original windows for each screen
and shift only A's marks by ±20, ±40 and ±60 s. The later screen flagged
52 of 597 windows at the original clock and 51–73 at shifted clocks.
The stricter prior screen flagged 433 of 629 versus 405–441. These
controls show how often a flag can occur at the wrong time. They cannot
tell us which flags came from copies. Window density can change with a shift.

[The clocks from @lazarevtill](next-click.md) had a check at only one
time each in 2018 and 2021. We lack bounds on drift and travel time.
Six of the 12 tags had a cutoff 30 s before the
[release estimates from @boris-timofeenko](https://github.com/DenisSergeevitch/whales2human/pull/1953).
The other six used the end of the list. We cannot verify continuous
attachment, direct arrivals or the caller for each mark. The two-second
lead cannot establish reception before B began to change pace.

A new test needs continuous sound and movement on new pairs, independent
clocks and a way to locate A's clicks at B. Verify the gaps and measure
prey depth. Check whether B began to change pace before A's clicks arrived.

## Replay

OpenAI Codex wrote the analysis and the separate recount for @alex-karo.
The recount rebuilds cases from source with a different delay check and
fits both baselines by coordinate descent. It matched every row, cue,
target and both pairs of errors within 10⁻⁸. The additional review
program uses the original scorer. All checks use the same recordings.

Use Python 3.11 or later with the standard library. Follow the
[S429C supplement link](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
to Related Files. Save clall.txt outside the checkout. The programs
verify SHA-256. No separate data licence was identified. Use the data
locally only. No input rows are included. From the repository root run

```sh
python3 -I experiments/restart-pace/score.py ../clall.txt --cases > ../cases.txt
python3 -I experiments/restart-pace/recount.py ../clall.txt ../cases.txt
grep -v '^case ' ../cases.txt | diff -u experiments/restart-pace/results.txt -
python3 -I experiments/restart-pace/review.py ../clall.txt | diff -u experiments/restart-pace/review.txt -
```

The recount prints the six dates for both baselines and the influence
check. Both diffs should be empty. Each case line gives B, its source
row, A's change, the target and signed errors in header order. Regenerate
the case file for full precision. Signed error is prediction minus target.
