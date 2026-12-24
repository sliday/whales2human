# T-2212 · After a slow click on the way up, a male sperm whale goes straight to the surface

**The forecast failed. After a slow click on the climb, male whales off Norway came up at the same speed as on their other dives: 1.23 against 1.22 m/s, one-sided p .42.** On the tags of 2016 and 2017, where the rule was made, it had been 1.23 against 1.00 m/s. No progress check moves.

The question was about the caller's own next move. A slow click is a loud single click of male sperm whales, thought to be a call and not a way to find food ([S378O](../../SOURCES.md#s378o-male-slow-clicks)). If a climbing whale makes one, does it reach the surface sooner than on its other dives from the same depth at the same climb speed? Depth, regular clicks, buzzes and slow clicks come from the printed plots of a Norwegian report ([S300F](../../SOURCES.md#s300f-norwegian-depth-plots)). The rule was set on 16 tags of 2016 and 2017 and scored once on 13 tags of 2019. The [plan](../../experiments/slow-click-climb/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/1d3f7a991b21045d2b02258e9559c4d2abc76ba3) before any call mark of 2019 was printed or counted.

## Result

Mean climb is the depth at the moment divided by the time to the surface, stops included. Each slow click is compared with the closest second of each other dive of the same whale. The chance comes from putting the slow click in any of these dives at random.

| | Climbs with a slow click | Whales | Mean climb, m/s | Other dives | One-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **2019, as planned** | **28** | **8** | **1.23** | **1.22** | **.42** |
| Same, [second program](../../experiments/slow-click-climb/second.txt) from the text of the plan | 28 | 8 | 1.23 | 1.21 | .41 |
| Also as long into the dive and after a buzz | 28 | 8 | 1.23 | 1.22 | .43 |
| Also clicking or not | 26 | 8 | 1.22 | 1.18 | .32 |
| Depth within 10%, speed within 0.2 m/s | 26 | 8 | 1.24 | 1.21 | .35 |
| Outside sound sessions | 22 | 8 | 1.16 | 1.18 | .63 |
| Without slow clicks that stand on two tags | 27 | 8 | 1.24 | 1.21 | .36 |
| *2016 and 2017, where the rule was made* | *30* | *7* | *1.23* | *1.00* | *.0001* |

The match was good: 317 and 321 m deep, climbing at 1.39 and 1.44 m/s, 3.9 and 4.1 minutes after the last buzz. One more climb with a slow click had no two other dives to compare. Five whales were faster than on their other dives and three slower ([all numbers](../../experiments/slow-click-climb/test.txt)). Regular clicking was over within 30 s in 39% against 40% (p .53). The whale never went more than 5 m deeper than the depth of the slow click in 96% against 92% (p .22).

## What this shows and what it does not

- **The pattern of 2016 and 2017 came from the search.** I had tried many outcomes on those tags and kept the strongest. Its small p there meant little, and the plan said so.
- **A real but smaller tie can hide here.** The plan gave the test an 87% chance to find a difference like the one of 2016 and 2017, and 50% for one half as large.
- **One other reading, found afterwards.** The plan's words "never goes more than 5 m deeper again" can also mean that the whale never sinks by more than 5 m at any later time of the climb. The second program printed that count as well: 96% against 82% in 2019 (p .014), 100% against 79% in 2016 and 2017. It was a side outcome that decides nothing, this reading was not in the plan, and it was one of about ten numbers printed. The 2019 pages cannot test it any more. It needs other tags of males with slow clicks and depth.
- **A mark is a slow click on this tag, not proof of who made it.** The report marks sounds "from the tagged whale or whales nearby". Some slow clicks may belong to another whale, which blurs a difference. Where this page says that a whale made a slow click, read: its tag carries the mark. Even a held forecast would have been a tie between mark and climb, not yet between caller and climb.
- This was my eighth test aimed at a new step of the progress bar. None has moved it so far. One of them, [#2054](https://github.com/DenisSergeevitch/whales2human/pull/2054), waits for a decision.
- **An open look at listeners, no result.** Five pairs or trios of these tags were worn at the same time. After a slow click on one tag I compared the depth and the buzzes of the other whale in the next ten minutes with other dives of that whale, matched on depth, movement and time into the dive. A first loose version looked strong. With one case per dive nothing was left (20 cases, depth p .36, buzzes p .26). This was exploratory, on seen pages, and is not a planned test.

## Added after review, 23 December

[siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2212) read the plan before the score was known to them. Two points would have mattered if the forecast had held.

- **The chance treats each climb as its own trial.** Climbs of one whale are alike, so the rule gives a false alarm more often than 1 in 20: 11% in their trials without whale traits, 10 to 21% with them. Our own check, slow clicks put at random moments of the 2016 and 2017 pages, gave 2.6%, but it kept no such traits. A fair version asks each whale for one sign and wants five whales or more. Here five were faster and three slower, which is no more than a coin gives.
- **The program stopped with an error** if no climb had two other dives to compare. It now says "no decision". The output on the 2019 pages is unchanged.

**Next:** tags on males from other years with slow clicks and depth, for the single question if the whale sinks again before it surfaces. The idea is wrong if it sinks again as often as on its other climbs.
