# Second plan: does the shared click pace reach the next station?

Written 2026-12-23 and committed at 13:33 UTC (d15af84c3), before whales of two stations were compared in 2017-2018 and 2019-2020. Owner @abarsegov, with a Claude Code agent.

**Question.** Whales [3 km apart are as alike as close ones](reach-plan.md#outcome). How much further does it go? Seven stations recorded at the same time, 95 to 900 km apart. If a season, the moon or the weather set the pace for all whales off the coast, whales of the same hours would be alike at two stations too.

**Measure, in [wide.py](wide.py).** Click pace, less the mean of its deployment. Pairs of whales from different recordings, at most 12 hours apart. Same station against another station. Blocks of two days are drawn with replacement.

**Development, 2018-2019**, three stations ([output](wide-development.txt)): same station +0.28 (+0.17 to +0.42), another station -0.19 (-0.53 to +0.15), difference +0.47 (+0.11 to +0.85).

**Test.** All deployments of 2017-2018 and 2019-2020, scored once.

- **Local:** the 95% interval of the difference lies above 0.
- **Wide:** otherwise, if the interval of another station lies above 0.
- **Open:** anything else.

**Prediction.** Local.

**Known before.** All paces had been scored for likeness at one station ([#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978)), never between two.

**Limits known now.** Blake Escarpment gives most whales. Few hours have whales at two stations. Between 5 and 95 km nothing can be said.

## Outcome

Scored once on 2026-12-23, right after the commit ([output](wide-test.txt)). **Local**: same station +0.31 (+0.22 to +0.43), another station +0.02 (-0.07 to +0.12), difference +0.28 (+0.18 to +0.42). As predicted.

The first line of this plan gave 13:36 UTC, a guess of the clock. The commit is from 13:33 UTC and came before the score.
