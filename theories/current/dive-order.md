# T-2023 · When two sperm whales dive together, does the same one always go first?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) · 23 December 2026 · exploratory, plan not public before the score · [Plan](../../experiments/dive-order/plan.md) · [Replay](../../experiments/dive-order/README.md)

**One whale does. A general rule is not shown.** Off Dominica the adult female Knife (5562) was photographed diving first in **44 of 49** joint dives with other whales. On all 20 days on which this was seen, she went first more often than not, from 2008 to 2016.

**For the other whales it comes down to one year.** Over all pairs, the whale that went first on other days went first again in 63.7% of 303 joint dives (chance 50%, p = .0004). **Without Knife and without 2015 it is 51.3% of 195, p = .41.** If most pairs had a clear leader, who goes first in 80% of their dives, we would have seen it there. A weaker habit may have been missed.

**It is a habit and no signal.** Nothing here shows that the second whale dives because the first did.

*Later (24 December 2026, [T-2531](dive-lead.md)):* on joint dives left out here, a weak lasting order shows up beyond Knife too. The record of a *whale* on other days is right in 62% of 303 joint dives that this page did not read (not the 303 above, which this page's own vote was scored on). It rests on a few whales: without two of them it is 58% of 179 (p .11), and the best photographs do not show it. Two cameras with different clocks were also in use on some days of February 2010 and on 18 March 2009. Without those days the results of this page stand: Knife first in 29 of 33 joint dives (26 of 30 in pairs seen on two days or more), and 50.7% of 146 without her and without 2015.

## Why ask

This project asks if one whale's behaviour tells another's next move. The order of dives is the simplest case, without any sound. Among killer whales off Norway an adult female began [82% of 45 filmed dives](https://www.hi.no/en/hi/news/2026/october/see-video-female-killer-whales-take-the-lead). In long-finned pilot whales females began dives [more often than expected](https://doi.org/10.1016/j.anbehav.2023.09.007). For sperm whales the literature expects no leader: [Whitehead (2016)](https://doi.org/10.1111/mms.12338) found slow and messy, "likely democratic" turns of course, and [Schulz and colleagues (2011)](https://doi.org/10.1111/j.1748-7692.2010.00399.x) cite "little evidence for much leadership in diving" from Whitehead (2003). We found no test of whether named sperm whales keep an order from day to day.

## Data and test

Konrad and colleagues published 25,001 photographs of named whales with their time to the second. A sperm whale lifts its flukes as it leaves for depth, so a fluke photograph is the time of a dive: 4,024 dives of named whales on 373 days. A joint dive is two whales of one cluster, 3 to 300 s apart. The forecast names the whale that went first more often on all other days. Chance turns round all orders of a day together.

| Joint dives | Right | p |
| --- | ---: | ---: |
| **All, the planned test:** 303 of 68 pairs on 120 days | **63.7%** | **.0004** |
| Forecast from earlier days only, 226 | 61.5% | .0005 |
| Without Knife, 260 | 59.6% | .016 |
| Without 2015, 220 | 55.9% | .10 |
| **Without both, 195** | **51.3%** | **.41** |
| 2015 alone, without Knife, 51 | 74.5% | .020 |

**A second agent recounted it** from [a page of method in words](../../experiments/dive-order/recount/METHOD.md) and got the same 303 and 63.7%. It found what we had missed: we had left out one whale at a time, and it left out Knife and 2015 together. It also found that a tendency of each whale explains the result as well as a habit of each pair, and that of 28 whales only Knife stands out after correction for looking at all of them. @siriusfreak later rebuilt the order from the raw table without our code and got every number.

**Other weak points.**
- The order is that of the photographs, from one boat. If the photographer tends to take one whale first when several leave within seconds, we cannot see it.
- Half of the gaps are under 10 s. With gaps of 10 s and more it is 68.9% of 90, p = .015. With gaps from 1 s on it is 58.9%, p = .009.
- In 2015 another team took the photographs than in most other years. Year, team and whales cannot be told apart.
- **For part of 2015 the order can be wrong,** because two cameras with clocks about 150 s apart were in use (see below). With gaps of 3 to 60 s only, which that cannot make from whales that left within 80 s of each other, the reading stays: 63.4% of 247, p = .0015. Without Knife and without 2015 it is 51.1% of 175, p = .43. Knife is first in 33 of 37.

## Camera clocks for ten tag days

The same photographs give what tag data here lacked: a second clock. When the wearer of a tag is photographed as it dives, the camera and the depth record of the tag show the same moment. On ten days the two agree to a few seconds in at least two dives ([all fits](../../experiments/dive-order/clocks.txt)).

| Day | Tags | Dives that fit, tag by tag | `TagOnTime` of S19A less camera |
| --- | --- | ---: | ---: |
| 16 April 2014 | 106a, 106b | 3 of 3, 2 of 2 | −4 to −2 s |
| 24 April 2014 | 114a, 114b | 1 of 2, 1 of 1 | −8 and −6 s |
| 29 April 2014 | 119a, 119b | 1 of 1, 3 of 3 | +4 to +6 s |
| 2 March 2015 | 061b | 3 of 4, and 1 by the other camera | +39 to +40 s |
| 19 March 2015 | 078a, 078b, 078c | **0 of 3,** 2 of 6 and 1 by the other camera, 1 of 3 | 078b +251 to +252 s, 078c +195 s |
| 26 March 2015 | 085a | 2 of 3, and 1 by the other camera | +196 to +197 s |
| 31 March 2015 | 090a, 090b | 3 of 3, 3 of 3 | +159 to +166 s, 090b an hour less |
| **1 April 2015** | 091a, 091b | 6 of 6, 1 of 1 at the edge | **an hour less,** −3,440 to −3,436 s |
| **7 April 2015** | 097a | 5 of 6 | **an hour less,** −3,436 to −3,434 s |
| **10 April 2015** | 100a, 100b | 3 of 3, 6 of 6 | **an hour less,** −3,436 to −3,431 s |

- **The hour is an error of the tag log.** On 7 and 10 April the first whales were photographed at 5:51 and 5:52, with the sun 2 degrees below the horizon. If the camera were an hour fast, that would have been in full night, 16 degrees below. So add an hour to `TagOnTime` of 091a, 091b, 097a, 100a and 100b before using the time of day. For 078a and 090b the hour was known ([#345](https://github.com/DenisSergeevitch/whales2human/pull/345), [#979](https://github.com/DenisSergeevitch/whales2human/pull/979)).
- **Three pairs whose clocks no shared sound could confirm** now have a check: 106a and b agree within 2 s, 100a and b within 5 s, 114a and b within 2 s from one dive each. [T-1363](dive-in-step.md) uses all three, and [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003) the last.
- **1 April was corrected** after [a check by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/2023#issuecomment-7986429467). The depth record of 091a leaves out 11.23 s after 6,432 s ([T-429](../failed/next-click.md)). With them added, all seven dives fit and not five. The one of 091b lies about 5 s from the rest, at the edge of the rule.
- **What rests on what,** as [@siriusfreak asked](https://github.com/DenisSergeevitch/whales2human/pull/2023#issuecomment-7986658032). Tags of 29 April 2014, 19 and 31 March and 1 April 2015 are tied to each other by sounds that both recorded (T-1229), and share one hour and one camera shift. So 078a has no fit of its own and stands on 078b and 078c. 091b has one dive at the edge, and its hour stands mainly on 091a. The sun decides 7 and 10 April only. For 1 April the hour follows from the days around it: the camera is 160 s behind the tags on 31 March, and the same 160 s less an hour on 1 April and nearly so on 7 and 10 April.
- **In February and March 2015 there were two cameras, and their clocks were two and a half minutes apart.** @abarsegov found [two photographs taken while the tag was deeper than 100 m](https://github.com/DenisSergeevitch/whales2human/pull/2023#issuecomment-7987265549). They led us to this. A whale cannot dive twice within three minutes, but in the photographs of this team 31 times the same whale lifts its flukes twice 140 to 159 s apart, and only 9 times at any other gap from 20 s to four minutes. The gap grows evenly, from 142 s on 13 February to 151 s on 9 March. Carried on, that gives 148, 154 and 156 s for the three days on which one photograph did not fit. They are off by 149, 154 and 157 s ([output](../../experiments/dive-order/two-cameras.txt)). **The table does not say which camera took a photograph.** Whoever uses its times of February and March 2015 should allow for this.
- **How often is a fluke photograph a dive?** 58 were taken of tagged whales while the depth record ran. With both cameras, 49 fall within 10 s of the start of a dive to 100 m. In 9 no such dive begins ([check](../../experiments/dive-order/depth-check.txt)).
- `TagOnTime` of 078b is about a minute off against its own day, as shared sounds had shown (T-1229).
- **Added 24 December 2026 by @NikitaZhidkov ([T-2511](../failed/calf-guard.md#for-others-who-use-these-photographs)):** the fluke photographs here are those whose code begins with F. Dives of adults next to a calf are mostly filed as `NNF`, `ESCF` or `ESF`, so the joint dives leave out most of those. Whether that changes the order was not checked.

## A listener test that we did not run

On tag days other whales without a tag were photographed as they dived. Do they leave less often after calls, as [#1606](https://github.com/DenisSergeevitch/whales2human/pull/1606) saw on tagged whales? 49 departures of companions could be used. An effect as strong as in #1606 would be found in 70% of tries, and we ask for 80%. **We stopped there and never set the calls against the departures,** so the question is still open for these days. @abarsegov adds that another tag cannot stand in for the photographed whale: in 24 departures the diving whale had been at the surface for the five minutes before in all 24, another tagged whale in 7. More tag days with photographs would settle it. The programs of that sizing are not part of this PR.

### Sized again: 68%, close to the first 70% (T-2699, 24 December 2026)

**The 70% above holds, and the test stays unrun.** With the two cameras told apart, an effect as strong as in #1606 would be found in 68% of tries, below the 80% we ask for. How strong that effect is, is itself uncertain: over its 95% range the test finds it in 33 to 84% of tries. A miss would say little, and the departures can be used only once. @vectorvp with Claude Code, [#2699](https://github.com/DenisSergeevitch/whales2human/pull/2699) · [program](../../experiments/photo-departures/sizing.py) · [output](../../experiments/photo-departures/sizing.txt) · [second program](../../experiments/photo-departures/check.py), [output](../../experiments/photo-departures/check.txt). Neither program sets the calls against the true departures. Every departure is first moved to a random second of the same tag records.

| How often a whale leaves within five minutes of a coda, against later | All 81, one camera assumed | All 79, cameras told apart | **49 new, cameras told apart** | The same by the second program |
| --- | ---: | ---: | ---: | ---: |
| **0.115 times, the best fit to #1606** | 91% | 88% | **68%** | 69% |
| 0.017 times, the low end of its range | 98% | 97% | 84% | 84% |
| 0.457 times, the high end | 46% | 46% | 33% | 35% |
| Never in the first minute, 0.28 times up to five | 90% | 85% | 65% | |
| 0.28 times, assumed | 70% | 67% | 49% | 51% |
| 0.5 times, assumed | 40% | 42% | 31% | 32% |
| No effect | 9% | 11% | 10% | 9% |

"New": no tagged whale dives within two minutes. "No effect" should be 5%. It is more, so the other shares are a little too good.

- **Corrected after review.** The first version of this section said "about half, not 70%". That was our mistake, found by @DenisSergeevitch. #1606 saw 2 rests with a coda in the last five minutes where 7.4 were expected. We planted that ratio of *counts*, 0.28, as a *rate* of leaving. A rate of 0.28 would leave 3.8 rests, not 2. The rate that fits best is 0.115 (95% 0.017 to 0.457, [output](../../experiments/photo-departures/rests.txt)). The range takes the 18 rests as separate events. Three are shared by two tags, so the true range is wider.
- **30 of the 79 are not new.** A tagged whale dived within two minutes, so #1577 and #1606 have largely seen the answer.
- **For 18 of the 49 the time is one of two,** 149 or 155 s apart, because the camera is not known. We count half of each. The camera is taken as known if a tagged whale dived 0 to 10 s before its own photograph, if both cameras took the same dive, or if one of these lies within a minute in the same cluster. With one known time for all 49 it would be 73%.
- **What it would take:** about 60 to 65 such departures with one known time for the best fit (79% at 60, 86% at 70). To be safe against a weaker effect, more: about 100 for 0.28 times (78% at 98), about 200 for 0.457 (78% at 196).
- **Other ways to score do not help.** The last minute alone finds 9%, the length of the silence 61%.

**A fault to avoid: do not turn calls round inside a short stretch before an event.** The last call then meets the first, so a turned window can catch a bit of both ends and finds calls too often. The real one looks quiet. With made-up bouts of calls that have nothing to do with leaving, "few calls in the last 5 of 15 minutes" came out at p ≤ .05 in 10% of studies with 20 departures, 27% with 100 and 40% with 200. Asking the same question at earlier moments of the same stretch gives 8 to 10%, whatever the number. For the last minute of 15 the turned test gives 5 to 9%. The fault grows with the share of the stretch that the window fills.

**[T-1606](../failed/silence-before-leaving.md) stands.** It is the only page we found that turns calls inside rests and asks about their end. Its 18 rests are long (median 18 minutes), so on made-up calls its two rows come out by mistake in 5 and 6% of studies, both together in 1%. We scored it again on a plain clock: 0 rests with another whale's coda in the last minute, 2 in the four minutes before. By turning p = .031 and .010, against earlier moments of the same rest **.035 and .007** ([program](../../experiments/photo-departures/rests.py), [output](../../experiments/photo-departures/rests.txt), exploratory, the outcome was known).

**Two more clocks.**
- **12 May 2016.** `TagOnTime` of 133a is blank. Four photographs of its wearer put the start of its record at 9:46:51 by the camera, to about a second. By nine codas heard on both tags, 133b began 109.2 s later (no other shift has more than four).
- **19 March 2015.** 078a now has a fit of its own, 3 of 3. The flukes came up before dives to only 26 to 28 m. In all, 6 of 55 photographs that fit a dive belong to dives of less than 100 m, all on that day. So a photograph of flukes is not always the start of a hunt, and some of the nine misses above are shallow dives.

**Limits.** 103a and 115b have no camera clock and are left out. The wearer of 133b is not named in the table. It is presumed young, and only adults are counted here.

## Sources

Photographs and identifications: **Christine M. Konrad, Timothy R. Frasier, Hal Whitehead, Shane Gero** and the Dominica Sperm Whale Project ([S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0). Depth: [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs and colleagues. Tag times and wearers: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag and colleagues. Names and ages of whales: Gero 2012 ([S27G](../../SOURCES.md#s27g-gero-thesis)). Clocks between tags: @gulldan ([#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229)). Who begins a dive in sperm, killer and pilot whales: [SLEAD](../../SOURCES.md#slead-who-begins-a-dive).
