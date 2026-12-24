# T-1755 · Does a hunting whale fall silent while a companion clicks?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#1755](https://github.com/DenisSergeevitch/whales2human/pull/1755) · 22 December 2026 · [Plan, committed before the score](../../experiments/one-sonar/plan.md) · [Output](../../experiments/one-sonar/output.txt) · [Replay](../../experiments/one-sonar/README.md)

**No sign of it.** A whale could rest its own sonar and use the echoes of its companion's clicks. Then both would be silent at once less often than by chance. They were not: 1.09 times chance as planned, and 1.07 to 1.11 when chance keeps the phase of the dive.

**Whether they fall silent *together* is inconclusive. The plan's reading "silent together" (p = .016) is withdrawn.** Its chance level rolled one record by minutes and ignored that companions dive in step. That alone can give such a result. @RenatBogdanov made this objection in [review](https://github.com/DenisSergeevitch/whales2human/pull/1755), and it is right. The first version of this page named the fault but still led with the planned reading.

This is exploratory. All nine dates had been used for other questions.

## The idea

A hunting sperm whale clicks once or twice a second and listens for echoes. A companion close by hears them too. We asked, second by second, whether one whale's silences fall where the other clicks.

The nearest work is [T-1255](neighbour-clicks.md): on untagged whales, pauses did not start more or less often within 10 s after a neighbour's pause (0.87 to 1.03). It read its run as inconclusive. Here the whales were tagged together, and the whole time with both silent counts. [T-1229](../current/companion-stop.md) asks about the end of a dive, not about silences within it.

## Result

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), 86 stretches of joint hunting, 14 pairs, nine dates. A whale is silent in a gap of 5 s or more between its clicks. Chance comes from rolling one record by 1 to 5 minutes, as planned. **This does not keep the phase of the dive, so read the ratios as a description and not the p values.**

| | Both silent, s | By chance, s | Ratio (95%) | p high |
| --- | ---: | ---: | ---: | ---: |
| **Near pairs, mean over dates** | 3,711 | 3,258 | **1.09 (1.00–1.18)** | .016, not valid |
| Three dates whose lists hold feeding buzzes | 2,201 | 1,760 | 1.35 (1.14–1.59) | .0001 |
| The other six dates | 1,510 | 1,497 | 0.98 (0.89–1.08) | .61 |
| Pairs 5 to 54 km apart, two dates | 960 | 1,007 | 0.80 (0.64–0.98) | .996 |

- **Without any one date** the ratio is 1.01 to 1.12. The 1.01 is without 2021.
- **The far pairs failed as a control.** They should give 1. A recount traced the 0.80 to a single stretch: the other twelve give 1.03. So this row says nothing.
- **Six of the nine dates list no fast clicks.** There a gap may be a feeding buzz and no silence.

## Chance that keeps the phase of the dive

*Added in review, after the score.* The companion's silences were replaced by those of its **other dives** on that date, at the same time since the dive began or before it ended ([code](../../experiments/one-sonar/phase.py), [output](../../experiments/one-sonar/phase-output.txt)). Made-up whales that only dive in step then give 1.00, with 1 to 2% false calls.

| Near pairs | Ratio (95%) | p high | Without any one date |
| --- | ---: | ---: | ---: |
| Same time since the dive began | 1.11 (1.00–1.22) | .023 | 1.02 to 1.14 |
| **Same time before the dive ended** | **1.07 (0.97–1.18)** | **.062** | 1.00 to 1.09 |

- **"Silent together" does not hold.** Matched to the end of the dive, where the long silences are, it misses the limit, and without 2021 it is 1.00.
- **Taking turns is still not seen.** If a fifth of the silences that meet were dropped, this test would give about 0.91. Both lower limits are above that.

## Where the excess sits

All of this was found after the score ([checks](../../experiments/one-sonar/checks-output.txt), [recount](../../experiments/one-sonar/recount-check.txt)).

| Near pairs | Ratio (95%) |
| --- | ---: |
| Without the last 5 minutes of each stretch | 0.99 (0.92–1.07) |
| Without 3 minutes at both ends (recount) | 1.01, p .38 |
| Only silences up to 30 s | 1.01 (0.94–1.10) |
| Without one stretch of 2021 (recount) | 1.02, p .25 |

- **The eight longest silences of both whales all fall in the last five minutes of a joint hunt.** The longest, 124 s in 2021, ends about 22 s before the hunt does.
- **Companions dive in step** ([T-1351](../current/hunt-together.md)). The ends of their dives meet, and so do the silences there.
- One of the three dates with buzzes, 2019, was a naval sonar experiment. Sonar can silence both.

## A trap for tests on pairs

**Rolling a record by a few minutes does not keep the phase of the dive.** In the recount, made-up whales that ignore each other but dive in step gave 1.06 and a false "together" in 9 of 25 worlds. Our own simulations rolled one record away first and could not show this. Whales of *different dates* set side by side do not show it either: they gave 1.00, with 3 to 4% false calls, because they do not dive in step.

The cure is to compare with other dives of the same whale at the same time from the start and from the end, as [above](#chance-that-keeps-the-phase-of-the-dive).

## What this does not show

- **Small effects stay open.** We planted turn-taking in 20% and 40% of silences only. Less than that may be missed.
- **Nobody measured how far apart the whales were.** Echoes may only be of use very close by.
- **Silence is read from a list of clicks.** A stray click of the companion in the list would hide a silence and push the ratio up.
- Six of the nine dates are from Dominica. Habits elsewhere may differ.

## Checks

- **Independent recount.** Another agent wrote [a program](../../experiments/one-sonar/recount.py) from the plan and gets 1.089 (1.00–1.19), p .015, and the same reading. It counts 3,728 s where we count 3,711, probably because the seconds left out around shared clicks are rounded another way. It reused the clocks, dives and rule for shared clicks of T-1229, as we did, so an error there would be common to both.
- **The reading depends on small choices.** Counting only usual clicks (1.07, p .037) or gaps of 3 s (1.07, p .031) turns it into "no turn-taking of 20% or more". No choice gives turn-taking.
- Plan and scorer were committed locally before the score and published after it.

## Next decisive test

Pairs with a measured distance, compared within a few hundred metres and beyond a kilometre, at the same time since the dive began. If echoes are shared, silences should avoid each other only when the whales are close.

## Sources

Click times: Marques and the tag teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), local analysis only, no rows published. Clocks, dives and the rule for shared clicks: @gulldan, [#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229), with the list of pairs of [#1351](https://github.com/DenisSergeevitch/whales2human/pull/1351). The clock skip of sw15_091a: @lazarevtill, [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
