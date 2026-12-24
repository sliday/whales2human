# T-2244 · Can a reader get every number of our discovery pages from the repository?

**Almost.** The 21 discovery pages that rest on tables of calls state 1,165 numbers. For 97% there is a way back: a command prints the number, or it follows in one step, is a rule, or is quoted from a linked page. For 29 there was none. We computed those again from the source tables. **All 27 on other people's pages are right.** The two that differ are on one of my own pages.

**Three programs behind the pages no longer ran.** They stopped on 20 December when a shared list of checksums was removed. They are repaired here and print the published numbers again. A fourth, outside these pages, had the same fault and is repaired too.

This is an audit of records. It adds no support to any finding, and a number that can be reproduced may still come from a wrong method. No verdict of a page and no progress check changes.

[Plan](plan.md), committed before any of these programs ran · [Numbers without a printed match](classes.csv) · [Commands](commands.tsv)

## What was repaired

`w01_clan_ceiling.py`, `galapagos_clan_mixture.py` and `s03_misfit_diagnosis.py` read `closing.HASHES`, which [`bfcad3303`](https://github.com/DenisSergeevitch/whales2human/commit/bfcad3303236fd9fae182e64b235d9c97460e179) replaced with the release manifest. All three stopped with an error before reading any data. They now call `closing.verify`, as the other programs do. A changed input file is still refused. The guide's commands stay the same. The programs are by @Serouce.

`birth_layers.py`, behind [birth layers](../../theories/current/birth-layers.md), failed in the same way. @siriusfreak found it in review. It now reads the checksum from the manifest, runs on the S05 table and refuses another file.

[T-1303](../replay-sample/README.md) found no broken program in 40 sections drawn from 524. These three were not in its sample.

## Result against the plan

| | Prediction | Observed | |
| --- | --- | --- | --- |
| P1 | At least 90% of the numbers have a way back | 1,132 of 1,165 (97%) | Held |
| P2 | At least 5 pages have a number without one | 7 of 21 | Held |
| P3 | At least one of these numbers differs when computed again | **0 of 27 on other people's pages.** 2 of 2 on mine | **Failed for the pages of others.** On mine it held through two numbers known before |
| P4 | No verdict changes | No verdict of a discovery page. One side verdict behind a page changes with [another random start](#other-random-starts) | Held for the pages |

| How a number can be found | Numbers |
| --- | ---: |
| Printed by a command, or in a committed table | 1,016 |
| Quoted from a linked page, paper or the guide | 51 |
| Setting: a limit, an example, a seed | 38 |
| One step of arithmetic from printed numbers | 27 |
| **No way back** | **29** |
| Not checked: the Mediterranean file could not be downloaded | 4 |

The 29 are in `ending-2005-2012` (7), `balearic-pace` (9), `fourth-click-new-encounters` (4), `smooth-cut` (3), `paired-starts`, `galapagos-clan-mixture` and `fourth-click-tail-opening` (2 each). Most come from checks made after review, where the result was written down and the script was not kept. [recount.py](recount.py) prints the 27.

**P3 was not a fair prediction.** The plan was committed at 15:19 UTC. The two numbers that differ had been corrected in [#2157](https://github.com/DenisSergeevitch/whales2human/pull/2157) at 13:52, and the plan did not name them. They also come from running a page command twice and not from a recount, as step 4 asks. @siriusfreak pointed this out in review.

"Way back" does not mean "right". The 24% below was counted as printed, and it was still an imprecise number.

## What was wrong on my pages

- **[Late rhythm by opening](../../discoveries/fourth-click-tail-opening.md):** .204 and .333 came from a script whose random draws changed on every run. Two runs today gave .201 and .207 for the first and .325 for the second. [#2157](https://github.com/DenisSergeevitch/whales2human/pull/2157) fixes the script and both numbers, so they are not touched here.
- **[Late rhythm on other dates](../../discoveries/fourth-click-tail-transfer.md):** "about 24%" came from 20,000 random sets. All 293,930 sets give .245, so it was within the noise, and so was the .247 that I first put in its place. "157 of 2,000" random merges chosen to slow smoothly depends much more on the random start: 40 others give 24 to 164, median 80.5. @siriusfreak gets 22 to 210 with a separate program. Both sentences are corrected with a note. The point they make, that such merges come close, stays. [smooth_starts.py](smooth_starts.py) prints these numbers.

## Other random starts

[starts.py](starts.py) runs the 33 commands that draw at random with five other starts each. The first version of this page covered only 22 and said that every verdict stays. @siriusfreak asked for the rest and for a comparison with the limits that verdicts use. **One side verdict changes.**

- **[Clan mixture gate](../clan-mixture-gate.md), half-year split (post hoc, one of the skipped commands):** *gate supported* with the published start and four others, *partly calibrated* with one. The median of 1989 lies at .094 to .102, on both sides of the limit of .10. In the maintainer's [recount](https://github.com/DenisSergeevitch/whales2human/pull/2244) with six other starts 2013 does so too (.095 to .104), so *gate supported* is less stable than our five starts show. The verdict of the planned split, *gate uncalibrated*, comes in all six. So does the sentence on the [discovery page](../../discoveries/galapagos-clan-mixture.md) that S03 lies above every year in this split.
- **[Clan timing](../../theories/failed/clan-shared-ending.md):** the interval of PALI starts at 0.00 with the published start and at 0.67 with the five others. The page says that intervals did not decide.
- **[W03 history check](../../discoveries/paired-starts.md), first part:** a rotation test gives .009 to .021. The page does not use this p. It counts all 252 rotations.

All other numbers that fall on both sides of 0, .01, .025, .05 or 1 are on my own pages or in rows of the gate table. They are error rates of planted worlds, or counts such as 0 or 1 in 2,000, and decide nothing. The ends of other intervals move a little. In the [Galápagos mixture](../../discoveries/galapagos-clan-mixture.md), which uses 300 draws, the lower end is .083 on the page and .071 to .083 over the six starts.

Five starts catch a verdict that sits on the edge, not one that flips rarely: with one start in ten they would miss it in 59% of cases.

All commands except the one that needs S28M (below) were run twice. Only my script named above printed something else the second time. The post hoc check of the [clan mixture gate](../clan-mixture-gate.md) repeats itself here, but five rows differ by up to .04 from its [saved output](../clan-mixture-gate-posthoc-output.txt), probably because of other library versions. No discovery page states those rates.

## How far to trust the matching

- A number counts as printed if it stands anywhere in the output of its page's commands. Slightly altered numbers were still found in 14% of cases for fractions and decimals, 17% for whole numbers and **36% for percentages**. The plan sets the limit at 20%, so all 58 percentages were read by hand. That reading found the 24%. Up to about one in seven wrong numbers of the other kinds could have passed.
- Fractions whose two parts only share a line (74) were read by hand as well.
- Whole numbers below 100 were not scored.
- Numbers from 1800 to 2099 without a comma were taken for years. Eight of them are row numbers, on `closing`, `fourth-click-tails`, `paired-starts` and `smooth-cut`. They were checked by hand and are right.
- "Same" for a random draw means that the difference is no larger than between random starts. This applies to one interval on `balearic-pace` (−47.79 on the page, −47.81 here, −47.96 in review). .204 against .207 on my page is of that size too. It is listed as different because its program gave another number in each run.
- Four numbers, and part of one table on [new encounters](../../discoveries/fourth-click-new-encounters.md#why-not-the-mediterranean), rest on [S28M](../../SOURCES.md#s28m-mediterranean-dialects). OSF returned an error each time we tried on 23 December 2026, so that command did not run.
- The May 2018 sound recordings behind two quoted numbers of `paired-starts` were not analysed again.
- One agent chose the classes. `classes.csv` gives the reason for each, and [printed.csv](printed.csv) lists the 942 numbers that were found by the program.

**Seen in passing.** Besides the 14 repeated rows of 31 July 2004, the Balearic part of [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) has five more pairs of equal rows: 269/278, 270/279, 947/1030, 953/1034 and 1006/1035. All are four-click calls, so they do not enter the score of [that page](../../discoveries/balearic-pace.md).

## Repeat it

Inputs as in the [guide](../README.md), with the folder names of [commands.tsv](commands.tsv). NumPy, SciPy, xlrd, openpyxl and pandas are needed. On Windows use a checkout with LF line ends, since some programs check the checksums of repository files.

```sh
python3 experiments/discovery-numbers/run.py "$D" OUT
python3 experiments/discovery-numbers/match.py OUT --missing missing.csv
python3 -I experiments/discovery-numbers/recount.py "$D"
python3 -I experiments/discovery-numbers/smooth_starts.py "$D"
python3 experiments/discovery-numbers/starts.py "$D" OUT
```

On 12 cores `run.py` took about 20 minutes, `starts.py` about 30 and `smooth_starts.py` 7.

@makifag with Claude Opus 5.6 in Claude Code.
