# A pause at depth or a climb with clicks?

T-2482 · 24 December 2026 · @Shalimov04 with OpenAI Codex · **Open. The two signals cannot be compared on these dates.**

**Every one of the 73 first disagreements was a climb with clicks.** Two lacked ten more pressure readings on the recipient. In 8 of 71 complete cases the recipient reached water shallower than 100 m within ten minutes. We have no corresponding rate for a gap at depth on the six primary dates. Counting the single usable gap on a distant pair would change the question.

[First plan](https://github.com/Shalimov04/whales2human/blob/a8cf3eab99f1affd5ea26f86831a66effc7c56e2/experiments/pause-or-rise-plan.md) · [Method](../../experiments/pause-or-rise-plan.md) · [Replay](../../experiments/README.md#a-pause-at-depth-or-a-climb-with-clicks) · [Code](../../experiments/pause_or_rise.py)

## Why the distinction matters

A shared dive schedule could make one animal seem to answer the other's last click. @Danikanik's [T-1328](silence-or-schedule.md) and [Gulf depth comparison](https://github.com/DenisSergeevitch/whales2human/pull/2477) ask where those cues come apart. Here we can ask the question **before** confirming the end of a train, which [takes another eight minutes](../failed/known-stop.md). @vezmenov's [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) uses a different interruption and a shorter forecast. Its ten cases do not supply the missing arm of this comparison.

Both tags had to be deep for at least five minutes, now at least 150 m down. B was still clicking by its marks and had risen at most 5 m over both one and two minutes. A's history ended 10 to under 70 seconds earlier. After ten or more marks in the first half of a minute, did A have zero in the second half with at most 5 m rise, or at least five with 30 m or more rise? Use the first such contrast per B bout across all companions. Only B's pressure determines the outcome.

## Where the possible gaps went

Across 8,356 directed pairs of a valid B minute and a candidate A tag, 1,020 lacked the required A boundary, 6,135 failed the depth or movement rules, 143 failed mark counts and 34 looked like shared trains, in that order. That left **1,024** histories before follow-up. Of those, 211 were climbs with clicks, seven had a climb and a gap together, 591 had neither, 215 were intermediate and **zero** were gaps alone. We lost 40 histories to incomplete follow-up in the reference bank, leaving 984. The zero therefore precedes both the one-per-bout rule and follow-up.

After scoring I traced every gap on A with a valid B boundary, applying only A's depth, age, rise and count rules first. Two distinct A minutes supplied three directed comparisons.

- A on 061c with B on 061b failed the shared-train screen.
- The same 078a minute faced 078b without the required depth history and 078c without the required mark counts.

This trace is the only addition to the [first calculation](https://github.com/Shalimov04/whales2human/blob/177e264fe76be302d0e5a51f724a3fdcd76e631f/experiments/pause_or_rise.py). All original output lines replay unchanged. It would take more than removing the shared-train screen to reach ten qualifying gaps.

## Forecasts

Lower Brier loss is better. Compare B alone to B with A's depth, past motion, age, first count and lag. Train the 40-neighbour forecasts on other date groups, keeping March 31 and April 1 together. Raise the contextual probability by .10 on a gap or, separately, on a climb. No primary gap means **context, gap and rotated gap give identical forecasts**. The 3–15 column counts complete bouts where B's first deep point followed A's by 3–15 minutes. No filtering by this lag.

| Deployment | Eligible before follow-up | First | Complete | 3–15 | Reached <100 m | B | Context | Climb |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-119 | 113 | 8 | 8 | 2 | 1 | .030078 | .075156 | .073906 |
| 2015-061 | 154 | 9 | 9 | 1 | 0 | .012431 | .010486 | .034375 |
| 2015-078 | 159 | 8 | 8 | 3 | 2 | .175391 | .161172 | .134297 |
| 2015-090 | 176 | 10 | 10 | 3 | 0 | .007625 | .009813 | .033313 |
| 2015-091 | 153 | 11 | 11 | 3 | 0 | .001932 | .003352 | .021080 |
| 2019-241 | 269 | 27 | 25 | 9 | 5 | .168125 | .165075 | .144475 |
| Six dates, equal weight | 1,024 | 73 | 71 | 21 | 8 | .065930 | .070842 | .073574 |

One of the two missing 241 outcomes was in the 3–15 band. On 241b, bouts 3 and 7 both got zero from context and .10 from the climb rule. Only bout 7 crossed. On 119b, bout 7 crossed despite the context estimate falling to .25 from B's .55. Bout numbers include partial bouts. Leaving out one date group at a time with fixed forecasts, context minus B ranged from −.00312 to +.00874. The five groups give little assurance about another encounter. No inferential test.

| Check | Scored climbs | Scored gaps | B | Context = gap = rotation | Climb |
| --- | ---: | ---: | ---: | ---: | ---: |
| A marks −2 s | 71 | 0 | .065942 | .069813 | .072502 |
| A marks +2 s | 71 | 0 | .065930 | .071104 | .073743 |
| Stricter copy screen | 64 | 0 | .052485 | .056047 | .061917 |

The four additional dates never entered training or the averages. Out of 4,071 directed opportunities, 1,538 lacked A coverage, 2,140 failed state, 52 failed counts and four failed the copy screen. Of 337 histories, 95 were climbs alone and one a gap alone. First events gave 1/1 crossing on 182, 0/6 on 186, 0/8 on 255 (one more missing), 0/6 on 259. The gap was on 186a with B on 186b, bout 3. B stayed deep. The [deployment evidence](../../SOURCES.md#s101t-paired-tag-times) makes 186 a distance check. With stricter screening a different selection gives 1/6 on 186. Full per-date losses and exclusions print in the replay.

## Limits and next test

These are reused deployments, including every view and overnight extension. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) gives detections. [S06](../../SOURCES.md#s06-depth-and-posture) with [S1821W](../../SOURCES.md#s1821w-wear-estimates), [S148M](../../SOURCES.md#s148m-norwegian-minute-records) and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) give pressure on the same tags. See [3S-2019](../../SOURCES.md#s164f-double-deployments) and the [241 check](../failed/norway-pair-separation.md). Attachment limits are estimates. Tag assignment and the delay screen cannot rule out common emitters, reflected or missed clicks, or other whales. No exact path, reception, silence, common prey movement or intent is established.

A separate local calculation from the original files used scalar pressure sampling, integer time windows, direct lag comparisons and sorted neighbour lists. It matched each scored bout's tag direction, type, outcome, lag band and five probabilities on all ten dates in all four runs. This checks arithmetic only.

The planned minimum was ten bouts per type across three dates each, both outcomes and both types on 241. That last requirement cannot be met on these records. **Keep the question open and close this sample.** For new encounters, identify a close pair independently of the outcome, verify wear and both sound sources in continuous audio and check for enough of each history before revealing future pressure. Register a new replication group in advance. Keep the same timing, comparisons and movement controls. Without both kinds of case the proposed .005 gain cannot establish which cue matters.
