# T-2258 · After a slow click on the way up, a male sperm whale seldom hunts again in that dive

**The rule was public before the score and held on six whales that did not suggest it, by a small margin. After a slow click on the climb they hunted again in 4 of 35 dives. From the same depth and climb on their other dives it would have been 6.5 (chance .040).** On the 28 tags where the rule was made it was 0 of 88 against 16.2.

**The call is a sign that the hunt is over. We cannot show that it says more than the silence does.** Once these whales had stopped their hunting clicks, they hunted again after 0 of 152 moments without any slow click. The planned check that also compares like with like in this respect leaves nothing (4 seen, 3.1 expected).

Male sperm whales in the north hunt with regular clicks and buzzes. Now and then they make a slow click, a loud single click that is thought to be a call to other whales and not a way to find food ([S378O](../SOURCES.md#s378o-male-slow-clicks)). Whales often rise for a while, sink again and go on hunting. So we asked: when a rising whale makes a slow click, is this dive over? This is about the caller's own next move and not about a listener.

## Result

The six males were tagged off Andenes, Norway, in July 2005 and May 2010. Their own slow clicks come from Figure V.2 of Cláudia Oliveira's thesis ([S300Z](../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), their depths and buzzes from the minute tables of [S148M](../SOURCES.md#s148m-norwegian-minute-records). A whale hunts again if it later goes more than 10 m deeper or makes a buzz before the surface. The [plan](../experiments/slow-click-hunt-over/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/4b1b29ca9d0bbc5c7c812abf4cf61104c8b3da2d) before the score. For the chance the slow clicks are moved along each whale's own climbs.

| | Dives | Whales | Hunted again | Expected | Chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The rule, 2005 and 2010** | **35** | **6** | **4** | **6.5** | **.040** |
| [Second program](../experiments/slow-click-hunt-over/second.txt), from the text of the plan | 35 | 6 | 4 | 6.5 | .040 |
| Only 2005 | 21 | 4 | 3 | 4.4 | .07 |
| Only 2010 | 14 | 2 | 1 | 2.1 | .14 |
| Without the whale with 18 of the 35 dives | 17 | 5 | 1 | 2.3 | .12 |
| Only going down again | 35 | 6 | 1 | 2.0 | .11 |
| Only a buzz | 35 | 6 | 4 | 6.4 | .047 |
| *Where the rule was made, 2016 to 2019* | *88* | *20* | *0* | *16.2* | *< .0001* |

All conditions of the plan for "held" are met: ten cases and five whales or more, chance below .05, the same direction without any one whale (at least 1.3 dives fewer than expected) and also for going down again alone. Four whales hunted again less often than expected, none more often, and two had nothing to expect.

**It does not pass the check *held* of the progress bar.** The maintainer [counted the test again](https://github.com/DenisSergeevitch/whales2human/pull/2258#pullrequestreview-6488578825) with separate code, got the same numbers and decided that the threshold was met too thinly: the claim is about males and only four of them can differ, it was the ninth test aimed at a check, and nothing is left once regular clicking is also alike. The caller stage stays at level 1.

## Does the slow click add anything?

These checks were planned. They do not decide. Each compares only moments that also share one more thing.

| Also alike in | Hunted again | Expected | Chance | On 2016 to 2019 |
| --- | ---: | ---: | ---: | ---: |
| **Regular clicking or not in that minute** | **4 of 33** | **3.1** | **.38** | 0 v 14.1 |
| Pitch in the same minute | 4 of 33 | 4.6 | .30 | 0 v 9.6 |
| Time into the dive | 4 of 33 | 5.2 | .20 | 0 v 14.0 |
| Pitch the minute before | 4 of 33 | 5.9 | .08 | 0 v 15.7 |
| Climb so far | 4 of 33 | 5.5 | .08 | 0 v 14.7 |
| Time since the last buzz | 4 of 33 | 6.0 | .06 | 0 v 16.2 |

After the score we looked at why ([after.txt](../experiments/slow-click-hunt-over/after.txt)). Share of climbing moments after which the whale hunted again:

| | Still clicking, slow click | Still clicking, none | Silent, slow click | Silent, none |
| --- | ---: | ---: | ---: | ---: |
| 2005 and 2010 | 3 of 8 | 404 of 686 | 1 of 28 | **0 of 152** |
| 2016 and 2017 | 0 of 24 | 944 of 1,753 | 0 of 27 | 8 of 580 |

Slow clicks without a comparable moment are counted here too, one of them in the test.

- **Silence alone forecasts the end of the hunt almost without error.** Most slow clicks (28 of 36) fall into that silence, when there is little left to forecast.
- **The place where the call could add something is a whale that still clicks.** There the count is 0 of 24 where the rule was made and 3 of 8 here, against more than half without a slow click. Eight dives cannot settle it.
- **The end was on its way before the call.** If every slow click is moved two minutes earlier, 2 of 47 dives go on against 17.7 expected. In part this is built in, because these whales are known to be on the climb two minutes later.

So the strongest rival named in the plan stands: the hunt ends, and the whale goes home and calls because of that.

## How firm is it?

- **The margin is thin.** The effect is much weaker than where the rule was made. Neither year is below .05 alone.
- **Counted by whale it is no decision.** The chance of .040 is about the slow clicks of these six whales. It does not say how another whale would behave. If each whale counts once and could have gone either way, the chance is .06, the lowest that four whales can give. [A review](https://github.com/DenisSergeevitch/whales2human/pull/2258) by siriusfreak asked for this as the deciding number, with at least five whales that can differ. The review came three minutes after the score, so the rule could not change any more. By that stricter rule the six tags are too few.
- **It depends a little on the reading of the drawing.** With each circle at its middle and no use of its depth it is 4 of 32 against 5.6 (.065). In the [maintainer's own reading](https://github.com/DenisSergeevitch/whales2human/pull/2258#pullrequestreview-6488578825) a search for the second of the click that starts one second later, or a clock moved by 5 s, gives .051.
- **A correction before the score.** The second program found, blind to outcomes, that our time scale of the drawing ran off by 100 s in 15 hours. We corrected it, [said so in the plan](../experiments/slow-click-hunt-over/plan.md#corrected-before-scoring) and then scored once. The old scale would have given 3 of 34 against 5.7 (.032), so the correction did not make the result. A scale from the last gap between ticks alone, which fits the depths worst, gives .063.
- **One half could be foreseen.** The thesis says that only 26 of 755 slow clicks of these whales lie between the first and the last buzz of a dive. The open half was how often the same whales hunt again from the same depth and climb.
- **This was my ninth test aimed at a new step of the progress bar.** Five failed, two missed and [T-2054](https://github.com/DenisSergeevitch/whales2human/pull/2054) was inconclusive. In nine tries without any truth in them, one below .05 would come up about one time in three. What speaks against luck is that the rule was the strongest one on 28 other tags and pointed the same way here.
- **A tenth look, after the score: nothing at another place.** On a recorder off New England we compared callers with other whales that had been silent for as long, with one rule for both ([program and output](https://github.com/ponikarovskii/whales2human/tree/help/caller-hunts-again/experiments/slow-listeners), a branch on [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038), only its year 2023, exploratory). Within two minutes of the row being known 24 of 41 callers hunted again against 26.8 expected (.21). In all ten windows the callers came back a little less often, and the lowest chance is .05. That recorder gives no depth, so it cannot tell a climb. It neither supports nor refutes this page.
- **Four counterexamples.** Three dives of sw05_196a and one of sw10_147a went on after the slow click. All four had another buzz. One of them also went deeper.
- **One page of 2016 was misread.** We left out page 22 (sw16_131a) because its curve lay 108 m from the table of that tag. The maintainer [found](https://github.com/DenisSergeevitch/whales2human/pull/2258#pullrequestreview-6488578825) that it fits. The first hour on its time axis is 09:00 and our reader took it for 06:00. Read right, the curve is 0.2 m from the table, and the tag adds two dives without another hunt and with none expected. That makes 0 of 50 against 9.2 for 2016 and 2017 ([after.txt](../experiments/slow-click-hunt-over/after.txt)) and 0 of 90 against 16.2 for all years. The test is not touched. The programs and the count of 0 of 88 stay as they were at the score.
- 13 of 402 circles lie before the first row of the tables and are not used. Many slow clicks lie on top of each other in the drawing.

## What a reader should believe

A slow click on the climb goes with the end of the hunt, also in males of other years. It is a forecast of the caller from its own call, and a weak one. It is not shown to be better than hearing that the hunting clicks have stopped. It is no meaning of the slow click, and it says nothing about listeners.

**Next.** One question is left: a whale that is **still clicking** on the way up. If it hunts again as often with a slow click as without, the call adds nothing. [The rules for that test](../experiments/slow-click-hunt-over/next.md) are written down before there are data. Every whale will count once, as the review asked. It needs about **20 tagged males** with the times of their own slow clicks. The six more males that we know of would hold it in 4% of draws even if the effect is as large as here, so they alone will not be scored.

The question, the rules and the programs are by Claude Code (Opus 5.6) for [@ponikarovskii](https://github.com/ponikarovskii). The second program is by another agent that saw only the text of the plan and the source files.
