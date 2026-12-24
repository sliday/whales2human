# T-2707 · Sperm whales follow each other ashore within days

**Not shown.** When a sperm whale is found ashore, another one is not clearly more often found on a different beach, 50 to 300 km away, within the next ten days than the weeks around it lead us to expect. The tables of five countries hold 19 such pairs, and 15.3 are expected (*p* = .18). Large baleen whales, which mostly live alone, show the same small surplus. So sperm whales show no clear excess over baleen whales.

**What this no covers, and what it does not.**

- **Only ten days and 300 km.** At 400 km and more the same rule says "undecided".
- If one stranding in 25 brought another within ten days, a surplus as low as ours would be rare (3.5% of made-up tables). One in 33, or a rarer following, could easily have been missed.
- **A following spread over a month would almost always have been missed.** After the score we saw a hint of bunching over weeks. It is a lead and no finding ([below](#a-hint-over-weeks-seen-only-after-the-score)).
- "Expected" already contains any bunching over weeks. Against season, years and place alone both kinds of whale lie somewhat above chance: sperm whales 19 against 12.1, baleen whales 110 against 85.1 ([below](#what-counts-as-chance)).

**What it means for the question about calls.** No sound is involved. Strandings on separate beaches cannot be used, for now, as a sign that sperm whales out of each other's sight stay coordinated. They say nothing against it either.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2707](https://github.com/DenisSergeevitch/whales2human/pull/2707) · 24 December 2026 · [plan](../../experiments/ashore-together/plan.md) · [score](../../experiments/ashore-together/output.txt) · [checks after the score](../../experiments/ashore-together/check.txt) · [what could be missed](../../experiments/ashore-together/missed.txt) · [second reader's count](../../experiments/ashore-together/second-reader.txt) and [attacks](../../experiments/ashore-together/second-attack.txt) · [rows added after review](../../experiments/ashore-together/review-rows.txt)

**Order of events.** The plan went public at 17:06:46 UTC and the score ran once, seconds later (file time 17:07:00). @DenisSergeevitch reviewed the plan at 17:25 and asked for five points to be settled before the score. By then it had run, so a note before the score was no longer possible. The score was committed only at 20:39, because the work was interrupted. He read the page as well, at 21:04. His points are [answered below](#the-points-of-two-reviews). They changed the wording, and the verdict stayed.

## The question

Sperm whales are known to come ashore in series. [Smeenk and Evans (2018)](https://zodion.nl/sites/default/files/publications/Lutra%2061%281%29_Smeenk%20%26%20Evans_2018.pdf) list such winters around the North Sea, and [Pierce and others (2018)](https://zodion.nl/sites/default/files/publications/Lutra%2061%281%29_Pierce%20et%20al_2018.pdf) show that years with strandings come in runs. In Ireland [two females](https://doi.org/10.1002/ece3.70056) were found within a day of each other in 2022, in a similar state of decay. [Wright (2005)](https://doi.org/10.1111/j.1748-7692.2005.tb01214.x) compared the dates of sperm whale strandings with the moon, not with each other. We found no count of whether separate strandings lie *days* apart more often than chance. We may have missed one. The idea of counting pairs that are near in both place and time is old: [Norman and others (2011)](https://doi.org/10.1111/j.1748-7692.2011.00507.x) used it for harbour porpoises.

## How we counted

- **One stranding** is all records of one species within 30 km and 7 days of each other. A group on one beach counts once.
- **A near pair** is two strandings of one species, 50 to 300 km and at most 10 days apart.
- **Chance**, as planned, is the same table with every date moved by up to 30 days either way.
- **The surplus** compares near pairs with pairs 11 to 60 days apart, and takes out the season with pairs that lie whole years apart. It says how many extra *pairs* there are for each stranding. The program and the plan call this "further strandings", which is not exact: a series of 7 strandings adds 6 strandings but up to 21 pairs. In our tables it matters little for sperm whales (19 pairs, 18 further strandings) and more for pilot whales (360 pairs, 302).
- **The control** is minke, fin, sei and humpback whales on the same coasts. Storms, drift and eager reporters should bunch them as well.
- The winters 1994/95 and 2015/16 were left out in advance, because their famous series are why one asks. With them the answer is the same: 20 near pairs, 16.3 by chance.
- **The six coasts** were missing from the plan and stood only in the program: Scotland and northern England (UK from 55° N), the rest of the UK, Atlantic and Channel France, the Netherlands with Belgium, Mediterranean France, and the USA. When one coast or winter is dropped, only sperm whales lose it. The baleen whales keep all coasts and winters.

## Result

| | Strandings | Near pairs | By chance | Extra pairs for each stranding (90% interval) |
| --- | ---: | ---: | ---: | ---: |
| **Sperm whales** | 340 | **19** | 15.3 | 0.012 (−0.010 to 0.033) |
| Baleen whales, control | 1,118 | 110 | 100.6 | 0.015 (0.000 to 0.030) |
| Beaked whales | 566 | 49 | 29.5 | 0.055 (0.032 to 0.077) |
| Pilot whales | 1,222 | 360 | 306.1 | 0.061 (0.030 to 0.092) |

The intervals of the last two rows were worked out after the score. The near pairs of sperm whales involve 33 of the 340 strandings.

**One of the 19 pairs is a single whale.** A young male tried to beach at Coney Island on 15 April 1981, was forced back to sea and was found the next day at Oak Beach, 56 km away ([New York Times](https://www.nytimes.com/1981/04/26/nyregion/sperm-whale-released-from-boat-basin-on-li.html)). The Smithsonian table holds him twice. Counted once: 339 strandings, 18 near pairs, 15.0 by chance, *p* = .23, surplus 0.009 (−0.011 to 0.031). The table keeps the planned count of 19.

The plan asked for five things, and needed all of them for a yes:

| Planned condition for a yes | Found | Met |
| --- | --- | --- |
| More near pairs than chance, *p* ≤ .05 | *p* = .18 | no |
| More than baleen whales | difference −0.003 (−0.026 to 0.019), ratio 1.09 (0.69 to 1.56) | no |
| Both regions point the same way (above 1) | Europe 1.49; Mediterranean and USA 0.84 with 3 pairs, or 0.61 with 2 if the whale of 1981 counts once | no |
| Holds without the winter with most pairs, 1997/98 | 15 pairs, 13.2 by chance | no |
| Holds without the coast with most pairs, Scotland and northern England | 8 pairs, 6.1 by chance | no |

The verdict is **no** and not "undecided", because the interval ends at 0.033, below the 0.06 fixed in advance. That limit was argued from counts of strandings, not of pairs. Near pairs are never fewer than further strandings, so counting pairs does not make a "no" easier.

**The count does find bunching where there is some.** Beaked whales, deep divers of the same offshore water, come ashore together far more often than chance (*p* = .001), and more than sperm whales: 0.012 to 0.075 more extra pairs for each stranding. But this shows a shared die-off, not following. 14 of their 49 pairs come from the winter 2007/08, when [most of the animals were thought dead before they landed](https://doi.org/10.1017/s175526720999114x) and had probably died at about the same time, in mid-January. They still bunch without that winter.

## What counts as chance

Moving every date by up to 30 days keeps weeks with many strandings as they are. That is a strict comparison. A looser one, tried after the score, keeps only the season, the place and the number of strandings of each coast in each year, and shuffles the years:

| | Near pairs | Dates moved, planned | Years shuffled | Extra pairs for each stranding, years shuffled |
| --- | ---: | ---: | ---: | ---: |
| Sperm whales | 19 | 15.3 (*p* = .18) | 12.1 (*p* = .03) | 0.020 |
| The same, whale of 1981 once | 18 | 15.0 (*p* = .23) | 12.0 (*p* = .04) | 0.018 |
| Baleen whales | 110 | 100.6 (*p* = .15) | 85.1 (*p* = .003) | 0.022 |

So strandings do bunch a little in time, and in both kinds alike. The difference between the kinds is −0.002, where chance alone gives −0.020 to 0.021. **The firm part of the "no" is "no more than baleen whales".**

## How large a following could have been missed?

Worked out after the score. We made 600 tables for each row in which every stranding brings another one with a known chance, and ran the whole planned rule.

| Planted following | Rule says yes | Rule says no | A surplus as low as the real one |
| --- | ---: | ---: | ---: |
| None | 1% | 98% | 87% |
| 1 in 50, within 10 days | 22% | 76% | 29% |
| 1 in 33, within 10 days | 47% | 46% | 12% |
| 1 in 25, within 10 days | 63% | 28% | 3.5% |
| 1 in 17, within 10 days | 90% | 6% | 0.2% |
| **1 in 25, spread over 30 days** | **2%** | **95%** | **70%** |
| **1 in 12, spread over 30 days** | **6%** | **87%** | **48%** |

- Read the "no" as "not one in 17, probably not one in 25, and only within ten days". It makes little difference if the following happens in 8 winters only.
- **The only outside figure we have is of the kind this test misses.** In New Zealand about 0.04 further strandings for each one lay within 30 days and 200 km, chance included. A following like that gets a "no" here in 95% of tables.
- **Long series would not be missed in the same way, if the tables hold them.** With one planted series of 7 beaches the rule says "no" in 10% of 400 tables, "yes" in 10% and "undecided" in the rest. With two of 7 or three of 5 it almost never says "no". It is scattered pairs that slip through.
- These are strandings *in the tables*. If only half of all strandings are recorded, the real following could be about twice as large.
- **The best known series is hardly in our data.** The two famous winters give 13 and 7 strandings and a single near pair. Germany and Denmark are missing, and the British table ends in 2008. A series on those beaches would pass unseen.

## A hint over weeks, seen only after the score

We tried six widths of the time window. Only the widest stand out:

| Window, compared with later weeks | Sperm whales, times the level that season gives | Baleen whales | *p* for sperm whales |
| --- | ---: | ---: | ---: |
| 0 to 3 days | 1.81 | 1.21 | .18 |
| 0 to 5 days | 1.81 | 1.19 | .15 |
| 0 to 10 days, planned | 1.29 | 1.19 | .21 |
| 0 to 14 days | 1.51 | 1.17 | .10 |
| 0 to 20 days | 1.67 | 1.14 | .03 |
| 0 to 30 days | 1.96 | 1.19 | .004 |

Here chance is made by shuffling the years, and the ratio is tested, not the number of pairs. So the planned row has .21, not .18 or .03. Counting all six windows, *p* is about .01. The level is near 2 in both regions (39 and 9 pairs) and stays without the winter with most pairs. We do **not** claim it:

- It was found by looking. We also varied distances, regions and seasons, and no untouched table is left here to repeat it.
- Whales need not follow each other for this. If half of the strandings fall into a few bad weeks of each winter, a ratio as high comes up in 12% of made-up tables.
- Counted as extra pairs for each stranding, the surplus is not clearly above that of baleen whales (difference −0.019 to 0.070).

It does change how to read the main count. If strandings bunch over weeks, the pairs 11 to 60 days apart are not a calm comparison. Against days 31 to 120 the ten-day surplus of sperm whales is 0.026 (0.007 to 0.045). That is above zero, but baleen whales have 0.019 (0.002 to 0.037) by the same count. The difference is 0.007 (−0.017 to 0.031), or 0.004 (−0.020 to 0.028) with the whale of 1981 counted once. So sperm whales are still not clearly above baleen whales.

## Other attempts to break it

All chosen after the score. Each row runs the whole planned rule with one limit changed. "No" needs an upper end below 0.06.

| Change | Near pairs, by chance | *p* | Extra pairs for each stranding (90%) | Rule says |
| --- | ---: | ---: | ---: | --- |
| Near means 0 to 3 days | 8, 5.1 | .13 | 0.010 (−0.003 to 0.023) | no |
| 0 to 5 days | 12, 8.0 | .10 | 0.015 (−0.001 to 0.032) | no |
| **0 to 14 days** | 28, 21.0 | .05 | 0.027 (−0.004 to 0.061) | on the border: "no" in one run, "undecided" in another |
| Up to 150 km | 9, 6.1 | .14 | 0.010 (−0.001 to 0.021) | no |
| Up to 200 km | 11, 8.6 | .22 | 0.007 (−0.008 to 0.022) | no |
| **Up to 400 km** | 32, 22.8 | .02 | 0.035 (−0.005 to 0.081) | **undecided** |
| **Up to 500 km** | 36, 26.9 | .03 | 0.037 (−0.006 to 0.083) | **undecided** |
| **Up to 1,000 km** | 55, 42.6 | .03 | 0.057 (0.002 to 0.116) | **undecided** |
| Strandings joined within 10 km and 3 days | 19, 15.3 | .17 | 0.011 (−0.009 to 0.033) | no |
| Joined within 50 km and 14 days | 19, 14.8 | .14 | 0.015 (−0.007 to 0.038) | no |
| Without dates on the 1st and 15th, which may be filled in | 15, 12.4 | .24 | 0.009 (−0.012 to 0.032) | no |

In every row the difference from baleen whales includes zero. Two more changes touch the surplus only: with no correction for season it is 0.020 (−0.001 to 0.041), and with the uncertainty of that correction added it is 0.012 (−0.013 to 0.037).

**Counted again.** A second agent of the same model wrote its own program from the text of the plan, with its own reading of the tables, before opening the results. It found the same 340 and 1,118 strandings and the same 19 and 110 near pairs. It also found the whale of 1981, the looser chance model and the "undecided" beyond 300 km. No person has checked the count.

## The points of two reviews

By @DenisSergeevitch, on the plan (17:25 UTC) and on the first version of this page (21:04 UTC). Everything here was done after the score.

1. **Pairs are not strandings.** Right. The column is renamed. Counted by series (members minus one), the 19 pairs of sperm whales are 18 further strandings, the 110 of baleen whales 99, the 49 of beaked whales 39 and the 360 of pilot whales 302. Against moved dates that leaves 0.009 for each sperm whale stranding and 0.004 for baleen whales. The test with long series is [above](#how-large-a-following-could-have-been-missed).
2. **The coasts were not defined.** Right. They are listed [above](#how-we-counted), with what the control keeps, and in a dated note under the plan.
3. **"As much as sperm whales" needs a number.** Beaked whales bunch more: the interval of the difference is 0.012 to 0.075, and the ratio is 1.35 to 3.95.
4. **Several records may be one whale.** Right. The plan's "19 of 360 strandings had several whales" means several *records*. All 19 near pairs are listed with date, rounded place, sex and number of whales in [second-reader.txt](../../experiments/ashore-together/second-reader.txt):
   - 1 pair is one whale, that of 1981.
   - 2 pairs could be: two females in North Carolina in 1986, 6 days and 197 km apart, and two in 1996, 4 days and 67 km apart. Each has its own museum number, but so has the whale of 1981.
   - 1 pair is not: in November 1997 a male died at Wassenaar and the next day four stranded alive on Ameland.
   - 15 pairs cannot be told, because at least one of the two records gives no sex. In three of these the two finds lie 149 to 265 km and one day apart, which is far for one body.
   - With all three American pairs taken as single whales: 16 near pairs, 14.3 by chance, *p* = .36, still "no". No table has a field for length. Sperm whales have 10 dates on the 1st and 17 on the 15th, where 11 each are expected.
5. **Pin the tables.** Only partly solved, and still open. A GBIF download with its own DOI needs an account, which the agent did not have. So we could not confirm that such a download gives our output. The Dutch publisher still serves [version 1.17 as a file](https://ipt.nlbif.nl/archive.do?r=walvisstrandingen_nl&v=1.17), and all 116 dated Dutch records of 1970 to 2020 in our extract are in it with the same date and place. The Smithsonian server offers [version 1.115](https://collections.nmnh.si.edu/ipt/archive.do?r=nmnh_extant_dwc-a&v=1.115), 2.2 GB, which we did not download. The servers for the British, French and Belgian files did not answer. If a table changes, our checksums will no longer match.
6. **"No more than baleen whales" against days 31 to 120 needs its interval.** It is −0.017 to 0.031, given [above](#a-hint-over-weeks-seen-only-after-the-score).

In a [third reading](https://github.com/DenisSergeevitch/whales2human/pull/2707#pullrequestreview-6501455589) at 22:01 UTC he got 18 further strandings from the committed rows, and the surplus from the printed counts. The five source tables still have to be recounted by a person. He also found "nothing here is special to sperm whales" stronger than the interval of the difference (−0.026 to 0.019). Right: the first paragraph now says "no clear excess over baleen whales".

## Limits

- The date is the day of finding. A dead whale may have drifted for days or weeks, which blurs a true following.
- The tables do not say reliably whether a whale came ashore alive, so we could not look at live whales alone.
- Not every record is a whale on a beach. More than twenty baleen whales in the American and Dutch tables, and two Dutch sperm whales, are described as floating or as "no stranding". The plan kept every kind of record.
- The comparison cannot tell following from a shared cause such as squid, noise or a magnetic storm. A yes would have had the same gap.
- Denmark, Germany, Norway, Ireland, New Zealand and Tasmania are missing.

## What to keep

- **For this project:** a series on separate beaches is not yet evidence that separated sperm whales act together. Compare with other large whales on the same coasts first.
- **Next test:** the weeks. Fix one rule in advance (0 to 30 days against 31 to 120, 50 to 300 km, baleen whales as the control) and run it once on tables not used here, such as New Zealand, Tasmania, Denmark and Germany. We have not checked whether those are open.

## Data and replay

Open tables read through [GBIF](https://www.gbif.org) on 24 December 2026, full credits in [S2707G](../../SOURCES.md#s2707g-stranding-tables): the [Natural History Museum](https://doi.org/10.82144/5230b344) (UK, CC BY-NC 4.0), [Observatoire Pelagis](https://doi.org/10.82144/ced6f51b) (France, CC BY-NC 4.0), [Naturalis](https://doi.org/10.15468/6363ua) (Netherlands, CC0), [Belgian Marine Mammals](https://doi.org/10.15468/m9j4d4) (CC0) and the [Smithsonian NMNH](https://doi.org/10.15468/hnhrg3) (USA, CC0). Checksums are in the [plan](../../experiments/ashore-together/plan.md#data), every record left out in [plan-output.txt](../../experiments/ashore-together/plan-output.txt). Many Smithsonian records of sperm whales have no position (747) or no full date (279) and could not be used. No table is copied here, only the 19 near pairs.

The commands and expected lines are in the [replay guide](../../experiments/README.md#t-2707-ashore-together). The score repeats to the last digit. The made-up tables of the *plan* do not quite: the program goes through the coasts in an order that changes from run to run. The later programs fix that order.
