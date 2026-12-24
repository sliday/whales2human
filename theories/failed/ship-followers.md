# T-2692 · Off Alaska, sperm whales do not go along with the survey ship as a crowd that is there every day

**At first sight they follow.** A survey ship fishes one station a day along the coast of Alaska, and sperm whales come to take the fish. After a day with whales, whales were at the next station in **59%** of cases. After a day without, in 29%.

**But most of this is place and year.** Some stretches of coast and some years are simply good. With these and distance taken out, stations one day apart are no more alike than stations three or more days apart. The extra is **−0.04** (range −0.18 to 0.14). By the rule fixed before the score, that is a **no**.

**What is ruled out is narrow: 30 to 40% of the whales going along and being seen at the ship every day for many days.** Looser following could hide. If as many follow but stay for only about two days, or are seen at the ship on half of their days, the survey would look much like the real one. So could fewer followers: one planned check, on pairs between two port calls, changes a lot when the last two survey years are left out ([below](#the-planned-checks-hang-on-the-last-two-surveys)).

**Single whales do follow.** Two of eight tagged whales that stayed in these waters went north behind this very ship in 2007.

No whale is named here and no sound was heard. So this says nothing about how whales find a ship, and nothing about codas.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2692](https://github.com/DenisSergeevitch/whales2human/pull/2692) · 24 December 2026 · [plan, public before the score](../../experiments/ship-followers/plan.md) · [output](../../experiments/ship-followers/output.txt) · [what changed after review](#changed-after-review)

## Why we asked

A longline is a fishing line with hundreds of hooks. In [trials off Alaska](https://doi.org/10.1121/1.2749450) sperm whales came when a ship's engine was cycled, with no fishing gear near. So a sound seems to draw them. If they also travelled with the ship for days, one could study how the sound leads them.

That some do is in print:

- [Straley and others (2014)](https://doi.org/10.3354/esr00595) tagged whales that "closely followed" the survey ship. They also compared photographs: 31 of 104 known whales were seen in the eastern Gulf of Alaska and in at least one other part of it. So many roam along the slope, with or without a ship.
- [Wild and others (2024)](https://doi.org/10.3389/fmars.2024.1394687) report 29 usable tags from 2007 to 2016. In the Gulf the whales moved about 33 km a day. The parts we read give no share that follows ships.
- [Hill and others (1999)](https://repository.library.noaa.gov/view/noaa/61384) report whales known by scars that followed boats for days. Off [South Georgia](https://doi.org/10.1093/icesjms/fsy118) one stayed with a ship for 6 days and 182 km.
- Off [Crozet and Kerguelen](https://doi.org/10.1016/j.fishres.2018.04.019) robbing became less likely once a ship had moved more than 60 km.

How common following is was open.

## Result

33 stations on the slope, 27 survey years between 1998 and 2025, 888 station-days, whales on 396 (45%). Neighbour stations lie 27 to 93 km apart.

| Neighbour stations visited | Pairs | Whales, after whales at the first | Whales, after none | Extra points | Likeness beyond place and year (range) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **1 day apart** | 600 | 161 of 271 (59%) | 94 of 329 (29%) | 31 | 0.13 (0.06 to 0.21) |
| 2 days | 134 | 44 of 70 (63%) | 27 of 64 (42%) | 21 | 0.03 |
| **3 or more days** | 124 | 31 of 52 (60%) | 29 of 72 (40%) | 19 | 0.29 (0.08 to 0.51) |

"First" is the eastern station, which the ship nearly always visits first. Ranges come from drawing whole years again 400 times (middle 95%).

**The plain percentages lean towards following**, 31 points against 19. They do not settle it. The two rows are different places, and good and bad years are mixed in. In made-up surveys where nobody follows, a difference as large as this one comes up in 26 of 100 ([output](../../experiments/ship-followers/plain.txt)).

**Likeness** takes place and year out. It is above 0 when both stations had whales, or both had none, against expectation. Following would make the top row more alike than the bottom one. It is not. But the bottom row has only 124 pairs, so its range is wide.

| | Day link |
| --- | ---: |
| **Real survey** | **−0.04** (−0.18 to 0.14) |
| Limit for "no", set before the score | below 0.10 |
| Limit for "yes" | 0.20 or more |
| Made-up surveys, no whale follows | −0.02 to 0.02 (scatter 0.10) |
| Made-up surveys, 30 to 40% follow and are at the ship daily, for about ten days | 0.29 to 0.42 (scatter 0.12 to 0.14) |

The day link is the extra likeness of two stations one day apart, beyond their distance. With years drawn again it is above the limit for "no" in 6 of 100 cases.

## The stronger support: one day apart alone

The day link leans on the long gaps, and those come mostly from four places. If these four are alike for a reason of their own, following is hidden. In the real survey they are unusually alike: only 2% of made-up surveys without following reach 0.29. We planted this fault. With 30% followers the rule then wrongly says "no" in **12 to 23%** of surveys, not in the 1% that the plan's tests gave for the same whales ([output](../../experiments/ship-followers/review_worlds.txt)).

So the day link alone does not carry the "no". The short gaps by themselves do not have this fault. **We chose this check after the score.**

| Made-up whales | Likeness 1 day apart (real: 0.13) | Surveys as low as the real one |
| --- | ---: | ---: |
| Nobody follows, whales roam singly | 0.06 | 95% |
| Nobody follows, whales in groups of 3 | 0.19 | 15% |
| 5% follow for about ten days | 0.17 | 28% |
| 10% follow for about ten days | 0.24 | 4% |
| **30% follow for about ten days** | 0.42 | **0 of 1,000** |
| The same, with the four places made alike | 0.41 | 0 of 400 |
| 30% follow for about three days | 0.28 | 0.5% |
| **30% follow for about two days** | 0.19 | **18%** |
| **30% follow, but are seen at the ship on half their days** | 0.17 | **24%** |
| 30% follow, seen on one day in four | 0.07 | 91% |
| Every whale comes along with chance 0.2 each day | 0.19 | 12% |

- **Something is left at one day.** 0.13 is higher than single roaming whales give in about 95 of 100 surveys. Small groups, or a few followers, would do. This survey cannot tell which.
- **It is far below a crowd of daily followers.** The plain percentages say the same: with 30% followers the 31 extra points would be about 60, and no made-up survey of 1,000 was as low.
- **"One in twenty could hide, one in ten hardly" holds only for whales at the ship every day.** For whales that come and go we have no such limit.

## 2007, the year of the two tagged followers

| Days | Stations | Whales at the ship |
| --- | --- | --- |
| 12 to 21 July | 106 to 99 | on all 8 |
| **22 to 30 July** | 98 to 95 | **on none of 4** |
| 31 July to 10 August | 94 to 88 | on all 7 |

Both tags were still sending on the four empty days (they stopped on 4 and 11 August). The paper says that these whales first stayed about a week near the place of tagging and then went north behind the ship. It gives no distance to the ship day by day. So they may have been behind it. Either way, **known followers can be missing from the ship's record for days**. The test sees only whales that come to the ship.

The long runs prove little by themselves. Six of 27 years have a run of 8 or more. Made-up surveys without following have 4 to 6 such years, with 30% daily followers 14 ([output](../../experiments/ship-followers/runs.txt)).

## Every planned check

| Check | Result |
| --- | --- |
| Without any one year | −0.07 to −0.01. No single year changes the verdict |
| Without one of four sections, from the east | −0.01, −0.18, −0.01, **0.13**. Without the last, stations 81–76, the number would be "undecided": higher than in 95% of made-up surveys without following, and as low in 14% of those with 30% followers |
| Only pairs between two port calls | 0.08, but unstable, see below. Followers give 0.25 to 0.35 on average, none give about 0 |
| Only stations with damaged fish (296) | −0.03 |

### The planned checks hang on the last two surveys

@DenisSergeevitch counted 1998 to 2022 again from the NOAA files and found that the checks move when 2023 and 2025 are left out. We get the same numbers ([program](../../experiments/ship-followers/years.py), [output](../../experiments/ship-followers/years.txt)).

| | All 27 years | Without 2025 | Without 2023 and 2025 |
| --- | ---: | ---: | ---: |
| Station-days, with whales | 888, 396 | 858, 384 | 825, 365 |
| **Day link** (no below 0.10) | **−0.04** | **−0.01** | **0.02** |
| Without one more year | −0.07 to −0.01 | −0.04 to 0.04 | −0.01 to 0.07 |
| Without one section, from the east | −0.01, −0.18, −0.01, 0.13 | 0.09, −0.15, 0.10, 0.11 | 0.12, −0.10, 0.13, 0.14 |
| **Only pairs between two port calls** | **0.08** | **0.17** | **0.23** |
| Only stations with damaged fish | −0.03 | 0.10 | 0.12 |
| The same, only between port calls | 0.00 | 0.24 | 0.26 |
| Likeness 1 day apart | 0.13 | 0.13 | 0.14 |

- **The verdict by the rule stays "no" in all three columns.**
- **The check between ports is unstable.** Without the two years it is 0.23. Without following that comes up in 2 to 5% of made-up surveys. With 20 to 30% daily followers the mean is 0.21 to 0.26. So this check can no longer be read as support for "no". Without the two years it leans towards some following.
- **Leaving out any of three sections** would then make the score "undecided".
- **The likeness one day apart hardly moves.** With 20% daily followers it was as low as the real one in 1 of 1,000 made-up surveys without these years, with 30% in none.
- 2025 is unusual. The ship fished every second or third station on the way out and the rest on the way back, so many neighbours were visited far apart in time. That makes it a useful year for this question, and one year has much weight.

## Other checks, after the score

- **If a sixth of the whale days had been missed at random**, daily following by 30% would still show.
- **Other ways to measure.** Five shapes of the day link and three distance curves give −0.06 to 0.00. A logistic model with place and year finds no extra chance after one day either (−0.21, error 0.33).
- **By period** the link is −0.10, 0.09 and −0.12 (1998–2006, 2007–2015, 2016–2025). The middle one is the period of the tags. We make nothing of it: the scatter of a third of the data is larger.

[Program](../../experiments/ship-followers/after.py), [output](../../experiments/ship-followers/after.txt).

## Limits

- **The order of stations hardly ever changes**, from east to west in 836 of 858 cases. The best test, the same pair with and without a break, was not possible. We compare places with places.
- **The made-up whales are simple.** They live on a line and come to the ship within 15 km. All shares above depend on this.
- **"30 to 40%" is a rough upper guess.** It comes from two whales among eight, or among the six of 2007. All but one were tagged while beside fishing ships, so they were whales that like ships.
- **The mirror in time is no help**, as the plan says: likeness of two days is the same in both directions.
- **The file we used has whales as yes or no.** The survey also wrote down how many there were when fish were damaged ([Schakner and others 2014](https://doi.org/10.1371/journal.pone.0109079)), but not which. Numbers would make a stronger test.
- One survey ship a year that moves about 50 km a day. Fishing boats often stay on one ground, and whales may well stay with them there.
- We saw T-2624's pooled counts and the total of 396 before the plan.

## What would settle it

- **How many follow:** which whale was at which station on which day. Biologists worked on board from 2006 to 2011, except 2008, and photographed whales (Straley and others 2014). Tag positions beside the ship's dates would do as well. The [data page](https://github.com/LaurenWild/UAF_PhD_Ch3) named in Wild and others (2024) was empty on 24 December 2026. We found no open copy of either and have not asked. The numbers of whales per station would also help.
- **That sound leads them:** [Wild and others (2017)](https://doi.org/10.1016/j.fishres.2017.08.017) played the sounds of a hauling ship from a buoy. The farther the buoy was from the real haul, up to 14 km, the fewer whales were at the haul. The next step would be known whales over several days, and a ship whose sound changes while its fishing does not.

## Replay

```sh
# TABLE: station_rows.csv, made from the NOAA file by extract.py; REPORTS: the cruise reports 2018-2023 and 2025 as 2018.pdf ...
cd experiments/ship-followers
python3 -I follow.py schedule TABLE REPORTS      # days and distances only
python3 -I follow.py selftest TABLE REPORTS 1000 0   # made-up whales that do not follow; 1 for followers, about 90 s each
python3 -I follow.py score TABLE REPORTS         # 2 s; expect day link -0.042, VERDICT: NO
python3 -I after.py TABLE REPORTS 1000           # 3 min
python3 -I runs.py TABLE REPORTS                 # longest runs of stations with whales
python3 -I check.py TABLE REPORTS                # second count, no numpy
python3 -I review_check.py TABLE REPORTS         # the reviewer's own count and the ranges, no numpy
python3 -I review_worlds.py TABLE REPORTS        # the reviewer's made-up whales, about 2 min
python3 -I plain.py TABLE REPORTS                # plain percentages when nobody follows, 40 s
python3 -I years.py checks TABLE REPORTS         # planned checks without the last years, 1 min
python3 -I years.py rows TABLE REPORTS           # writes the rows of 2023 and 2025
```

Needs numpy and `pdftotext`. The programs check the SHA-256 of the inputs. How to get them: [sources](../../SOURCES.md#s2692l-longline-survey-ship-day-by-day). NOAA's library refuses some automated downloads of the 2023 and 2025 reports. The dates and whale stations we read from them are in [stations-2023-2025.csv](../../experiments/ship-followers/stations-2023-2025.csv), 63 rows.

## Checks

The author's second program gives the same 888 and 396, the same counts in all three rows and the same −0.042 ([output](../../experiments/ship-followers/check.txt)). The number of whale stations read from each report agrees with the number in its text in all seven.

A second agent of the same model reviewed the study. It wrote its own program from the text of the plan and got the same counts and the same −0.042 ([program](../../experiments/ship-followers/review_check.py), [output](../../experiments/ship-followers/review_check.txt)). It did not recompute the checks without a section, inside sections and on damaged fish.

@DenisSergeevitch [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2692#pullrequestreview-6498578066) 1998 to 2022 from the NOAA file and reports: 825 station-days, 365 with whales, day link 0.02. That agrees with our program on those years. The full score with 2023 and 2025, and this version of the page, have not been checked by a person.

## Changed after review

24 December 2026. The score and the verdict by the rule are unchanged. The wording is narrower.

From the review by @DenisSergeevitch:

- Every planned check is now also given without 2025, and without 2023 and 2025. The check between ports turned out unstable.
- "The ship is not the reason" and "nothing is left" are withdrawn. They said too much.
- The source entry and the step that makes the table are now here, and no longer only in [#2624](https://github.com/DenisSergeevitch/whales2human/pull/2624).
- The dates and whale stations of 2023 and 2025 are posted.

From the review by a second agent:

- The first version said of stations three or more days apart "it is the same: 60% and 40%" and "the ship is not the reason". The plain table does not show that. The gap is 31 points against 19.
- It gave "one whale in twenty could hide" without saying that this holds only for whales at the ship every day.
- It named the two long runs of 2007 and left out the four empty stations between them.
- It gave 0.3 to 6% as the chance of a wrong "no". A fault that favours "no" had not been planted. With it the chance is 12 to 23%.
- It said that nothing is left at one day. A little is.
- It said that two of **seven** tagged whales that stayed followed the ship. Straley and others count eight that did not leave the Gulf. The plan has the same slip and now a dated note.
- Added: ranges, earlier work by Wild and others and the photographs of Straley and others, and that the survey also counted whales.

Data: NOAA Alaska Fisheries Science Center, Auke Bay Laboratories, [Longline Sablefish Survey](https://www.fisheries.noaa.gov/inport/item/17218) and its cruise reports by C. Lunsford, C. Rodgveller, P. Malecha, K. Siwicke and others. US government data, no restriction stated. [Full credit](../../SOURCES.md#s2692l-longline-survey-ship-day-by-day).
