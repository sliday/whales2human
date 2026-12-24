# T-2551 · Do sperm whales near each other take the same course in every sea?

**Mostly yes, but nobody can say how strongly in the next one.** Six new seasons off the Bahamas, the Azores and in the Gulf of California have enough days to judge. In all six, two whales within 20 km of each other moved alike over the next half day or longer. The average is **+0.90** (+0.71 to +0.97) on a scale from -1 to 1. It is not a quirk of the Gulf of Mexico, where the day-long rule was first used.

**A seventh season does not fit.** Azores 2023 has 4 days, one too few for our rule. Our plan left two details open, and with either one read the other way this season has 5 days and lies **below 0** (-0.18 or -0.34). Five days prove little, but they are no evidence of moving alike. [More below](#two-details-the-plan-left-open).

**By our own rule the answer is "undecided".** The numbers run from +0.55 to +0.97. The range in which a new season should fall is **-0.08 to nearly +1**, and it is wider still if Azores 2023 counts. The rule asked for a range wholly above 0. The Azores make it that wide.

**"Undecided" is about our method as much as about the whales.** The plan left more rules open than we first said, and @siriusfreak found in review that some of them move the verdict. In 64 readings of the open rules, 44 say "undecided" and 20 say "general". Without the Azores all 64 say "general". No reading says "only here". [Every reading](#the-verdict-under-every-open-rule).

**What this changes.** Do not borrow this number for a new recording. When two whales act together, first measure how alike they are *in that recording*, and only then ask if a call did it.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2551](https://github.com/DenisSergeevitch/whales2human/pull/2551) · 24 December 2026 · [plan, public before the score](../../experiments/next-collection/plan.md) · [output](../../experiments/next-collection/output.txt) · one agent did the study, a second one of the same model [recounted it](../../experiments/next-collection/review_check.txt) · in review @siriusfreak (with Claude Opus 5.5) rebuilt all of it from the source files, and @DenisSergeevitch rebuilt both gulfs and the pooling. The numbers agree

## Why this question

Most positive results of this project come from one table or one sea, each with its own rules. Here one of them is measured with one rule in every open collection we could get. The result is that whales near each other share a course ([T-1929](shared-turn.md) by the hour in one gulf, [T-2496](https://github.com/DenisSergeevitch/whales2human/pull/2496) by the day in another).

**That tagged whales travel together is not our finding.** Groups of females are [long known](https://doi.org/10.1111/mms.12338) to do so, and the teams that tagged the whales of both gulfs reported it first:

- **Gulf of Mexico, 2002 to 2005.** [Ortega-Ortiz, Engelhaupt, Winsor, Mate and Hoelzel (2012)](https://doi.org/10.1111/j.1365-294X.2011.05274.x) measured the distance between tagged whales at positions less than 2.5 hours apart. Two females stayed together for 276 days.
- **Gulf of California, 2007.** [Irvine, Palacios, Urbán and Mate (2017)](https://doi.org/10.1002/ece3.3322) saw three whales travel within 1 km of each other for two days. Their movements at the surface were "quite synchronous", their dives mostly not.
- **A sea not used here.** In the Nemuro Strait, Japan, males were [reported to move in a coordinated way](https://doi.org/10.3389/fmars.2023.1150308) (Amano and colleagues, 2023), seen when many days are put together.

New here are one common measure for every sea, how much it varies between seasons, and the range to expect.

## Result

**Agreement** is +1 if both whales make the same movement, 0 if they have nothing to do with each other, and -1 if they go opposite ways. A step may last 0.4 to 1.6 days. **Half of the steps in the six new seasons are 12 hours or shorter** (the median by season runs from 10 to 17 hours), so "by the day" is closer to "by the half day". It counts if the whales start within 20 km of each other. What happens to the distance later plays no part. From each number we take away what two whales show that set out from the **same place on another day** (-0.01 to +0.07), so a steady coast, current or season is not the reason. Water or prey that changes from day to day is not excluded.

| Season | Agreement (95%) | Days | Pairs |
| --- | ---: | ---: | ---: |
| **Azores 2024** | **+0.55** (+0.28 to +0.74) | 21 | 5 |
| **Bahamas 2009** | **+0.97** (+0.90 to +0.99) | 9 | 1 |
| **Bahamas 2012** | **+0.97** (+0.91 to +0.99) | 7 | 6 |
| **Bahamas 2013** | **+0.92** (+0.85 to +0.96) | 22 | 19 |
| **Gulf of California 2007** | **+0.88** (+0.72 to +0.95) | 17 | 24 |
| **Gulf of California 2008** | **+0.85** (+0.66 to +0.94) | 16 | 23 |
| Gulf of Mexico 2002 | +0.81 (+0.65 to +0.90) | 45 | 30 |
| Gulf of Mexico 2003 | +0.63 (+0.40 to +0.78) | 28 | 24 |
| Gulf of Mexico 2011 | +0.85 (+0.78 to +0.90) | 41 | 20 |
| Gulf of Mexico 2013 | +0.96 (+0.90 to +0.99) | 32 | 4 |
| *Azores 2023, too few days to count* | *+0.16, or -0.18 or -0.34 on 5 days* | *4* | *3* |

| | Average (95%) | A new season (95%) |
| --- | ---: | ---: |
| **Six seasons outside the Gulf of Mexico (decides)** | **+0.90** (+0.71 to +0.97) | **-0.08 to +1.00** |
| Four seasons in the Gulf of Mexico | +0.85 (+0.41 to +0.97) | -0.79 to +1.00 |
| All ten | +0.88 (+0.76 to +0.94) | +0.21 to +0.99 |

| The plan's answers | Needed | Found |
| --- | --- | --- |
| General | range for a new season above 0, average surely above 0.3 | range fails (-0.08, and -0.7 to +0.03 under other readings), average passes |
| Only here | average surely below half of the Gulf of Mexico (+0.42) | clearly not, its lower end is +0.71 |
| **Undecided** | anything else | **this one** |

**The seasons differ by more than day-to-day noise, but the whales may not be the reason.** The scatter is 32.5 where 5 is expected. The Azores positions are rougher than the others. Give the other five seasons positions as rough as those, and the scatter falls to about 10 (5.9 to 15.0), clearly above chance in only 31% of 200 tries. Without the Azores it is 8.5 where 4 is expected, which can be chance (p = .07). All after the score.

## Two details the plan left open

**Correction of 24 December 2026, after the score.** The reviewing agent found this. The [plan](../../experiments/next-collection/plan.md) says that the error of an Azores position must be "at most 15 km". The program took both axes together. Each axis alone is an equally fair reading. The plan also does not say which whale of a pair sets the clock for a step. The program took the lower tag number. The verdict of the score stays, and [here is every reading](../../experiments/next-collection/open_choices.txt) ([program](../../experiments/next-collection/open_choices.py)):

| Error limit of 15 km | Whale that sets the clock | Azores 2023 | Rule says | Average | A new season |
| --- | --- | --- | --- | ---: | ---: |
| **both axes together** | **lower number (as scored)** | +0.16, 4 days, not counted | **undecided** | **+0.90** | **-0.08 to +1.00** |
| both axes together | higher number | -0.18, 5 days | undecided | +0.85 | -0.58 to +1.00 |
| both axes together | both at once | -0.14, 5 days | undecided | +0.85 | -0.60 to +1.00 |
| each axis | lower number | -0.34, 5 days | undecided | +0.86 | -0.71 to +1.00 |
| each axis | higher number | -0.15, 4 days, not counted | **general, just** | +0.89 | +0.03 to +0.99 |
| each axis | both at once | -0.32, 5 days | undecided | +0.85 | -0.67 to +1.00 |

- **One reading of six says "general", by a hair.** It is the one where Azores 2023 again drops out for one missing day. So the answer turns on a single season with 4 or 5 days. That season's own range is wide: -0.87 to +0.56 at its lowest reading.
- **More open rules** were found later, [see below](#the-verdict-under-every-open-rule).
- **What holds in all six:** "only here" is refuted, the average lies at +0.85 or higher, and without the Azores the rule says "general".
- **Smaller details that were only in the program:** the error of the comparison is added to the error of each season. Agreement is capped at 0.995 before it goes on the z scale. The reviewer, who worked from the plan's words, got the same steps and days, but -0.20 instead of -0.08 for the lower end.

## The verdict under every open rule

**Added on 24 December 2026, after the score, on the review of @siriusfreak.** They found that more rules lived only in our program. We rebuilt each ([program](../../experiments/next-collection/method_choices.py), [output](../../experiments/next-collection/method_choices.txt)). The verdict of the score stays "undecided", because the program was public before it. "Lower end" is the bottom of the range for a new season on Fisher's z scale. The rule needs it above 0.

| Open rule | As scored | Other reading | Lower end | Verdict |
| --- | --- | --- | ---: | --- |
| *(the score)* | | | *-0.084* | *undecided* |
| What is left out in turn to find the error | one day | **one whole meeting** | **+0.001** | **general, by a hair** |
| What counts one | one day of a meeting | **one step** | **+0.011** | **general, by a hair** |
| Both of these | | | **+0.083** | **general** |
| Day under which a pair of steps in the comparison is filed | the step met first in the file | the earlier step | -0.227 | undecided |
| | | the later step | -0.118 | undecided |
| | | the step met second | -0.186 | undecided |
| Limit for the error of an Azores position | 15 km | 14 or 16 km | -0.094, -0.080 | undecided |
| | | 10 km | +0.075 | general |
| | | 20 km (Azores 2023 comes in, -0.34 on 5 days) | -0.913 | undecided |
| | | no limit (it comes in, +0.30 on 8 days) | -0.623 | undecided |

- **A whole meeting is arguably the fairer unit.** Days of one meeting are the same whales in the same company. But a season holds only 1 to 7 meetings. Bahamas 2009 and 2012 are one meeting each, so there only the planned floor of the error is left. Our rule of "at least 5 days" then says little.
- **The filing depended on the order of rows in the source files.** The files are pinned, so the score can be repeated, but the plan's words alone do not give it. In the Gulf of Mexico the comparison is +0.07 on 390 days as scored and +0.04 on 338 days when the earlier step is taken, which needs no file order. A new plan should take the earlier step.
- **All together.** Two clocks, two readings of the 15 km, four filings, two weights and two units for the error make 64 readings. The average runs from +0.84 to +0.92 and the lower end from -0.98 to +0.25. Azores 2023 counts in 32 of them, and 3 of those say "general". Where it does not count it is 17 of 32.

So nobody should lean on the word "undecided" or on "general". What holds in every reading is that the average is high, that the link is not a matter of one gulf, and that the Azores decide the rest.

## What it is not

- **Not a slow common course.** The same whales compared a day apart do not agree: -0.03 with the other whale's day before, +0.01 with its day after (outside the Gulf of Mexico, planned). It is the same day or nothing.
- **Not the whole region drifting.** Outside the Gulf of Mexico the agreement is +0.95 below 5 km, +0.87 at 5 to 10, +0.65 at 10 to 20, +0.34 at 20 to 40, and 0.00 at 40 to 80 km (planned).
- **Not only females.** Off the Bahamas pairs of males, all of them listed as not yet adult, agree as well as pairs of females: +0.95 each (planned, 20 days each).

## How firm is it?

**The verdict hangs on the Azores and on the way we measure spread.** Planned variants, all outside the Gulf of Mexico:

| Planned variant | Says | A new season |
| --- | --- | ---: |
| Without the Azores | general | +0.51 to +0.99 |
| Within 10 km at the start | general | +0.46 to +0.99 |
| Steps of 0.4 to 0.8 days | general | +0.10 to +0.99 |
| Time backwards | general | +0.08 to +0.99 |
| Steps of 0.8 to 1.3 days | undecided | -0.42 to +1.00 |
| Direction only, speed ignored | undecided | -0.21 to +0.98 |
| Without the coarsest satellite positions | undecided | -0.61 to +1.00 |
| Without the Gulf of California (two seas not seen before) | undecided | -0.93 to +1.00 |
| Five archives instead of ten seasons, Gulf of Mexico included | not judged | -0.45 to +0.99 |

Without the Bahamas only three new seasons are left, too few for the rule. In the six variants that keep every sea, the average stays between +0.77 and +0.95. "Only here" never comes out.

**Chosen after the score** ([program](../../experiments/next-collection/attack.py), [output](../../experiments/next-collection/attack.txt)):

- **On the plain scale the range is much narrower: +0.59 to +1.** The plan worked on Fisher's z, which stretches the scale near 1. There the gap between +0.88 and +0.97 counts as large. On the plain scale the same rule would say "general". I chose the scale before the score, so the verdict stays. With six seasons no method gives a trustworthy range.
- **A simple count:** six of six new seasons lie above 0. If new seasons are like these, at least 61 in 100 will too (one-sided 95%). With all ten it is 74 in 100. If Azores 2023 counts and is below 0, it is six of seven, and at least 48 in 100.
- **Why are the Azores lower?** Partly the distance: those whales started 12 km apart on average, the others 4 to 7 km. At 10 to 20 km the Azores have +0.53 and the other new seasons +0.72, a difference that can be chance. Partly rougher positions: with errors as large as there, the other new seasons fall to between +0.69 and +0.90. The model's own error is 27 and 41% of the squared movement of the two whales. If all of it were independent and one takes it out, the Azores rise from +0.54 to +0.83, still the lowest of the six. That is an upper bound (point raised by @siriusfreak). We did not fit the model and the repository has no program for it, so we cannot check its error. Distance, rough positions and chance together may explain the gap ([above](#result)). Whether the whales themselves differ cannot be told.
- **The first two days with a tag** left out: the five new seasons that still have enough days are all surely above 0. Bahamas 2012 drops out with 4 days. Gulf of California 2008 falls from +0.85 to +0.45 (8 days), and the range gets wider.
- **Blocks of three days** instead of single days: every new season still surely above 0, the range for a new one -0.04 to +0.99.
- **The rule was hard to pass.** In made-up worlds where seasons differ as much as these seem to, it says "general" in only 56% of tries, although the link is there in every season.

**Not one shared satellite error.** Two whales placed by the same satellite pass could share its error and so look alike. Off the Bahamas the agreement is +0.98 when both ends of a step lie within five minutes of each other (20 steps) and +0.93 in the rest (122 steps). After the score, first done by @siriusfreak.

**Clocks.** The Bahamas file names no time zone. Read as local time (+5 hours) the lower end is -0.10 instead of -0.08. The Gulf of Mexico table of 2002 to 2005 holds local times that we read as UTC. Moving them by 6 hours changes no verdict and no average.

**Recounts.** A [second program](../../experiments/next-collection/check.py) by the same agent shares no code and gives the same ten numbers and ranges ([output](../../experiments/next-collection/check.txt)). It made the same unstated choices, so it could not find them. A [third](../../experiments/next-collection/review_check.py) by a separate agent of the same model, written from the plan, gives the same steps, pairs and days, and "undecided" ([output](../../experiments/next-collection/review_check.txt)). It found the first two open details, and [its further checks](../../experiments/next-collection/review_attack.txt) are used above. The recount by @siriusfreak found the others.

## What it does not show

- **No sound was recorded.** Whales that follow each other's clicks and whales that follow the same prey would look the same here.
- **The whales were tagged in company,** so "near each other" is mostly "in one group". Of all steps of pairs that report together, 26% start within 20 km.
- **Part of the answer had leaked.** Before the plan I had counted on how many days each pair stayed within 20 km. For three of the new seasons that made a "yes" likely, and [the plan says so](../../experiments/next-collection/plan.md#what-was-already-seen). The hourly result of the Gulf of California was known too.
- **Few groups.** The six seasons hold 16 meetings of whales, two seasons only one each. In Bahamas 2009 it is a single pair.
- **Not separate in every way.** "Six seasons in three seas" sounds more independent than it is. Both gulfs were tagged by one university. Tag numbers come back in the Gulf of California in 2007 and 2008, and nobody has checked that no whale does. Whales of one resident group may have been tagged off the Bahamas in both 2012 and 2013. Sea, team, tag and sex change together, so we cannot say what makes a season strong or weak.
- **Left out for too few days:** Azores 2023 (4 days, +0.10 and +0.23 in its two meetings, [but see above](#two-details-the-plan-left-open)), Bahamas 2011 (2 days, +0.98), Gulf of Mexico 2004 and 2005. If a season needs only 3 days, the average is +0.87 and the range -0.46 to +1.
- It says nothing about minutes or depth. The three README findings on [course](../../discoveries/shared-course.md), [depth](../../discoveries/shared-depth.md) and [side by side](../../discoveries/side-by-side.md) still come from one site.

## What would settle it

Two or three more seasons in other seas, best with GPS tags on whales of one group. The plan should then say how exact a position must be, which whale sets the clock, that a whole meeting is the unit of the error, and that a pair in the comparison is filed under its earlier step. The positions of **21 whales off Mauritius** ([paper](https://doi.org/10.1002/ece3.7154)) would do. The [archive it names](https://doi.org/10.5061/dryad.bnzs7h482) is not open at the moment. Do not cut the ten seasons here again.

## Data and replay

- **Gulf of Mexico.** Deborah Epperson (2012), [SWSS S-Tag Argos Telemetry](https://doi.org/10.82144/e7ae4779), OBIS-SEAMAP, [through GBIF](https://doi.org/10.15468/7pe9cx), CC BY 4.0, tags by Bruce Mate, Joel Ortega-Ortiz and colleagues. Irvine, Follett, Winsor, Mate and Palacios (2020), Movebank, CC0: [GPS](https://doi.org/10.5441/001/1.44cb3946) and [Argos](https://doi.org/10.5441/001/1.tj291471).
- **Gulf of California.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0.
- **Bahamas.** Joyce, Durban, Claridge, Dunn, Fearnbach, Parsons, Andrews and Ballance (2018), [Dryad](https://doi.org/10.5061/dryad.14v89), CC0. `ARGOS.csv` and `TAGS.csv`.
- **Azores.** Duffing Romero, Prieto, Pérez-Jorge and Silva, [tracks modelled every six hours](https://github.com/AzWhaleLab/Sperm-whale-habitats), revision `8267fd88`, for [Ecological drivers of movements and habitats of a deep diver](https://doi.org/10.1186/s40462-026-00728-9) (2026). The repository carries GPL-3.0 and names no separate terms for the data. Link only.

No source rows are included. `INPUTS` is a folder with the files at the paths listed at the top of [nextsea.py](../../experiments/next-collection/nextsea.py), which checks their hashes. It also reads `joyce-bahamas-4989990/TAGS.csv` for the split by sex, whose hash is checked since the review. The first table is made by [fetch.py of T-2496](https://github.com/NikitaZhidkov/whales2human/blob/research/passing-strangers/experiments/passing-strangers/fetch.py). [How, in words](../../SOURCES.md#s2551g-gulf-of-mexico-positions).

```sh
python3 -I experiments/next-collection/nextsea.py counts INPUTS   # counts.txt
python3 -I experiments/next-collection/nextsea.py test INPUTS     # test.txt, about a minute
python3 -I experiments/next-collection/nextsea.py score INPUTS    # output.txt
python3 -I experiments/next-collection/attack.py INPUTS           # attack.txt
python3 -I experiments/next-collection/check.py INPUTS            # check.txt
python3 -I experiments/next-collection/open_choices.py INPUTS     # open_choices.txt, the first two open details
python3 -I experiments/next-collection/method_choices.py INPUTS   # method_choices.txt, all open rules
python3 -I experiments/next-collection/review_check.py INPUTS     # review_check.txt, by the reviewing agent
python3 -I experiments/next-collection/review_attack.py INPUTS    # review_attack.txt
```
