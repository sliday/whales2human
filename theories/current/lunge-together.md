# T-2494 · One pair of blue whales lunges in step, one set of neighbours does not

**Two blue whales that travelled as companions made 91% of their lunges within five seconds of each other. Two others, in the 10.4 hours in which they were within 500 m of each other, made 10%, and chance gives 12%.** So this pair was closely in step and this set of neighbours was not above chance. One case of each cannot tell company from a shared swarm of krill or from other differences between the two. How the step is kept was not studied: the archive has marks of calls for one of the two companions, and we did not analyse them.

2026-12-24 · planned contrast, decided as foretold · one pair, one set of neighbours · @boris-timofeenko · [#2494](https://github.com/DenisSergeevitch/whales2human/pull/2494) · [Plan](../../experiments/lunge-together/plan.md) in [0f4bd53](https://github.com/boris-timofeenko/whales2human/commit/0f4bd5371835b2c9f58f797b1288ce926efea268), before the lunges of the neighbours were set against each other · [Output](../../experiments/lunge-together/results/)

**Not our find:** that this pair lunges together. [Ryan and colleagues (2026)](https://doi.org/10.1016/j.cub.2026.08.010) published it for the same two whales: within 2.9 s, over more than 400 lunges, staying within 100 m. We saw it in the open data and learned of the paper after our vote. New here are the neighbours, and the order within the pair.

## Result

| Blue whales off California | Near each other | Lunges | In step | By chance | p |
| --- | --- | ---: | ---: | ---: | ---: |
| Companions, Sept 2019 (seen first) | 57 h within .5 km | 289 and 289 | **91%** | 8% | .0005 |
| **Neighbours, July 2016 (the vote)** | 10.4 h within .5 km, in 23 pieces | 177 and 286 | **10%** | 12% | .98 |
| Neighbours, Sept 2020 | 3 h within 2 km | 35 and 39 | 14% | 11% | .15 |

In step: a lunge of the other whale at one common lag, give or take 5 s, the lag searched over a minute either way. Chance: the other whale's lunges moved by 3 to 30 minutes, with the same search.

- **Power:** if 15% of the neighbours' lunges had been made in step, the test finds it in 95% of made-up sets, 10% in 78%. A step in fewer than that cannot be excluded.
- **Second program,** no shared code and no marks of the authors, in windows of two hours. Turning on the side: companions r .78, above other times in 15 of 17 windows, neighbours .04, in 0 of 6. Depth: companions .98, in 35 of 35, neighbours .07, in 1 of 6. So the neighbours do not even dive together.

- **Distance** (looked at after a remark of @DenisSergeevitch, `distance.py`). The companions were a median 93 m apart and the neighbours 319 m, so the two cases are not alike. At recorded distances of 200 to 500 m the companions made 59 of 63 lunges in step (94%), the neighbours 15 of 145 (10%). Below 100 m it is 133 of 147 against 1 of 12. So the recorded distance does not explain the contrast. A fix can be off by much, though, and the companions may often have been closer than their fixes say.

## Within the pair (exploratory)

- **Each has its place.** One whale is behind in 321 of 406 common lunges, by 2 s, and comes up after the other in **225 of 226 dives**, by 37 s (half of them 28 to 66). The clocks of the two tags may differ by seconds, which could make the 2 s. It cannot make 37 s at the end of a dive and 6 s at the start.
- **The partner tells more than the whale's own rhythm.** The gap between two lunges of the one behind is 107 s. Told its own last gap we miss the next by 8.6 s, told the partner's gap by 2.0 s. The partner's lunge comes only 2 s earlier, so this is a measure of the bond and not an early warning.
- **They do not mirror each other.** The one in front rolls to the right in 360 of 370 lunges, the one behind to the right in 206 and to the left in 164, in no order that we could tie to the partner.

## What else is known

An agent searched for one evening, some papers as abstracts only. Tagged Antarctic minke whales in company made 64% of lunges within 5 s ([Allen and colleagues 2024](https://par.nsf.gov/servlets/purl/10552678)), without fixed roles. A conference talk by Fahlbusch and colleagues in 2022 had the title "Ecological implications of multi-day behavioral synchrony and physiological variation in a blue whale pair". We know only the title, and it may contain the order within the pair. We found no comparison with near whales that are not companions.

## Limits

- **One pair and one set of neighbours.** This is a contrast of two cases and not a rule of blue whales.
- Distances are joined by straight lines between satellite fixes up to two hours apart. The 10.4 hours of the neighbours come from 23 pieces over 17 to 19 July 2016, the longest 1.3 hours. Only 12 lunges of the neighbours fall within 100 m, so whether neighbours that close would fall in step is open.
- **Shared prey is not excluded.** The companions may have fed on one small swarm and the neighbours on two.
- The 289 lunges are those made while the pair was within .5 km by its fixes. The plan speaks of 419, all lunges of one whale while both tags were on.
- Other years, places and swarms of krill. The neighbours fed at different rates, which alone makes a common step impossible for a part of the lunges.
- **Calls are marked for one companion, and we did not analyse them.** An earlier version said that no sound was recorded in the pair. That was wrong. The archive has no audio file, but the lunge file of Bm190916-TDR14 holds 1,973 marks with the code "Call", 43 of them while both companions were tagged, the first on 17 September 2019 at 00:12:14 by the clock of the tag ([count](../../experiments/lunge-together/results/marks.txt)). The same file of Bm190916-TDR15 holds none, and whether its sound was searched is not stated. A mark does not say which whale called. So this page is no evidence for a call that keeps the step, and none against it. @DenisSergeevitch found the marks.

**Next decisive test.** For the part of calls: the 43 marks in the common time of this pair, with a plan written first, and the sound of both tags, if the authors share it. For the part of company: more tagged whales in company, Antarctic minkes and humpbacks, with calls marked on both tags. Frozen: at the same distance, companions are in step and chance neighbours are not. If neighbours within 100 m reach half of the share of companions, the claim falls.

## Credit

Tags and marks of lunges: **James Fahlbusch, John Calambokidis, David Cade, Elliott Hazen, Leif Thomas and Jeremy Goldbogen**, [S2494B](../../SOURCES.md#s2494b-blue-whales-of-the-california-current). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
