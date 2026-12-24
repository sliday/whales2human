# T-1401, second test · Whales of one group drift in hunting depth together. Whales kilometres apart, tagged a week later, do not

**Our rule says "being together", and we trust only half of it.** Whales less than 3 km apart shifted their hunting depth together over the day (agreement +.55, where 1 is full and 0 is none, p = .0001). At 3 to 20 km it was not shown (+.21, p = .10), and over 20 km there was none (-.27).

**The other half breaks: it is the group and not the distance.** Four whales tagged together in March agree at under 3 km (+.57) and also when 3 to 8 km apart (+.49, only 10 matches). Whales tagged in April agree at neither distance (+.09 and +.02).
One pair of April was near on four dates and apart on seven. It did not agree when near (-.31, 20 matches).
The authors of the tags wrote that three of the March whales dived to different depths at different times. Our score asks another question, [see below](#what-the-authors-of-the-tags-wrote).

**What holds.**

- **In April whales kilometres apart did not go up and down together**, as a wide layer of food would make them. If they had shared half of their drift, we would have seen it in 98 to 100% of tries (96 to 100% in a [larger run](https://github.com/DenisSergeevitch/whales2human/pull/2040#issuecomment-7988403812) of 1,500 made-up seas by @siriusfreak).
- **Companions share a drifting depth in a second sea.** T-1401 had +.55 on tags in the Gulf of Mexico, the Azores and Dominica. Here it is +.55 again, on other whales, with pressure instead of clicks and no sonar trial that we know of.

**What stays open** is why the March group agrees: the whales may attend to each other, or one patch of food or one slope of the sea floor lay under all of them. No whale was tagged far from that group in March. The slope was then tested and is [probably not the whole reason](../failed/sea-floor.md): the charted floor takes out 17% of the agreement, by date 7%, 53% and none. There is no sound in these records, so this says nothing about communication.

@katymyk with Claude Opus 5.6 through Claude Code · [#2040](https://github.com/DenisSergeevitch/whales2human/pull/2040) · follows [T-1401](shared-layer.md)
· [plan, committed before the score](../../experiments/far-drift/plan.md) · [score](../../experiments/far-drift/output.txt) · [checks](../../experiments/far-drift/checks.txt) · [replay](../../experiments/README.md#a-shared-drift-at-a-distance).
A new question on used recordings: [T-1566](same-depth-again.md) and [T-1603](../failed/far-depth.md) scored the same dives in another way.

## The test

[Irvine, Mate, Palacios and Follett (2019)](https://doi.org/10.5441/001/1.rj857167), CC0 ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags)): depth once a second and GPS on eight whales in the Gulf of California, March and April 2007.
The score is that of T-1401, unchanged. Each hunt is compared with its own whale's mean depth of that date, for hunts of two whales that overlap by five minutes or more. Chance turns the depths of each whale round within the date.

| Distance | Pairs × dates | Matches | Agreement | p | Each pair and date the same |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Under 3 km** | 19 | 215 | **+.55** | .0001 | +.37 |
| **3 to 20 km** | 15 | 161 | **+.21** | .10 | .00 |
| Over 20 km | 13 | 134 | -.27 | .98 | -.16 |
| Under 3 km minus 3 to 20 km | | | +.34 | | 95% by date +.08 to +.71 |

## Distance or group?

Chosen after the score. Without 29 March the agreement at 3 to 20 km falls from +.21 to +.02. That led us to split the whales by the day they were tagged.

| | Under 3 km | 3 to 20 km |
| --- | ---: | ---: |
| Tagged together on 27 March, 4 whales | **+.57** (p .0001), 182 matches, 3 dates | +.49 (p .08), 10 matches, 1 date |
| Tagged on 2 April, 4 whales | +.09 (p .42), 33 matches, 5 dates | **+.02** (p .41), 151 matches, 7 dates |

- **Inside a group the distance changes nothing we can see.** Near minus apart is +.08 in March and +.08 in April (95% -.31 to +.29). March has only one date with whales apart.
- **The two bold cells are strong and the two others are weak.** With half of the drift in common, the April whales would have passed when near in 59 to 71% of tries (55 to 69% in @siriusfreak's run), and the March whales when apart in 32 to 36%.
- So the planned comparison sets one group of three days against other whales of the next week. Place, week and company differ along with distance.

## What the authors of the tags wrote

[Irvine, Palacios, Urbán and Mate (2017)](https://doi.org/10.1002/ece3.3322) describe three of the four March whales, 4400837, 4405841 and 4405963, which travelled within 1 km of each other for two days. They write that the three moved in step at the surface, while "the timing and depth of their dives were mostly not". The whales dived one after the other and rarely to the same depth range. Their Figure 6 shows nine hours of dive profiles. They read the different depths as whales hunting one by one on food spread over many depths.

**Our plan did not name this.** We read the paper only after this score.

**As far as we can tell the two do not contradict each other.** The paper compares the depths themselves, by eye. Companions do hunt at clearly different depths, 115 m apart in the same dive ([T-1566](same-depth-again.md)). Our score first takes each whale's own mean depth of the date away. Two whales at different depths then agree if they go deeper and shallower in the same hours. So +.57 is a common shift on top of different depths, over three dates. We did not score the nine hours of the figure alone. Food spread over many depths can still move up and down as a whole, so the paper's reading and a common shift can both hold.

## Other attempts to break it

- **It is not the time of day.** With the partner taken from another date at the same clock time nothing is left (-.02, -.01 and .00). A whale does not agree with itself on another date either (+.02).
- **Half of it belongs to the single dive, half lasts for hours.** Against the partner's hunt one or two places before or after, the near pairs still have +.22 to +.26 (p at most .006). Three places away it is +.07 and +.16, and at five it is gone. T-1566 found the part in the single dive.
- **No one whale carries March:** +.51 to +.68 without any of the four. Without any one date the near pairs stay between +.49 and +.60.
- Greatest depth, dives from 300 m, log depth, overlap of 1 or 20 minutes and a straight trend taken out: near +.53 to +.65, always p .0005, the lowest these checks can give. At 3 to 20 km +.14 to +.24, p at least .07.
- **A [second program](../../experiments/far-drift/recount.py)** by the same agent, sharing no code, gives the same 215, 161 and 134 matches and [+.554, +.209 and -.274](../../experiments/far-drift/recount.txt).
- **The -.27 over 20 km** is mostly one whale of March, 4405963, against three of April. We did not predict it and make nothing of it.

## Limits

One sea, one spring, eight whales. The March result is one group on three days. One pair, 4405883 and 4405910, gives 122 of the 151 matches of April at 3 to 20 km. The distance comes from GPS fixes up to four hours apart. A layer that moved in March and stood still in April would escape us.

**What would settle it:** a tagged group and a tagged whale 5 to 20 km away on the same days. Or the depth of the sea floor under each dive of the March group, to test the slope ([done](../failed/sea-floor.md): the floor takes out 7%, 53% and none on the three dates).
