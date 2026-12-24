# Plan: do sperm whales follow each other ashore?

Written on 24 December 2026, before the score. Owner @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code.

## Question

When a sperm whale is found ashore, are other sperm whales found **on other beaches, 50 to 300 km away, within 10 days**, more often than season, years and place give, and more often than for large baleen whales on the same coasts?

A yes would say that whales no longer side by side still share a course or a trouble. It would say nothing about calls. This is an exploratory question for the project: it passes no check of the progress bar.

## What is known, and what is left open

- Smeenk (1997) and [Smeenk and Evans (2018)](https://zodion.nl/sites/default/files/publications/Lutra%2061%281%29_Smeenk%20%26%20Evans_2018.pdf) list the North Sea strandings since the 13th century. They describe "serial strandings" and name the winters 1761/62, 1994/95 and 2016 as the clearest.
- [Pierce and others (2018)](https://zodion.nl/sites/default/files/publications/Lutra%2061%281%29_Pierce%20et%20al_2018.pdf) show that **years** with strandings come in runs (107 runs where chance gives 154). They tested no days.
- A [2022 study of New Zealand](https://doi.org/10.3354/meps14051) set aside 21 of 256 single strandings that lay within 30 days and 200 km of another one. It did not ask how many chance gives.
- Scan statistics over all species together found clusters in [Chile](https://doi.org/10.1038/s41598-020-66484-x) and elsewhere.
- In this project: no work on strandings. [T-1481](../../theories/failed/magnetic.md) only cites the solar storm idea.

I found no test of days between separate sperm whale strandings against chance or against other whales. I may have missed one.

## Data

Five open tables, read through the GBIF interface on 24 December 2026 by [fetch.py](fetch.py). They stay outside the repository.

| File | Source | Terms | SHA-256 of my extract |
| --- | --- | --- | --- |
| uk-species.csv | Natural History Museum, UK strandings 1913 to 2008, version 1.6, [doi](https://doi.org/10.82144/5230b344) | CC BY-NC 4.0 | 39c4f8a3928ff9f772db514fc98f9d4a770979470186a255a6484a7336a6a75b |
| fr-species.csv | Observatoire Pelagis, French strandings 1934 to 2020, [doi](https://doi.org/10.82144/ced6f51b) | CC BY-NC 4.0 | 88d16c678b778ef178679f5d3833193eee045e9aeb2ada55d5e1bfb3e8b0ba0b |
| nl-species.csv | Naturalis, walvisstrandingen.nl, version 1.17, [doi](https://doi.org/10.15468/6363ua) | CC0 | fc39b2f0277dca7bc6e3722e8d0e0b1574f485bb894c216155af2e1d875d0670 |
| be-species.csv | Belgian Marine Mammals database, version 1.9, [doi](https://doi.org/10.15468/m9j4d4) | CC0 | b74672121ec5f88d029188f7f9ca303cf5ec26e526e176350b714c0b94efa811 |
| nmnh-species.csv | Smithsonian NMNH, specimen and stranding records | CC0 | 686ca203bf84962f7ed1a5c52d859254802edabf803ca26af8c81eb11e012367 |

**Seen before this plan:** counts by source, decade, month, coast and species; how many records merge into one stranding; the pairs that lie one to eight *years* apart. From print: the two series of 1994/95 and early 2016. **Not seen:** how many strandings of one species lie within days or weeks of each other on different beaches.

## Rules

1. **Record.** Full date, position, one of the species below. Europe: 42 to 62° N, 12° W to 10° E, 1970 to 2020. French Mediterranean: 41 to 44.2° N, 2.5 to 10° E, 1970 to 2020. USA: Smithsonian records with country US, 1973 (end of whaling) to 2020. Any kind of record counts, so a few whales found floating are in. The date is the date in the table, usually the finding.
2. **Stranding.** Records of one species joined step by step when at most 30 km and 7 days apart are one stranding, with the date and place of its first record.
3. **Kinds.** Sperm whale. *Baleen*: minke, fin, sei and humpback whales, the control: large, mostly alone, and their bodies drift and are reported in much the same way. *Beaked*: Cuvier's, Sowerby's, True's, Gervais', Blainville's beaked whales and the northern bottlenose whale: deep divers of the same offshore water. *Pilot*: long-finned pilot whale, very social. Pairs are always within one species.
4. **Winters** run from July to June. **1994/95 and 2015/16 are left out of the main count**, because their series are why one asks. They are put back in a second count that decides nothing.
5. **Pair.** Two strandings 50 to 300 km apart. *Near*: 0 to 10 days apart. *Reference*: 11 to 60 days apart.
6. **Season factor** c = (near + 0.5) / (reference + 0.5) among pairs whose lag is counted from 1, 2, … 8 whole years (365.25 days each, rounded). It is about 0.21 if nothing changes over two months.
7. **R** = (near + 0.5) / (reference + 0.5) / c. **Extra** = (near − c × reference) / number of strandings: how many further strandings each one brings.

## Who else could explain a yes

| Rival | What it predicts | Check |
| --- | --- | --- |
| Season, trend, busy winters | near and reference pairs rise together | R, and moving every date by its own −30 to 30 days |
| Storms bring dead whales in together | baleen whales bunch too | comparison with baleen whales in the same winters |
| A rise in reports after a famous stranding | the same | the same |
| One body washed off and found again elsewhere, or one whale in the table twice | the same | the same |
| Offshore storms or a trouble of deep water | beaked whales bunch as much as sperm whales | beaked row. If their extra is as large as that of sperm whales, a yes will be read as "deep-water whales come in bunches", not as something of sperm whales |
| A shoal of squid, a magnetic storm, noise that hits several whales | like following | **cannot be told apart here** |
| A group that died or got lost together and spread over beaches | like following | **cannot be told apart here**: the tables give no reliable "alive or dead" |

A mirror in time means nothing here, because a pair has no direction.

## Decision

**Yes**, only if all hold:

- near pairs beat 5,000 tables with every date moved by −30 to 30 days, p ≤ 0.05;
- whole winters drawn again 5,000 times, the same winters for both kinds: the lower end of the 90% interval of R(sperm) / R(baleen) is above 1, and that of extra(sperm) − extra(baleen) is above 0;
- R above 1 in north-west Europe and in the Mediterranean and USA together, each alone;
- without the winter with most near pairs, and again without the coast with most near pairs: p ≤ 0.10 and R(sperm) / R(baleen) above 1.1.

**No**, if not yes and the upper end of the 90% interval of extra(sperm) is below 0.06. **Undecided** otherwise.

**Why 0.06.** In New Zealand 21 of 256 single strandings, in 10 groups, had a neighbour within 30 days and 200 km. That is 11 further strandings for 256, or 0.04, with chance included. In the tables here 19 of 360 strandings (0.05) had several whales on one beach. A following a little larger than both is 0.06, one more stranding for each 16.

## What could this study detect?

Made-up tables keep every place and day of the year and the number of strandings of each coast in each year, and shuffle the years within coast and decade. 600 tables a row, the whole rule each time ([full output](plan-output.txt)). "Storms" are four a winter that draw half of the strandings within 45 days to the three days after them.

| Made-up tables | Yes | No | Undecided |
| --- | ---: | ---: | ---: |
| No link | 0.5% | 99.3% | 0.2% |
| No link, shared storms | 1.3% | 93.3% | 5.3% |
| Each stranding brings another with chance 0.04 | 64.8% | 28.5% | 6.7% |
| **0.06** | 89.7% | 5.5% | 4.8% |
| 0.06 with shared storms | 81.2% | 1.5% | 17.3% |
| 0.08 | 98.7% | 0.5% | 0.8% |
| 0.10 | 99.8% | 0.0% | 0.2% |
| Planted artefact: both kinds alike, 0.10 (a body found twice) | 5.0% | 0.0% | 95.0% |
| Planted artefact: storms that draw only sperm whales | 5.3% | 92.0% | 2.7% |
| Planted artefact: 30% within weeks of common trouble | 0.8% | 97.0% | 2.2% |

The rule can answer the question for 0.06 and more. At 0.04 it may miss it, so a "no" does not speak about 0.04. The limits were set on made-up tables only: a first version with 500 km and Europe alone found 0.10 in only 62% of tables.

## What no result here can show

That a call was involved; that a whale followed another rather than shared its trouble; anything about living whales that do not strand. Coasts without open tables (Denmark, Germany, Norway, Ireland, New Zealand, Tasmania) are missing, and UK records end in 2008. There is no untouched sample for a repeat: the two regions are both needed for strength, so each must only point the same way.

## Replay

```sh
python3 -I experiments/ashore-together/fetch.py DIR uk fr nl be nmnh   # about 7 minutes
python3 -I experiments/ashore-together/strand.py counts DIR            # needs numpy
python3 -I experiments/ashore-together/strand.py plan DIR              # about 4 minutes
python3 -I experiments/ashore-together/strand.py score DIR             # once, after this plan is public
```

## Notes added after the score

24 December 2026, about 21:20 UTC, after two reviews by @DenisSergeevitch. The text above is unchanged since `6508d0779`. No rule changes.

- **The six coasts** of the Decision stood only in the program: Scotland and northern England (UK records from 55° N), the rest of the UK, Atlantic and Channel France, the Netherlands with Belgium, Mediterranean France, and the USA. In the two checks that leave out a winter or a coast, only sperm whales lose it. Baleen whales keep all coasts and winters.
- **"Extra"** counts pairs above the reference for each stranding, not further strandings. A series of 7 adds 6 strandings but up to 21 pairs. The limit of 0.06 was argued from counts of strandings.
- **"19 of 360 strandings had several whales on one beach"** should read: 19 of 360 strandings joined several *records*. Some may be one whale recorded twice.
