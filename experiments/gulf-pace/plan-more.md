# Second plan: many more hours, because the first test will have too few whales

Written on 2026-12-24, about 03:20 UTC. Owner @abarsegov, with a Claude Code agent.

**What had been seen by then.** Of the first test ([plan](plan.md)) only numbers of whales: 90 at the Canyon in all 889 files of 2019, and 22 at the Slope in the first 413 of 941 files, against 355 in 321 files of the Canyon in 2018. Two whales at once on 5 days, and the first plan asks for 15. We checked that this is not a fault of the instrument: the four hydrophones agree on one angle as well as in 2018, but the sea was 1.7 times as loud and there were 2.7 times fewer clicks per hour. **No pace of 2019 has been compared with another one.** The first plan stands. It will be scored as written, and we expect "too few days".

**Recordings of this plan**

- the 636 files of the Canyon 2018 that had been left out when the question was shaped. The 321 first ones are in [`first-files.txt`](first-files.txt). They were drawn at random, so the new hours lie between the old ones. Nobody has searched them for this question. The search for clicks was running when this was written.
- both arrays of 2019, all files.

**New hours are not new encounters.** Groups stayed near the Canyon for days in July and September 2018. So there are two results:

1. **New hours:** everything above. New dives, partly of the same groups on the same days. A yes says that the first result was no accident of the draw. It is not an independent confirmation.
2. **New days:** only pairs that are 24 hours or more away from every pair of the first files, and all of 2019. Only this would be independent. With fewer than 15 such days it gets no vote.

**Predictions**, scored once by [`more.py`](more.py), whales, pairs, weights and draws of days as in the first plan. Each season and array has its own usual pace.

| | Prediction | It holds if |
| --- | --- | --- |
| A | Whales heard at once click at a similar pace | the likeness lies above 0, also without the heaviest day |
| B | They do not take up each other's changes from five minutes to the next | the likeness of the changes lies below +0.15 (first plan: +0.20, but there are more whales now) |
| C | The pace of the others tells something about a whale 15 minutes ahead beside its own past | their coefficient lies above 0 |

**We expect** A and B to hold in the new hours. A is nearly certain there, because the days are the same. **C is the question.** The first files gave +0.20 (0.04 to 0.28). Off Blake Escarpment the same forecast 5 to 10 minutes ahead gave nothing: -0.03 (-0.21 to 0.09) and -0.11 (-0.34 to 0.10), 156 and 77 whales.

**How exact?** The first files hold a third of the season. With three times the whales the interval of C should shrink from about ±0.12 to ±0.07, if as many days join. A true +0.20 would then be found nearly always, +0.10 in most cases.

**What C would and would not mean.** A yes is no sign that whales listen. The own past is measured with noise and leaves room for anything the whales share. A no on many hours would say that a whale's own clicks already hold all that its neighbours' pace could tell.

**Without a vote:** 5, 10 and 20 minutes ahead, and whether a change of one whale foretells the next change of the other in steps of 2 and 5 minutes. In the first files that was +0.10 (-0.17 to 0.23) and +0.10 (-0.10 to 0.28).

## Added on 2026-12-24, 05:07 UTC, still before any pace of the new hours was compared

- The 636 files hold 873 whales on 52 days. 615 of them were heard at once with another one, in 1,539 pairs on 25 days.
- **One more check, without a vote** ([`heard.py`](heard.py)). In a noisy hour clicks are lost, and lost clicks lengthen the intervals of every whale of that hour. That alone could make two paces look alike. In the first files it does not: with the share of lost clicks, the level and the noise taken off, the likeness stays at +0.40 ([output](heard-development.txt)).
- **05:27 UTC, all files searched.** 2019: 90 whales at the Canyon and 47 at the Slope, two at once on 5 days. So the first plan gets no verdict, as expected. Second plan: 1,598 pairs on 30 days in the new hours ([count](count-more.txt)). **New days: 12, too few for a vote.** So this plan can only say whether the result of the first files was an accident of the draw. [Power](power-more.txt) for the new hours with these whales, before the score.

## Added on 2026-12-24, after the score: what both plans left out

- `tracks.py` keeps only clicks that are louder at 2 to 3 kHz than at 4 to 4.7 kHz, to be rid of dolphins. The rule was in the program from the first commit, before any pace was compared, but no plan named it. What it does is in [`dolphins.py`](dolphins.py) and [its output](dolphins.txt).
