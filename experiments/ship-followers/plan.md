# Plan: do sperm whales go along with a survey ship from one station to the next?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code, 24 December 2026. Written before the order of whale days was looked at.

## Question

Off Alaska sperm whales take fish from longlines, which are long fishing lines with hundreds of hooks. A yearly survey ship fishes one station a day along the edge of the shelf and notes if sperm whales are at the ship. **After a day with whales, are whales at the next station more often than the place, the year and the distance give?** If yes, whales go along with the ship.

This matters here because a ship that hauls makes a sound that whales come to. In [Thode and others (2007)](https://doi.org/10.1121/1.2749450) whales arrived when a ship's engine was cycled with no fishing gear near. This plan tests only the travelling, not the sound.

## What is known in print

- [Straley and others (2014)](https://doi.org/10.3354/esr00595) put satellite tags on 10 whales. Seven stayed in the Gulf of Alaska. Two of them, both tagged in 2007, "closely followed" **this very survey ship** northward along the slope. So it happens. How common it is, nobody has said.
- [Hill and others (1999)](https://repository.library.noaa.gov/view/noaa/61384): on several trips of fishing boats off Alaska the same whales, known by scars, followed for days.
- [Janc and others (2018)](https://doi.org/10.1016/j.fishres.2018.04.019), Crozet and Kerguelen, 22,162 sets: robbing was less likely after the ship had moved more than 60 km.
- [Towers and others (2018)](https://doi.org/10.1093/icesjms/fsy118), South Georgia: one tagged sperm whale stayed with a ship for 6 days and 182 km.
- [Sigler and others (2008)](https://doi.org/10.1111/j.1748-7692.2007.00149.x), this survey, 1998 to 2004: whales on 16% of days. We read only the abstract. We found no test of day after day in this survey, but cannot exclude one.

Closest work in this project: [T-2624](https://github.com/DenisSergeevitch/whales2human/pull/2624), same table, about the spread of robbing over years. It did not look at neighbouring days. No sound recording is shared with any work here.

## Explanations and what separates them

| Explanation | Neighbour stations 1 day apart | Neighbour stations 3 or more days apart |
| --- | --- | --- |
| **Whales go along with the ship** | alike, beyond place and year | less alike, although as close |
| Same good water, no following | alike | as much alike |
| Whales roam by themselves | a little alike | about as much alike |
| Good years, good stations | taken out | taken out |

The ship usually goes on to the next station the next day. At some places it does not: it goes to port, or fishes two stations in a gully (an underwater valley across the shelf) first. These places are the comparison.

## Data

| Source | Use |
| --- | --- |
| NOAA Longline Sablefish Survey, [InPort 17218](https://www.fisheries.noaa.gov/inport/item/17218), file of 8 December 2021, SHA-256 `a2176be24efed57c6b3e8aa9e8ea354216a71e27e839c578a40ce6227369725a`. We use the small table that T-2624 took from it, SHA-256 `bcf5d1b9a4cb2b27f807423692d2444f2d2d8a4559322e83bd6f24409dda8083` | dates, places, whales, 1998–2017 |
| NOAA cruise reports 2018 to 2023 and 2025, SHA-256 in `follow.py` | dates from "Set information by station and haul", whales from "Stations that had sperm whales", 2018–2023 and 2025 |

US government data, no restriction stated. No survey in 2024.

## Rules

- **Station-day.** The 33 stations on the slope from 108 in the east to 76 in the west, 27 survey years. 888 station-days; three are missing, all in 2025. The gully stations, 120 to 149, are left out: they are shallow, and 95% of whales were seen over the slope. The days spent there count as days.
- **Whales.** `mammal_sighting` is S (to 2017), or the station is in the report's table (from 2018). Yes or no; the survey file does not say how many.
- **Date.** The date of the haul. If a report gives two dates, the earlier.
- **Place.** Median of the listed positions. Distance is measured along the slope, as the sum of steps from station to station (sphere, radius 6,371 km).
- **Surprise.** Expected chance p = (stations with whales that year × years with whales at that station) / all station-days with whales, cut to 0–0.95. Surprise = (seen − p) / √(p(1−p)), with p(1−p) at least 0.03.
- **Pairs.** All pairs of stations in the same year less than 220 km apart: 2,923. For each, the product of the two surprises. It is positive when both had whales, or both had none, against expectation.
- **Day link.** Ordinary least squares of the products on four columns: 1; exp(−km/40); exp(−km/120); 0.5^days (days cut at 60). The day link is half of the last coefficient: the extra likeness of two stations one day apart, beyond their distance.
- **Sections.** Four parts of the slope between the usual port calls: 108–97, 96–89, 88–82, 81–76.

## Decision

- **Yes, whales go along:** day link at least **0.20**, above 0.10 without any single year, and above 0 without any single section.
- **No, not as many as a third of them:** day link below **0.10**.
- **Undecided:** everything else.

## Counts, made without looking at whales ([schedule.txt](schedule.txt))

| Neighbours along the slope (27 to 93 km) | Pair-years |
| --- | ---: |
| 1 day apart | 600 |
| 2 days, mostly with a gully day between | 134 |
| 3 or more days | 124 |

- **The order hardly ever changes.** The ship goes from east to west in 836 of 858 cases. Of the 22 others 10 are in 2025, when it fished every second or third station on the way out and the rest on the way back.
- **So the same pair is rarely seen both ways.** The 124 long gaps come mostly from four places: 97–96 (port), 89–88 (port), 87–86 (two gully days), 82–81 (port in some years). The test compares places more than years. We could not do the cleaner test, the same pair with and without a break, with useful strength.
- 600 of 858 neighbour pairs (70%) meet the condition of the claim: the ship arrives the next day.

## Can the test tell? Made-up whales on the real schedule

1,000 made-up surveys a line ([selftest.txt](selftest.txt)). Whales roam round their own centre on a line along the slope and come to the ship within 15 km. With 60 km and 5 days they move about 36 km net in a day; tagged whales there swam about 30 km a day. From the real table the program takes two margins only: years with whales by station, and stations with whales by year.

| No following | Yes | No | Undecided |
| --- | ---: | ---: | ---: |
| Whales roam 60 km | **1.0%** | 92% | 7% |
| Whales stay within 25 km | 0.3% | 93% | 7% |
| Groups of 3 | 1.5% | 86% | 12% |
| Groups of 6 | 2.8% | 83% | 15% |
| Groups of 6, roam 100 km, new place in 10 days | **3.5%** | 84% | 13% |
| Groups of 6, new place in 3 days | 2.8% | 79% | 19% |
| Good and bad blocks of coast each year | 1.4% | 90% | 9% |

| Following | Yes | No | Undecided |
| --- | ---: | ---: | ---: |
| 40% of whales, each stays on with chance .9 a day | **75%** | 6% | 19% |
| 40%, .9, lost when the ship is in port | **95%** | 0.3% | 5% |
| 30%, .9, lost in port | **90%** | 1% | 9% |
| 20%, .9, lost in port | 76% | 5% | 19% |
| Every whale, .5 a day | 88% | 2% | 10% |
| Every whale, .4 a day | 73% | 6% | 21% |
| Every whale, .3 a day | 49% | 16% | 36% |
| Every whale, .2 a day | 24% | 39% | 38% |

**Where the size comes from.** Two of seven tagged whales (29%) followed this ship, in 2007 alone two of six. So 30 to 40% that stay on for days is the plausible size. The test finds it in 75 to 95% of surveys. It is a small sample, and whales were tagged beside ships.

| Planted artefact | Yes |
| --- | ---: |
| Good and bad blocks of coast end exactly at the ports | 1.4% |
| Eager and slack observers, who change at the ports | 4.4% |
| Spells of about 2 days in which whales are seen more easily (weather) | 3.7% |
| Strong spells of that kind | **22%** |
| Observer writes yes without whales in 1 of 5 cases after a yes | **16%** |

The last two can fool the test. A yes would have to live with them.

## Planned checks, which do not change the verdict

1. Day link from pairs inside one section only. A change of observers at the port cannot make it.
2. Day link for stations with damaged fish only. Damage is a thing on deck, less open to a habit of writing yes.
3. Plain counts: whales at the western neighbour after whales, and after none, at 1, 2 and 3 or more days.
4. All 32 neighbour pairs, without one year, without one section.

**The mirror in time cannot help here.** The likeness of two days is the same in both directions, by the way it is made. If whales go along, yesterday also "foretells" from tomorrow. We say this in advance and give no mirror result as support.

## What we had already seen

- The result of T-2624: mean distances of robbed stations, and pooled counts of visits with whales far from Yakutat by period.
- The total: 396 of 888 station-days with whales (45%). The program used the margins for the made-up whales; we printed only this total.
- Earlier trials, on made-up whales only: a simple difference between 1 and 3 or more days (sd 0.10 to 0.13, weaker), and limits of 0.15, 0.17 and 0.20. We took 0.20 because of the artefacts.

We have not looked at any pair of days, any station's row, or any list of whale stations by date.

## What this cannot show

- **Which whales.** Nobody is named. The same whales, or others waiting ahead, look alike.
- **Why.** They may follow the sound, the smell, the food or the habit. A sound test would need a silent ship, or a played engine, and named or tagged whales on the way.
- Anything about codas.

## Notes added after the score, 24 December 2026

The text above is as it was before the score. These notes come from the review and change no rule.

- **Two of eight, not two of seven.** Straley and others count eight tagged whales that did not leave the Gulf of Alaska: four in the east, three that went north and one that visited northern British Columbia. That is 25%, or 33% in 2007 alone.
- **"About 30 km a day"** is the table of Straley and others (2014), where the medians of single whales run from 14 to 57 km a day inside the Gulf. Wild and others ([2024](https://doi.org/10.3389/fmars.2024.1394687)) give 33 km a day there.
- **No fault that favours "no" was planted.** If the places with long gaps are alike for a reason of their own, the rule wrongly says "no" in 12 to 23% of made-up surveys with 30% followers ([output](review_worlds.txt)).
- **The followers here are at the ship every day.** With 30% that follow for about two days, or are seen on half their days, the rule says "no" in 43% and 26%.
- **The planned checks depend on the last two survey years**, as @DenisSergeevitch found. Pairs inside one section give 0.08 with all years, 0.17 without 2025 and 0.23 without 2023 and 2025 ([output](years.txt)). The day link stays below 0.10.
- **The table can be made without T-2624** by [extract.py](extract.py), which gives the same bytes.
