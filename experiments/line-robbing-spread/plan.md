# Plan: did robbing fishing lines spread from one place along the coast of Alaska?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code, 24 December 2026. Written before the real order of years was scored.

## Question

Sperm whales in the Gulf of Alaska take sablefish (a deep-water food fish) from longlines, which are long fishing lines with hundreds of hooks. [Schakner and others (2014)](https://doi.org/10.1371/journal.pone.0109079) looked at a yearly research survey, 1998 to 2010. The first year had robbed lines at four stations near Yakutat. In later years the farthest *new* station with robbed lines lay farther and farther from there: 81.3 km more each year (r² 0.55, p 0.003). They call this circumstantial evidence that whales learned the habit from each other.

If a habit really walked along the coast and then stayed, the whales' map must stay wider afterwards. **Did it? Thirteen more survey years, 2011 to 2023, can now tell.** The study did not have them.

## Closest results

- The 2014 study itself. It names whale movement and changes in fishing as other explanations. It did not test whether the same whales' map without any change could give the pattern, and it had no later years.
- [Sigler and others (2008)](https://doi.org/10.1111/j.1748-7692.2007.00149.x), same survey, 1998 to 2004: neither the presence of sperm whales (p 0.71) nor robbing (p 0.78) rose clearly.
- Auguin and others (2025, Animal Behaviour 225, 123228), killer whales off Crozet: about 62% of family units learned from others, with a very wide range (3 to 91%). We found no open data for it.
- Nothing on this in LOG, SOURCES, theories or the pull requests of this project (searched for longline, depredation, Schakner, Tixier, sablefish).

It shares no recording or encounter with other work here.

## Explanations and what separates them

| Explanation | 2014 result | Map in 2011–2023 against 1999–2004 |
| --- | --- | --- |
| The habit spread along the coast and stayed | expected | clearly farther from the 1998 centre |
| **Fixed map.** Each station always had its own chance. The 1998 centre is itself made from the first four hits, and "new" stations are by nature the rarer ones | possible by chance | about the same |
| **Wandering map.** Whales or fish shift from year to year and back | more often | anything, mostly small |

A lasting shift would not show learning. Whales may move, fishing may move, or more whales may come.

## Data

| Source | Use | Terms |
| --- | --- | --- |
| Schakner and others 2014, File S1 (Word file): station positions, stations with robbed lines 1998–2010 | positions; repeat of the 2014 test | CC0 |
| NOAA Alaska Fisheries Science Center, Longline Sablefish Survey, [InPort 17218](https://www.fisheries.noaa.gov/inport/item/17218), file of 8 December 2021, 853,081,492 bytes, MD5 `af2bdb90e49fc665c1508f038d5bea6c` | stations with whales present and with damage, 1998–2017 | public domain, no restriction stated |
| NOAA cruise reports for 2017 to 2023 and 2025, table "Stations that had sperm whales" | the same for 2018–2023; 2017 as a cross-check; 2025 apart | US government reports |

SHA-256 values are in `spread.py`, which stops if one differs. We read the 853 MB file once as a stream and kept one line for each different station record (`extract`).

There was no survey in 2024. In 2025 only 49 of the Gulf stations were sampled, so that year stands apart.

## Rules

- **Station.** The 73 fixed Gulf of Alaska stations: 62–108, 120–139, 142–145, 148, 149. All 73 were sampled in every year from 1998 to 2015. Stations 122–127 were dropped later, some of them in all years from 2016 on. Measures over the whole period use the other 67, called common stations. Stations 1–61 (Bering Sea and Aleutian Islands) are sampled only every other year. We list robbed lines there but do not score them.
- **Hit.** A station in a year where sperm whales were present (`mammal_sighting` is S) and fish were damaged (`depredation_flag` is 1). From 2018 a hit is a "Yes" under Depredation in the report's table. This is the study's own definition.
- **Centre.** Mean latitude and mean longitude of the hits of 1998. Distances are along the sphere, radius 6,371 km.
- **2014 test.** For each year, the distance from the centre to the farthest station not hit in any earlier year. A straight line over years. It passes if the slope is above 0 and two-sided p is at most .05. We also give the version with the farthest hit of each year, new or not, because the paper can be read both ways. The published p needs 13 points, so 1998 counts as a point.
- **Main measure.** For each year the mean distance of its hits from the centre, common stations only. Then the mean of the 13 yearly values for 2011–2023 minus the mean of the 6 values for 1999–2004. 1998 is left out because it makes the centre.
- **Chance.** We shuffle the order of the 26 whole years, 1998–2023. The hits of one year stay together. The centre is taken again from whichever year comes first. The real first 13 years pass the 2014 test, and this was known before we chose them. So we keep only shuffles whose first 13 years pass too, and stop at 1,999 of them. p is the share with a difference at least as large as the real one, counting the real one. If the archive's first 13 years do not pass, we use all shuffles and say so. **The year is the unit, never the single line.**
- **Mirror in time.** The same with the centre of the last year, 2023: are the years 1999–2010 farther from it than 2011–2022? A map that wanders drifts away from any year, in both directions. A spreading habit does not. 9,999 plain shuffles.

## Decision

- **The outward shift lasts:** main p ≤ .015 and mirror p > .05.
- **Wandering map:** main p ≤ .015 and mirror p ≤ .05.
- **No lasting shift:** main p > .015, and the difference is below the lowest tenth of made-up maps in which the habit spreads at the published 81.3 km a year.
- **Undecided:** everything else.

The limit is .015 because .05 gave too many false answers (10 to 15%, below).

## Counts

| | |
| --- | ---: |
| Years, without 1998 | 6 early, 6 middle, 13 later |
| Hits at the 73 stations, 1998–2023 | 305 |
| Hits by year, 1998–2010 | 4, 13, 7, 7, 9, 5, 13, 10, 8, 12, 21, 10, 10 |
| Hits by year, 2011–2023 | 14, 10, 10, 14, 15, 15, 19, 21, 18, 17, 8, 9, 12 |
| Stations ever hit | 44 of 73 |

The supplement and the archive list almost the same hits for 1998–2010. Five of 13 years differ, by six stations in all. Whales were not named in this survey, so we cannot count whales.

## Can the test tell? Made-up maps

`selftest.txt`, 330 maps for each line. They use the real table without its order: how often each station was hit over all years, how many hits each year had, and how much neighbouring stations go together. Only maps that pass the 2014 test count, as in reality.

| Made-up map | Passes the 2014 test | Then called a lasting shift |
| --- | ---: | ---: |
| No spread, fixed map | 4% | **3%** |
| No spread, hits more clumped | 4% | 4% |
| No spread, map changes every year | 3% | 4% |
| No spread, map wanders and keeps 0.6 from year to year | 5% | 10% |
| No spread, map wanders and keeps 0.85 | 5% | **15%** |
| Spread, 60 km a year | 80% | 97% |
| **Spread, the published 81 km a year** | 77% | **88%** |
| The same with a blurred edge | 38% | 71% |
| Spread, 120 km a year | 67% | 65% |

- **The planted artefact is the fixed map.** It rarely gives the 2014 result. This speaks for the study, and we note it before the score.
- **The weak spot is a wandering map.** Up to 15% of those would be called a lasting shift.
- A map that spreads gives a "no" in up to 10% of cases, by the way the rule is made. The one made-up spreading map in `demo.txt` is such a miss.

`demo.txt` runs the whole program on two made-up tables.

## Planned checks, which do not change the verdict

1. The 2014 test from the supplement and from the archive, forwards and backwards in time, and how often shuffled years of 1998–2010 pass it.
2. The same measure over 1999–2010 alone, as a slope, all hits and not only new ones.
3. Other cuts: later years against 1999–2010; a slope over all years; only 2011–2016, because many boats changed from hooks to pots (closed traps) after that.
4. Other sources: the supplement for 1998–2010; damage without the need for a whale seen; 2017 from the report.
5. The published line drawn on: where it would put the farthest new station in 2011–2023, and where it was.
6. **Whales or habit?** The main measure for all stations with whales *present*. And the share of stations with whales where fish were damaged, near and far, early and late. If only the habit spread, the whales were already there and the damage came later. If the whales moved, their presence shifts as well.
7. 2025 and the stations outside the Gulf, listed only.

## What we had already seen

- The paper, with its slope, r², p and its figure captions.
- The stations hit in 1998 (89, 90, 94, 96) and the numbers of hits by year.
- The number of digits of each station number in the supplement, by accident of masking them. It tells how many stations above 99 were hit in each year.
- Counts by region from summaries of cruise reports: 2008, 2009 in words, 2010, 2014, 2018, 2022 and part of 2021. Also the region of the first few rows for 2017 to 2020.
- NOAA's remark that robbing rises in the Southeast and central Gulf.
- For the self-test: hits per station summed over all years. The program used them and printed only how many stations were ever hit, the largest number, and that 3 hits lie west of station 72.

We have not computed any distance by year, the 2014 test, or the main measure.

## What this cannot show

- **Learning.** Even a lasting shift only fits it. Whales, fish or boats may have moved.
- **That nobody learned.** A habit can pass between whales without a wave on the map. It may also have spread before 1998. Reports go back to the 1970s.
- Anything about calls or codas. No sound is involved.

## Notes added after the score, 24 December 2026

The text above is as it was before the score.

- **Wrong above:** "We found no open data for it", about Auguin and others (2025). Their tables are on [Figshare](https://doi.org/10.6084/m9.figshare.28595852), posted on 14 March 2025, no licence stated. We have not opened them.
- **Missing above:** the main measure, the window 1999–2004 and the limit of .015 were chosen after comparing five measures on made-up maps, built from the real table without its order. The [result page](../../theories/current/line-robbing-spread.md#five-measures-were-compared-before-the-plan) lists all five.
- "Damage without the need for a whale seen" could only differ up to 2017, since the later reports list only stations with sperm whales.

**From the review by @siriusfreak, added later on 24 December 2026.** We recounted from the sources ([program](recount.py), [output](recount.txt)). No score changes.

- **Wrong above: the hits by year for 2011–2023.** They are 14, 10, 10, 14, 15, **14, 17, 20**, 18, **15**, 8, 9, 12, together 176. The table under "Counts" has 15, 19, 21 and 17 for 2016, 2017, 2018 and 2020, together 182. It also counted two experimental stations, 523 and 535, which are not among the 73. The total of 305 and all numbers in `output.txt` are right.
- **Missing above: years with no newly hit station.** In the 2014 test the program leaves such a year out. In the real order these are 2006, 2007 and 2010, so the line has 10 points, not the 13 that the plan says the printed p needs. The same rule holds for every shuffled order. An order with fewer than 5 points does not pass. The [result page](../../theories/current/line-robbing-spread.md#years-without-a-new-station) gives the main p under other readings.

**From the comment by @solucas1, 24 December 2026.** "The published 81 km a year" above is the speed of the front that we fed into the made-up maps. In the 2014 test these maps return 41 to 47 km a year (`selftest.txt`). The printed 81.3 follows from the points of the paper's Figure 3, which do not match the study's station table ([result page](../../theories/current/line-robbing-spread.md#where-the-81-km-a-year-comes-from)). No score changes.
