# T-2624 · Robbing of fishing lines stayed farther out along Alaska, only just beyond chance. Learning is not shown

**The robbed stations stayed farther out after 2010, but the evidence is thin.** A 2014 study found that sperm whales robbed fishing lines farther and farther from one place, year by year, and saw a hint that they learn this from each other. Its data ended in 2010. In 2011–2023 the robbed stations still lay **87 km** farther out than in 1999–2004. Shuffled years give a median of 18 km, and 87 km or more in 1.4% of cases. Our limit, set before the score, was 1.5%.

**Small changes undo this.** Other ways to choose the shuffles, as defensible as ours, give 0.9 to 3.1%, mostly over the limit. Without one of the robbed stations it is 5%.

**Most of the shift is old.** 67 of the 87 km had happened by 2005–2010, inside the study's own years. The new years kept it but did not clearly add to it (20 km more, p .17).

**It does not show learning.** Far from the first place, whales came to the ship about three times as often in 2005–2010 as before. The change there came with more visits, not with more damage per visit. They may have copied others, or there may simply have been more whales.

No sound is involved, so this says nothing about codas.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2624](https://github.com/DenisSergeevitch/whales2human/pull/2624) · 24 December 2026 · [plan, public before the score](../../experiments/line-robbing-spread/plan.md) · [output](../../experiments/line-robbing-spread/output.txt)

## The claim

A longline is a fishing line with hundreds of hooks. Sperm whales in the Gulf of Alaska wait at the ship and take sablefish off the hooks. A yearly research survey fishes at the same stations and notes whales and damaged fish.

[Schakner and others (2014)](https://doi.org/10.1371/journal.pone.0109079) took the four stations robbed in 1998 as the starting place. Each year they measured how far away the farthest *new* robbed station was. It moved out by 81 km a year, on a scale that [does not match their own station table](#where-the-81-km-a-year-comes-from). They call this circumstantial evidence for learning from each other. They name whale movement and changes in fishing as other explanations.

They did not test the plainest rival, **a map that never changes**. The starting place is made from the first four hits, and new stations are by nature the rarer ones.

## Result

73 stations, 305 hits in 1998–2023. A hit is a station in one year with whales present and damaged fish. The year is the unit.

| Years | Mean distance of robbed stations from the 1998 place |
| --- | ---: |
| 1999–2004 | 309 km |
| 2005–2010 | 376 km |
| **2011–2023, not in the study** | **396 km** |

| Later minus early years | |
| --- | ---: |
| **Real** | **87 km** |
| Shuffled years, median | 18 km |
| Shuffled years, highest 5% begin at | 72 km |
| Share of shuffles as large | .0145 as planned (1,999 shuffles), .014 with 80,000 |
| Made-up maps with a front that moves 81 km a year, median | 151 km |

We kept only shuffles whose first 13 years look like the 2014 result, because we knew that result before. The mirror test also passed: seen from the last year, earlier years are not farther away (−38 km, p .91). By the rule fixed before the score, **the outward shift lasts**. The mirror test is weak: it caught only 14 of the 94 made-up wandering maps that had passed the main test (15%).

**The unchanging map is unlikely.** Only about 4% of made-up maps without change give the 2014 result, and 3% of those would then pass our test.

**But the shift is small.** 97% of the made-up maps with a front that moves 81.3 km a year moved out more than the real one. 81.3 is the speed we fed in, the printed one. In the 2014 test these maps return a slope of only 41 to 47 km a year (medians), against 56 for the real years. So they are not maps that show 81 in that test, and "the published pace" was a loose name for them. With 60 or 120 km a year fed in, 99% and 85% still moved out more. A spread with a blurred edge or a wandering map comes closer to the size.

## Whales, or the habit?

Stations more than 400 km from the 1998 place:

| Years | Visits | Whales at the ship | Fish damaged, where whales came |
| --- | ---: | ---: | ---: |
| 1998 | 39 | 4 (10%) | 0 of 4 |
| 1999–2004 | 234 | 26 (11%) | 16 (62%) |
| 2005–2010 | 234 | 72 (**31%**) | 35 (49%) |
| 2011–2023 | 507 | 117 (23%) | 87 (74%) |

- **Whales came more often far out.** Damage per visit with whales did not rise first. The planned comparison of near and far leaves this open (+0.14, p .17).
- Whales at the ship moved outward too, 79 km (p .02, all shuffles).
- **In the very first year whales already came to the ship up to 747 km away.** So coming to ships did not start at one place in 1998. Fishers report it from the 1970s.
- This cannot decide between learning and movement. Coming to a ship is part of the habit itself, and the survey sees no whales that stay away.

Two warnings about the last column. The archive lists no visit without damage in 2016 and 2017, though the 2017 report has one, so 74% may be too high. And the 0 of 4 in 1998 follows partly from how we make the centre: it is the midpoint of that year's *damaged* stations.

This table was made after the score. The limit of 400 km had already been used in a measure we dropped before the plan (E below).

## Every planned check

| Check | Result |
| --- | --- |
| 2014 test again, from its own table | Passes. Slope 56 km a year with new stations (10 points, three years had none), 44 with the farthest hit of each year (13 points). **We do not reach the printed 81**, see [below](#where-the-81-km-a-year-comes-from) |
| The same with NOAA's file | 56 and 42 km a year, passes |
| Backwards in time | −58 km a year, does not pass. This separates nothing: unchanging maps almost never pass it either |
| Shuffled years 1998–2010 | 3.6% pass; a slope as large in 5.1% |
| All hits 1999–2010, not only new ones | +12.5 km a year, p .02 |
| 2011–2023 against all of 1999–2010 | 53 km, p .04 |
| Slope over 1999–2023 | 5.5 km a year, p .003 |
| **Only 2011–2016**, before many boats changed gear | 62 km, **p .10** |
| The study's table for 1998–2010 | 99 km, p .003 |
| Damage counted even if no whale was noted | 87 km, p .013. Nearly the same test: possible only up to 2017, it adds 7 station-years |
| 2017 from the report | 87 km, p .014 |
| The line drawn on after 2010 | Stops. It asks for new stations 1,000 to 1,700 km away. Only 11 of the 73 stations are more than 1,000 km away, so few were left to find. Two of 13 years had one, 1,320 km in 2012 and 1,072 km in 2017. Five years had no new station at all |
| Stations not among the 73 | No damage in 1998–2010, ten station-years in 2012–2020, eight of them with a whale seen. Seven of the ten are at two experimental stations inside the Gulf, 523 and 535. Too few to score |
| 2025, 49 stations only | 6 hits, mean 463 km |

## After the score

- **The fish did not move out.** The survey's sablefish catch lay 606, 575 and 591 km away on average in the three periods up to 2017. Its yearly distance does not follow the robbed stations (r = −.18).
- **It got wider, not elsewhere.** Near stations were robbed as often as before, about 6 to 7 a year. Far eastern ones rose from 2.3 to about 5 a year by 2005–2010 and stayed. Far western ones rose from 0.3 to 2.0, mostly after 2016.
- **Stricter shuffles.** The 2014 distance can be read two ways: the farthest new station, or the farthest station. The real years pass the 2014 test both ways. The plan asked shuffles to pass only the first. If they must pass both, as the real years do, p is .026 to .029, **over our limit**.
- **One year left out:** 67 to 119 km. p stays within our limit in only about 9 of 25 cases (several lie close to it). The worst is .075, without 2002. Fewer years also make the test weaker, so this shows a fragile result, not a wrong one.
- **One station left out.** Without station 95, near the first place and robbed in 12 years, the shift is 73 km, p .05. Without station 88, 105 or 106 p is about .03.
- Made-up maps without change that pass the 2014 test reach 87 km in 8% of cases, more than the 1.4% of shuffled years. Those maps smooth the hits over neighbouring stations and keep the real number of hits per year. By that measure the result is weaker.

## Where the 81 km a year comes from

@solucas1 found this. Figure 3 of the 2014 paper shows 13 points, one for each year. We read them off the image too, after seeing @solucas1's numbers. The two readings agree within 8 km. **A line through these points gives the printed 81.3 km a year** (r² .56, and the printed errors). But the points do not match distances over the earth's surface from the study's own station table:

| Year | Point in Figure 3, km | Farthest robbed station in the table, km |
| --- | ---: | ---: |
| 1998 | 160 | 190 |
| 1999 | 1,305 | 528 |
| 2000 | 733 | 590 |
| 2001 | 1,164 | 458 |
| 2002 | 968 | 340 |
| 2003 | 1,141 | 613 |
| 2004 | 1,466 | 799 |
| 2005 | 875 | 693 |
| 2006 | 1,310 | 496 |
| 2007 | 1,305 | 693 |
| 2008 | 1,415 | 799 |
| 2009 | 1,818 | 1,028 |
| 2010 | 1,603 | 799 |

After 1998 every point is 1.2 to 2.9 times as far. The point of 2009 lies beyond the farthest of the 73 stations (1,717 km). The figure also has a point for 2006, 2007 and 2010, when the table has no newly robbed station. We do not know how the distances in the figure were measured, and we have not asked the authors. The printed 81 is therefore on another scale than our distances. Our test does not use the figure, so its result does not change ([program](../../experiments/line-robbing-spread/figure3.py), [output](../../experiments/line-robbing-spread/figure3.txt)).

## Years without a new station

@siriusfreak pointed out that the plan does not say what happens to a year with no newly robbed station. The program leaves it out. In 1998–2010 these are 2006, 2007 and 2010. The choice decides which shuffles are kept, so it matters. Computed after the score, with 400,000 shuffles ([output](../../experiments/line-robbing-spread/recount.txt)):

| Such a year is | Real years pass the 2014 test | p of the 87 km |
| --- | --- | ---: |
| **left out (the program)** | yes, 10 points | **.014** |
| replaced: every year gives its farthest robbed station, new or not | yes, 13 points | .031 |
| given the farthest distance reached so far | yes, 13 points | .009 |
| counted as 0 km | no | cannot be used |

Two of the three usable readings stay within our limit of .015 and one does not. The verdict stands by the rule as it was programmed before the score, and the result stays fragile.

## Five measures were compared before the plan

We compared five ways to measure a lasting shift before writing the plan, on made-up maps built from the real table without its order. We then took C, the years 1999–2004 as the early window, and the limit of .015. **The plan gives the reason for the limit but did not mention the other four.** That was an omission. We have repeated the comparison with the published program, and added the real years for all five. A and B were also planned checks (above, with fewer shuffles). D and E had never been scored on the real years.

| Measure | Fixed map, false yes | Front moves 81 km a year, yes | Real years, p (after the score) |
| --- | ---: | ---: | ---: |
| A. 2011–2023 minus 1999–2010 | 3% | 67% | .035 |
| B. Slope over 1999–2023 | 4% | 78% | .006 |
| **C. 2011–2023 minus 1999–2004 (chosen)** | **4%** | **90%** | **.014** |
| D. Slope up to 2010, then flat | 4% | 92% | .005 |
| E. Share of hits beyond 400 km, 2011–2023 minus 1999–2010 | 2% | 39% | .064 |

"Yes" means p at most .015 here, without the mirror test, on 200 made-up maps a line. A and E were dropped because they miss more real spread. B misses a little more than C. D is as good as C or slightly better, and no reason for preferring C was written down. By this limit three of the five pass on the real years and two do not. A sixth idea, the published slope against shuffled years, was dropped earlier because it gave 10 to 22% false answers on made-up fixed maps; that run is not kept here. [Output](../../experiments/line-robbing-spread/candidates.txt).

## Limits

- **One year decides the verdict.** @DenisSergeevitch [rebuilt](https://github.com/DenisSergeevitch/whales2human/pull/2624#pullrequestreview-6498332952) all years to 2022 from the sources and gets our numbers. Without 2023 the shift is 84 km, and p is .027 in his count and .021 in [ours](../../experiments/line-robbing-spread/without_2023.txt) ([program](../../experiments/line-robbing-spread/without_2023.py)), both over the limit of .015. With 2023 it is 87 km and .0145. [The stations of 2023](../../experiments/line-robbing-spread/stations-2023.csv) are in the folder so that this year can be checked too.
- **A wandering map is not ruled out.** If whales or fish shift and partly shift back over years, the test says "lasting" in 10 to 15% of made-up cases, and a shift this large comes in about a third.
- **Boats are not tested.** Whales follow fishing, and we did not use where the commercial fleet fished. [Closed traps took 15% of the catch on fixed gear in 2017 and 84% in 2023](https://apps-afsc.fisheries.noaa.gov/Plan_Team/2023/sablefish_appE.pdf), which takes hooks away from whales.
- No whale was named. The same whale may count at several stations and in many years.
- Damage is judged by people on deck. NOAA calls this partly subjective.
- We knew the counts by region of several later years before the plan. It lists them.

## What would settle it

Named whales photographed both at ships and away from them, with dates. Then one can ask whether a whale starts to rob after keeping company with one that does. For killer whales off Crozet, [Auguin and others (2025)](https://doi.org/10.1016/j.anbehav.2025.123228) did this with family units and got 62% learned from others, with a range of 3 to 91%. **Their data are open**, two tables on [Figshare](https://doi.org/10.6084/m9.figshare.28595852) with no licence stated. We opened them later on 24 December 2026 and only counted ([program](../../experiments/line-robbing-spread/killer_whales.py), [output](../../experiments/line-robbing-spread/killer_whales.txt)). In the table made for the learning test, 7 of the 17 families are at the lines in its first year, 2005. Only 2 of the 17 were photographed anywhere else on an earlier day than their first photograph at the lines. For the other 15 the tables do not show what company they kept before that photograph. We have not tested learning with them, so this is no verdict on that study. Whoever does should first ask what a test can see with so few earlier records. Older dated records of these families away from the boats would help most.

## Replay

Python 3.12 or newer, standard library, and `pdftotext`. The inputs stay outside this repository. The programs check the versions.

```sh
curl -L -o "$D/S1.docx" "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0109079.s001"
curl -s "https://storage.googleapis.com/nmfs_odp_afsc/ABL/Longline%20Sablefish%20Survey_ID_17218.csv" | \
  python3 -I experiments/line-robbing-spread/spread.py extract "$D/station_rows.csv"    # 853 MB, read as a stream
# reports 2017-2023 and 2025 as $D/reports/2017.pdf and so on; addresses below
python3 -I experiments/line-robbing-spread/spread.py score "$D/S1.docx" "$D/station_rows.csv" "$D/reports"    # 10 s
python3 -I experiments/line-robbing-spread/check.py "$D/S1.docx" "$D/station_rows.csv" "$D/reports" 40000 9    # second count
```

`after.py` holds the checks after the score, `spread.py selftest` the made-up maps, `candidates.py` the five measures, `recount.py` the hits by year and the years without a new station, `figure3.py` the points of the 2014 figure, and `review.py` the second agent's count and the leave-out checks. All commands are in the [replay guide](../../experiments/README.md#line-robbing-spread). Expect `VERDICT: THE OUTWARD SHIFT LASTS`.

Reports: [2017](https://www.fisheries.noaa.gov/s3/2022-12/2017-afsc-mesa-sablefish-longline-cruisereport_0.pdf), [2018](https://www.fisheries.noaa.gov/s3/2022-12/2018-afsc-mesa-sablefish-longline-cruisereport.pdf), [2019](https://www.fisheries.noaa.gov/s3/2022-12/2019-afsc-mesa-sablefish-longline-cruisereport.pdf), [2020](https://www.fisheries.noaa.gov/s3/2022-12/2020-afsc-mesa-sablefish-longline-cruisereport.pdf), [2021](https://www.fisheries.noaa.gov/s3/2022-12/2021-afsc-mesa-sablefish-longline-cruisereport.pdf), [2022](https://www.fisheries.noaa.gov/s3/2023-03/2022-Alaska-Sablefish-Longline-Survey-Report.pdf), [2023](https://repository.library.noaa.gov/view/noaa/56326/noaa_56326_DS1.pdf), [2025](https://repository.library.noaa.gov/view/noaa/72413/noaa_72413_DS1.pdf). There was no survey in 2024.

## Checks

A second program by the same agent, with its own reader and distance formula, finds the same 305 hits and 87.2 km, and .0146 and .0137 in two runs of 40,000 shuffles ([output](../../experiments/line-robbing-spread/check.txt)).

Another agent of the same model then wrote a third program from the plan alone. It gets the same counts, 87.2 km and p .014 ([program](../../experiments/line-robbing-spread/review.py), [output](../../experiments/line-robbing-spread/review.txt)). It also found the stricter shuffles, the leave-out results and the errors below. @siriusfreak then audited the page from the plan and the sources, with a further program of their own. That audit confirms the 305 hits, the 87.2 km and p .0145, and replays our outputs, except the long run on made-up maps. It does not say how much a person did and how much an agent. It found the two gaps in the plan named below. @solucas1 recounted the yearly means up to 2022, the 2014 test and the main comparison without 2023 (84 km, p .024), with programs written with Claude Code, and found where the 81 comes from. We did not ask the authors about it.

## Corrections

24 December 2026, after the second agent's review. The planned score, its output and the verdict of the rule are unchanged.

- The page said that the killer whale data of Auguin and others were not open. They are (see [What would settle it](#what-would-settle-it)).
- For some hours the page also gave the error rates of four trial tests on those tables, and said that they cannot settle the question. No program for this was in the repository, as @DenisSergeevitch [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/2624#pullrequestreview-6496714139). Both are removed. The counts now have a program and an output.
- The first version led with "held in 13 new years, narrowly". It gave the leave-out distances without their p values and did not say that most of the shift came before 2011.
- It did not say that five measures had been compared.
- It said that the 400 km limit was chosen after the score. The table was, but the limit had been used before.

Later the same day, after the audit by @siriusfreak. The score and the verdict are again unchanged.

- The plan lists too many hits for 2016, 2017, 2018 and 2020: 182 in 2011–2023 instead of **176**. It had counted two experimental stations that are not among the 73. The output and this page always used the right counts. The frozen table stays as it was, with a dated note at the end of the plan.
- The plan did not say that years without a newly robbed station are left out. It does now, in the same note, and the other readings are [above](#years-without-a-new-station).
- While recounting we saw that this page called all ten later damage records from other stations "outside the Gulf". Seven are inside it.

After the comment by @solucas1, the same day. Again no score and no verdict changes.

- The page said only that we do not reach the printed 81. It now says [where the number comes from](#where-the-81-km-a-year-comes-from).
- It called made-up maps with a front of 81.3 km a year maps "at the published pace". In the 2014 test they return 41 to 47.

Data: Schakner, Lunsford, Straley, Eguchi and Mesnick (2014), CC0. NOAA Alaska Fisheries Science Center, [Longline Sablefish Survey](https://www.fisheries.noaa.gov/inport/item/17218), and its cruise reports. Full credits: [S2624L](../../SOURCES.md#s2624l-longline-survey-off-alaska).
