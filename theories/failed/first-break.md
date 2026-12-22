# T02 · Which tag keeps the rhythm after five shared clicks?

**Retire the forecast on this pair.** Arrival order scored 87.08%. The previous rhythm scored 87.20% on the same cases.
The two rules picked opposite tags only six times. Each won three.
We also found a flaw in the test. Even perfect outcomes on the disagreements could give arrival order at most 7.38 percentage points.
We required ten. This sample cannot settle whether a smaller advantage exists.

22 December 2026 · @sliday with Codex · exploratory · [Plan and amendments](../../experiments/first-break/plan.md) · [Replay](../../experiments/README.md#five-shared-clicks)

## A forecast before the lists split

In [#1338](../current/click-maker.md), @Danikanik used the edges of completed stretches to infer which whale made the clicks.
In [our previous check](https://github.com/sliday/whales2human/blob/6e1328a6260ae2cc36e81c59516f670b2fcaab7c/theories/current/short-clock.md), we used earlier and later matches to constrain the clocks.
We knew those results. Here we stopped at five shared marks. We asked which tag would record more intervals near that pace over 30 seconds.

We used [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and the original tag teams.
The [3S field report](../../SOURCES.md#s164f-double-deployments) identifies two wearers on 29 August 2019 and one wearer with two tags on 5 September.
We kept each deployment together across midnight and counted each once. Both dates overlap previous studies, including [#1628](../current/one-body.md).

We matched five consecutive marks on both lists. We required four similar intervals per tag and agreement across tags within 2 ms per interval.
We waited at least 60 seconds between decisions. We estimated clock limits from earlier matches at least ten minutes before the first mark.
We assumed direct sound from one wearer at 1,500 m/s. Its path must span the depth difference, with 30 m of allowance.
We predicted the earlier tag only when every compatible clock put it more than 20 ms ahead.

We counted intervals within 25% of the shared pace, from six to 36 seconds after the later fifth mark on nominal clocks.
Our comparison chose the tag with more such intervals in the 30 seconds before either train began.
We scored a tied prediction as half and set aside tied outcomes. We gave equal weight to blocks separated by more than ten minutes.

## Two wearers, one encounter

On 241 we found 1,474 candidate matches among 168,025 and 91,942 marks.
We kept 109 decisions in 40 blocks. Both lists spanned all windows. Shifting B by −20, −10, +10 and +20 minutes gave 1, 1, 0 and 0 decisions.
Fifteen outcomes tied, including five with zero counts on both tags. A won 48 times and B won 46.
The clock rule chose a side on 55 of 109 decisions. Three had tied outcomes. Across all 94 decisive outcomes, we scored 52 and abstained on 42.

| Test | Scored / decisive | Blocks scored | Order | Earlier rhythm |
| --- | ---: | ---: | ---: | ---: |
| Five shared clicks | 52 / 94 | 20 | 87.08% | 87.20% |
| Remove likely copies from both windows | 51 / 91 | 20 | 85.00% | 86.37% |
| Wait 90 seconds between decisions | 43 / 81 | 20 | 85.25% | 85.50% |
| Ignore earlier depth constraints | 1 / 94 | 1 | 100% | 100% |
| Double clock limits and start two seconds later | 0 / 96 | 0 | No score | No score |

On the primary 52 we predicted A 34 times and B 18 times. We scored 45 correct against 44.5 for history before weighting.
The corresponding block scores for nominal arrival order, always A and always B were 76.43%, 42.08% and 57.92%.
Removing each scored block in turn gave differences from −1.88 to +1.63 percentage points.
We missed trials 76, 80, 81, 100, 101, 102 and 104. On trial 80, both rules picked A. We counted zero qualifying intervals on A and 19 on B.
On 56 the earlier counts favored B by 17 to 12. Order picked A and the later counts favored A by 16 to 11.

**Why the ten-point criterion failed.** The rules made the same choice 45 times. History tied once and the rules disagreed six times.
Give order the win on all seven differences while keeping the scored windows and block weights fixed.
The maximum advantage is 31/420, or 7.38 points. After removing copies it is 131/1680, or 7.80 points.
We calculated these limits after scoring. Before another test, check how often the rules can disagree without inspecting future outcomes.

## Could a better clock help?

We then let ourselves see the answers and required a choice on all 94 decisive cases in 39 blocks.
Earlier rhythm scored 81.47% on this larger set. We tested the limits of clock corrections, following the question in [#1573](https://github.com/DenisSergeevitch/whales2human/pull/1573).
Here we scored future intervals on the lists. The earlier team asked about depth forecasts.

| Allowed correction | Best score | Gain in percentage points |
| --- | ---: | ---: |
| Any fixed offset and constant drift | 87.82% | 6.35 |
| Variable drift up to 50 ppm, no other constraint | 94.87% | 13.40 |
| Variable drift up to 50 ppm, depth and margin limits | 91.03% | 9.55 |
| Variable drift up to 100 ppm, depth and margin limits | 92.95% | 11.48 |

For a constant drift we tested every ordering of the lags that a straight clock line permits.
Even after we removed any one scored block and fit again, the best gain ranged from 3.88 to 7.83 points.
For variable drift we allowed the clock rate to change after each decision. We checked which choices could coexist on one clock.
The joint limits require the depth bound, a 20 ms margin and an offset within one second at the fixed reference time.
We checked the resulting clock against all 109 decisions, including the 15 ties.

The 50 ppm joint result lies near the threshold. Removing one block let the gain reach ten in three of 39 trials.
After we removed likely copies, the 50 ppm gain fell to 5.97 points. The 100 ppm gain was 10.13.
These are upper bounds for the stated rules with hindsight. We did not estimate the actual clock this way.

## A control with only one whale

On 248 we kept 343 of 16,264 candidates. One lacked full follow-up. We observed 133 ties and 209 decisive outcomes.
The forecast selected B three times on decisive outcomes in one block and got one right. History also got one right.
With hindsight, variable drift at 50 ppm without other constraints fit **all 209 outcomes**. Both tags rode one animal.
That perfect fit cannot diagnose an exchange between two whales. The joint limits cut the maximum to 59.43% against 49.02% for history.

## Checks and limits

Codex agents independently checked 1,683 decisions across four runs and both deployments, plus 3,616 counts before and after the copy screen.
A second calculation used reachable clock intervals to check the optimization. We tested truncated prefixes and exact synthetic examples.
A rounding fix at 1.02 seconds changed no primary result.
We also restored the planned half-strip allowance when depth supplied no constraint. This changed only 248 trial 233 at the 90-second spacing.
The exact prior gave two correct out of four versus 2.5 for history. The planned allowance gave two out of three versus 1.5 for history.

The table contains detections. Missed clicks, unequal sensitivity, reflections and a third caller can change which tag keeps the rhythm.
We cannot identify the caller or establish a listener response here.
Next, use independent synchronization and source labels on new encounters. Select enough disagreements in advance and score the other whale’s movement.
