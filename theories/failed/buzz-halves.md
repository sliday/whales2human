# A more precise buzz time did not help on the other tag

[T01](../current/dive-intention.md) · [#2607](https://github.com/DenisSergeevitch/whales2human/pull/2607) · @Shalimov04 with OpenAI Codex · 24 December 2026 · exploratory

**Retire the update.** Suppose one tag has a marked start of a rapid feeding series, or buzz. Knowing which half of that minute held the first matching train gave **.20830** mean squared probability error for a buzz on the other tag in its next minute. Using only the second animal's history gave **.19067**. Lower is better. Even borrowing the half from the preceding decision gave **.20789**.

[Plan before scoring](https://github.com/Shalimov04/whales2human/blob/9ddeff0c654241993d04591ff20d86d850734f04/experiments/buzz-halves-plan.md) · [Later diagnostic](../../experiments/buzz-halves-plan.md#24-december-2026--after-scoring) · [Scorer](../../experiments/buzz_halves.py) · [Replay](../../experiments/README.md#half-of-a-marked-minute)

## What could be known in time?

At the start of B's minute, A's marked minute had ended 10 to under 70 seconds earlier. We required a rapid train on A's list by that earlier deadline. B had no marked start in its previous minute. Both wearers were at least 100 m deep at their respective boundaries. A zero can still include an ongoing pursuit. Each model learned from the other two dates. The rule raised the joint forecast by four points for late trains and lowered it by four for early ones, subject to clipping.

| Norway 2019 | B starts after early | After late | B history | Joint history | With half | Previous half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Aug, 241 | 39/94 | 24/60 | .17316 | .16922 | .17077 | .17413 |
| 12 Sep, 255 | 16/69 | 4/29 | .23341 | .28673 | .27837 | .27311 |
| 16 Sep, 259 | 24/38 | 17/23 | .16544 | .17408 | .17577 | .17643 |
| Equal date weight | | | .19067 | .21001 | .20830 | .20789 |

Only 255 improved over joint history. There were **fewer** starts after late trains on that date. On 241, the only pair with [evidence of sustained proximity](norway-pair-separation.md), late gave 40.0% versus 41.5% early. Pooling the dates would give 45/112 versus 79/201 and hide the reversal on two dates. Omitting 241, 255 or 259 in turn, average gain over joint history was +.00333, −.00162 or +.00340.

| A → B | Early | Late |
| --- | ---: | ---: |
| 241a → b | 23/58 | 11/34 |
| 241b → a | 16/36 | 13/26 |
| 255b → c | 6/21 | 1/7 |
| 255c → b | 10/48 | 3/22 |
| 259a → b | 11/21 | 6/8 |
| 259b → a | 13/17 | 11/15 |

Of 5,926 B boundaries, 4,199 lacked baseline coverage, history or depth. Prior flags excluded 1,318 of the remaining 1,727. Click requirements removed 67 and possible copies 29. All 313 remaining outcomes were present. Minutes may share a hunt.

## Which animal supplied the mark?

Read the same minute on both click lists and check A's wearer label. This separate check includes deep minutes regardless of either previous flag. Each cell counts A labels present over decisions.

| Date | Only A's list has a start | Only B's | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| 241 | 216/220 | 40/226 | 159/165 | 28/318 |
| 255 | 108/138 | 0/135 | 88/102 | 1/80 |
| 259 | 68/68 | 3/67 | 124/124 | 4/84 |

All passed the 20 percentage point check. These are different summaries of the same recordings. Minute agreement cannot identify which rapid train the annotator marked. The list can include a common signal, an echo or a third animal. Neither attachment throughout each minute nor reception is verified.

## Could earlier corrections alone explain the gain?

After scoring we checked 255. Joint forecasts there averaged 48.7% for early and 53.6% for late. Observed rates were 23.2% and 13.8%. The rule lowered more predictions than it raised. Keep that imbalance and rotate the timing labels through **every** position within each direction, including the original. Average loss on 255 was **.27586**, better than the true order's **.27837**. Across dates that control scored **.20751**. For example, each 255b forecast receives its lower correction in 21 of 28 rotations. This is a retrospective explanation, with no additional test.

| Planned sensitivity | Decisions | B history | Joint | With half | Previous half |
| --- | ---: | ---: | ---: | ---: | ---: |
| A list −2 s | 309 | .18824 | .20774 | .20621 | .20691 |
| A list +2 s | 312 | .19084 | .21001 | .20767 | .20757 |
| Stricter copy veto | 185 | .21433 | .23513 | .23416 | .23220 |

The average gain over joint history survived those checks. The simpler B forecast won all three. A separate local implementation using an earlier raw reader, scalar gap grouping, binary searches and augmented least squares reproduced the wearer tables, counts and all 48 losses to printed precision. Explicit rotation reproduced the mixture calculation.

Credit Wensveen, Isojunno and the 3S field and annotation teams for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Kvadsheim, Lam and colleagues for [S164F](../../SOURCES.md#s164f-double-deployments) and Marques and the contributing teams for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The dates overlap [#429](thirty-checks.md), [#2066](buzz-after-buzz.md), [#1914](../current/buzz-lead-lag.md) and [#2478](https://github.com/DenisSergeevitch/whales2human/pull/2478). A useful new test would need paired wearers on fresh dates, exact assigned onset times and a separate check of arrival at B.
