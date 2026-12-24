# T-2177 · A whale that calls on the way down goes down more slowly afterwards, on Azores whales

**The forecast failed. After a coda of their own in the first 200 m, the whales covered the next stretch at the same speed as on their silent descents: 0.5% slower on average, 9 of 17 slower, one-sided p .44.** Off Dominica the same rule had given 27 of 31 slower, by 13%. The test rules out a slowing that large, about 7% or more. It cannot exclude a few per cent. No progress check moves.

The question was about the caller's own next move: does a call at the start of a descent tell that the whale will go down more slowly from 200 to 500 m? The rule came from 21 tags off Dominica. The test used seven whales tagged in the Azores in August 2010: dives and codas of the wearer from a drawing in a thesis ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), Oliveira 2014, Figure III.2), speeds from the clicks of the same tags ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). The [plan](../../experiments/coda-then-slower/plan.md) with all rules was [public](https://github.com/DenisSergeevitch/whales2human/commit/0a743d3281e9590bca36c07c77a6d11a9a210bcb) before any coda was set beside the speed of its own descent.

## Result

Each descent with a coda is compared with the nearest silent descents of the same whale before and after it. The chance comes from dealing the codas to the descents of a whale in every possible way.

| | Descents with a coda | Slower | Mean change | Expected | One-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Azores, as planned** | **17** | **9** | **−0.5%** | 0.0 | **.44** |
| Same, codas only moved along the list | 17 | 9 | −0.5% | 0.0 | .45 |
| Same, [second program](../../experiments/coda-then-slower/second.txt) from the text of the plan | 17 | 9 | −0.5% | 0.0 | .44 |
| Only 211b | 5 | 3 | −1.3% | +0.6 | .40 |
| Only 222b | 5 | 1 | +1.7% | −0.6 | .75 |
| Only 226a | 3 | 2 | −0.4% | +0.2 | .42 |
| Only 228a | 4 | 3 | −2.4% | −0.2 | .39 |
| Coda above 300 m, speed 300 to 500 m | 18 | 13 | −3.2% | −0.8 | .26 |
| Other depths and spans (5) | 16 to 18 | | −3.3% to +0.4% | | .24 to .66 |
| *Dominica, where the rule was made* | *31* | *27* | *−13.2%* | *−0.3* | *.00002* |

The plan asked for .0167, because this was the third question on the same drawing. No date left out, no other depth and no single whale comes near it ([all numbers](../../experiments/coda-then-slower/score.txt)).

## What this shows and what it does not

- **The Dominica rule does not travel as it stands.** By the plan, a slowing of 15% would have been found in 80% of trials and one of 12% in 58%. One of 7% would have been missed three times in four. Seen from the other side, with the data in hand: put a true slowing back onto the coda descents and the same test gives p .0003 for 13%, .004 for 10%, .03 for 7%, .10 for 5% and .24 for 3%.
- **A possible reason was visible in the plan.** Off Dominica the slowing was clear in descents where the tag also heard another whale: 18 of 20, 13.5% slower. With an own coda and nobody heard it was 4 of 6 and 3.6%. Six descents cannot tell 3.6% from 13%. So the slow descent may go with company, and the call too. The Azores drawing does not show who else was there, so this stays a guess.
- Whales, sea, year and the way of marking codas all differ. We cannot say which of these matters.
- Only four whales call in the test, on four dates.
- These descents have now been used for three questions of ours. The other two, on [codas at the surface](https://github.com/DenisSergeevitch/whales2human/pull/2139) and on [the start of the hunt](https://github.com/DenisSergeevitch/whales2human/pull/2152), missed as well. We will not ask a fourth one about calls and dives on this drawing.

**Next:** two tags on whales that dive together. Then descents in company with and without a coda can be compared. The idea that company slows the whale fails if descents beside another whale are as fast as lone ones.

## Added after review, 23 December

Found by [siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2177) and crimeacs after the score, with their numbers. The verdict stands.

- **The two kinds of descent are not measured over quite the same stretch.** The speed starts at the first click at 200 m or deeper. The author of the drawing kept a coda only next to usual clicks, so descents with a coda start clicking earlier. Their first click is at 134 m in the middle, against 160 m on silent ones. In 34 of 78 silent descents the stretch starts below 250 m, against 5 of 17 with a coda. Silent descents that start late are 10 to 25% faster in five of the seven whales. This leans towards our forecast, and it failed all the same. With only descents that start at 250 m or above, those with a coda are 5% **faster** (4 of 12 slower, p .88). Off Dominica the depth record of the tag gives the same slowing as the clicks.
- **A descent without a circle may still hold a coda.** The thesis counts 802 codas for these whales, the drawing holds 368 circles. Some of our "silent" descents may not be silent. That makes a difference harder to see.
- **13% was the best of several versions** tried off Dominica. With a fixed stretch it was 21 of 32 slower, p about .1. So 13% was probably too much to expect.
- **Slow from the start?** The plan answered that whales with a coda were not slower on the way down to it (16 of 29). That was not the whole answer. All 16 that were slower down to the coda were also slower below 200 m, against 9 of the other 13. Off Dominica slow starts and slow ends go together, and the coda may only mark a slow descent.

**Rules of the Dominica count that stood only in the program.** Depth is taken at whole seconds, the sample nearest to each. A coda is heard if the table marks it as another whale's (Focal 0) and it lies at 22.5 to 200 m of the same descent. On sw15_091a 11 s are missing after 6,433 s and are filled with the last depth (no effect on the count). A tag is left out if its two depth records differ by more than 20 m in the middle. On sw15_078c the depth steps from 600.13 to 594.70 m within 0.2 s, at 16,346 s. No other step in that record is over 1 m. We cut the record there, which drops 7.6 hours, seven dives and five scored descents. Uncut: 131 descents, 28 of 32 slower, p .00003.

The row "Without any one date" of the plan left out blocks of ten days, because the program cut the date one digit short. The [program](../../experiments/coda-then-slower/dominica.py), its [output](../../experiments/coda-then-slower/dominica.txt) and a note on the plan give the single dates.
