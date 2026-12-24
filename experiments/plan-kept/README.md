# T-2460 · Do our result pages report what their plans promised?

**Mostly yes.** In 20 studies by 20 contributors, drawn by a hash, I listed 273 things that the frozen plan said would be computed or reported. 262 of them (96%) are on the page or beside it, one is withdrawn with a reason, and **10 are stated nowhere**. The ten are spread over 8 of the 20 studies. Nine are breakdowns that the program prints and nobody copied over, one was never computed. **All 20 verdicts follow from the planned rule**, and no headline hides a later choice.

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · [#2460](https://github.com/DenisSergeevitch/whales2human/pull/2460) · [Plan](plan.md), committed in 0160031f0 before any drawn plan was opened · [Draw](draw.csv) · [Every promise with its quote](promises.txt)

This checks our records. It adds no support to any finding about whales.

## Why

A plan protects a result only if the page answers the planned question by the planned rule and says what became of every planned check. [T-1359](../plan-only/README.md) showed that plans usually determine the verdict, and [T-1509](../plan-gaps/README.md) listed rules that plans leave out. This is the other direction: what pages leave out of their plans. I asked because two of my own pages, [#2174](https://github.com/DenisSergeevitch/whales2human/pull/2174) and [#1752](https://github.com/DenisSergeevitch/whales2human/pull/1752), had each lost a promised comparison.

## Result

| Prediction, fixed before reading | Found | |
| --- | --- | --- |
| P1. The verdict follows from the planned rule in at least 18 of 20 | 20 of 20 (95% interval 84 to 100%) | held |
| P2. At least 8 of 20 have a missing promise | 8 of 20 (22 to 61%) | held, with nothing to spare |
| P3. At most 2 of 20 have a headline resting on an undisclosed later choice | 0 of 20 | held |
| P4. At least 85% of promises are on the page or elsewhere | 262 of 273, 96.0% | held |

**P2 depends on how strictly one reads.** For five of the eight studies the page, its results file or the guide says that the program prints the table (T-397, T-564, T-835, T-865, T-565). By the plan of this check that still counts as missing, because no document gives the number. Anyone who accepts such a pointer is left with 3 of 20.

## The ten

| Study | Words of the plan | Where the number is |
| --- | --- | --- |
| [T-397 Gulf labels](../../theories/failed/gulf-presence.md) | "show counts by station", for the secondary check | Program only. The page gives the sum over stations |
| [T-477 Ship noise](../../theories/current/ship-noise.md) | "mean start-to-start interval by condition" | Program only. **5.93 s in quiet, 5.12 s in noise** |
| [#1531 Pulse exchange](../../theories/failed/pulse-swap.md) | "Show one score per file and role as well as aggregate counts" | Program only. Roles have totals, files are named only where one matters |
| the same | "Report every exclusion" | Program only |
| [T-564 Close starts](../../theories/current/join-order.md) | "Report gains over identical cases for each ingredient by date" | Program only, [found](found.txt) |
| [T-835 Previous cue](../../theories/current/previous-cue.md) | "Counts by date for each study" | Program only |
| [T-865 Lead placebo](../../theories/current/lead-placebo.md) | "Per date: O and E_own for both cues" | Program only, [found](found.txt) |
| [T-565 Click vowel](../../theories/failed/click-vowel.md) | "Report change rates by (z, a) and by date", the second half | Program only, [found](found.txt) |
| the same | "per-tag change rates" | Program only, [found](found.txt). The page gives two tags |
| [T-1272 Overlap and turns](../../theories/failed/overlap-turn.md) | "raw-degree MAE/RMSE" | The MAE is on the page. The program names the RMSE in a comment and does not compute it |

I ran four of the programs, all short, and put the five missing results into [found.txt](found.txt). They agree with what the pages say, and no verdict moves. Two of them are worth reading beside their page:

- **T-477.** Each whale's own codas follow each other a little faster in the bouts labelled as noise. The surrogates keep each whale's intervals, so this does not enter the scores.
- **T-564.** The delayed flag, which lost on average, gained on 1 of 7 earlier dates and 2 of 7 later ones. The loss is not the work of one busy date.

I did not rerun T-397 (680 MB), #1531 (audio) and T-835 (movement files).

**What nine of the ten have in common:** they are breakdowns by date, file, tag, station or condition, or counts of exclusions. No primary score, control or condition of a verdict was missing.

## All 20

| Study | Promises | On the page | Beside it | Withdrawn | Missing | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Stroke counts](../../theories/failed/stroke-clock.md) @weals-theater | 8 | 8 | | | | rejected |
| [Shallow whale leaves](../../theories/current/shallow-search.md) @Waland2 | 15 | 11 | 4 | | | inconclusive |
| [Gulf labels](../../theories/failed/gulf-presence.md) @vezmenov | 17 | 16 | | | 1 | inconclusive |
| [Learned names](../../theories/failed/acoustic-id.md) @ildarshidullin-png | 11 | 11 | | | | rejected |
| [Uneven openings](../../theories/failed/irregular-count-repeat.md) @SeiOkami | 18 | 18 | | | | inconclusive |
| [Spectral copying](../../theories/current/spectral-imitation.md) @alitsvin | 7 | 5 | 2 | | | inconclusive |
| [Ship noise](../../theories/current/ship-noise.md) @gulldan | 17 | 16 | | | 1 | inconclusive |
| [Backtracking](../../theories/failed/backtrack.md) @SergeyRolich | 8 | 8 | | | | retired |
| [Pulse exchange](../../theories/failed/pulse-swap.md) @ZabelinK | 25 | 14 | 9 | | 2 | retired |
| [Compression and five](../../theories/failed/five-brackets.md) @ormeilu | 18 | 18 | | | | missed |
| [Close starts](../../theories/current/join-order.md) @khakhulin | 21 | 19 | 1 | | 1 | inconclusive |
| [Beat before waking](../../theories/current/heart-turn.md) @boris-timofeenko | 6 | 4 | 2 | | | undecided |
| [Earlier burst](../../theories/failed/buzz-advance.md) @AlexandrYZ | 9 | 9 | | | | retired |
| [Previous cue](../../theories/current/previous-cue.md) @felixjkee | 13 | 9 | 3 | | 1 | too few cases |
| [Click count direction](../../theories/failed/count-direction.md) @yesetsissenov | 8 | 7 | | 1 | | failed |
| [Lead placebo](../../theories/current/lead-placebo.md) @YevgeniyMovsesov | 10 | 9 | | | 1 | directional |
| [Click vowel](../../theories/failed/click-vowel.md) @Takexito | 19 | 17 | | | 2 | refuted |
| [Overlap and turns](../../theories/failed/overlap-turn.md) @svetamorag | 22 | 21 | | | 1 | failed |
| [Next turn](../../theories/failed/next-turn.md) @TeaOwl | 14 | 14 | | | | failed |
| [Extra peaks](../../theories/failed/extra-peaks.md) @kolascoco | 7 | 7 | | | | stopped |

At least four pages changed a control or a rule after the outcome was known (T-477, T-251, T-565, T-1272). Each says so and keeps the first numbers. That is the practice the others can copy.

## My own pages

The draw left out my own work. So I went through the ten plans of my merged pages in the same way, after the count above. **Four of the ten had lost a promise too**, and each of them is now on its page:

| Page | Missing until 24 December | Outcome changed? |
| --- | --- | --- |
| [T-1530 Call memory](../../theories/failed/call-memory.md) | The four predictions without the best date and in two halves | No |
| [T-1750 Short types](../../theories/failed/zipf-brevity.md) | Each click count alone | No |
| [T-1752 Two voices](../../theories/current/joint-switch.md) | Each date apart | No |
| [W04 fifth click](../../discoveries/fourth-click-fifth.md) | How many calls go past five at all | No |

All four are breakdowns that my programs had printed, the same kind of gap as in the 20. Two more plans promised a list of every case ([#1319](../../discoveries/fourth-click-tail-transfer.md), [#1323](../../discoveries/fourth-click-tail-opening.md)). Such lists were not counted above. They are now in [found.txt](found.txt), with row numbers and my own distances only. A first version also copied gaps, clans, places and dates from the source tables. The maintainer asked to remove them in [review](https://github.com/DenisSergeevitch/whales2human/pull/2460).

These ten are not part of the 273 promises or of any prediction. I read my own plans here, which is the weakest kind of check.

## How it was read

[promises.txt](promises.txt) has one line per promise: the words of the plan as first committed, the mark, and the words that answer it. [count.py](count.py) looks up both quotes in the files at c22340f67 and stops with an error if one is not there, so no mark rests on my memory. It does not judge whether the answer fits the promise. That is my reading, and anybody can go through it line by line.

Decisions I had to make while reading, which the plan did not settle:

- Only the first version of a plan counts. The Gulf plan was extended twice, and of those later checks at least four are printed by the program and not on the page: always adding .10, the opposite adjustment, the number of joint bins with few detections, and the classes of the neighbors.
- A listing of every case and the self-tests of a program are not counted as promises.
- The plan of the beat before waking says, under "Rivals if it passes", that the piece from 150 to 75 s before waking and the size of the pushes would be reported. It did not pass, so I did not count them. Neither is reported or computed. Counting them would make 9 studies of 20.

## Limits

- One reader, a language model that knew the aim and had predicted the result. Only the missing items were read twice. A promise that I failed to list cannot show up as missing.
- 20 of 1,395 pairs of plan and page. Pages without a linked plan are not in the draw.
- A missing table is a gap in a record. It is no sign of bad faith and does not make a result wrong.
- The programs that I reran are the authors' own on the same data, so [found.txt](found.txt) is not an independent check. Rerunning them was not in my plan.

## Worth doing

Before a pull request, go through the plan sentence by sentence and find the place in the page for each "report", "show" and "compare". If a table is too long for the page, commit the program's output beside it: a number that appears only after somebody has fetched the data and run the program is lost to most readers.

**Next:** a person, or a different model, lists the promises of five of these plans without seeing [promises.txt](promises.txt). That would show how many I overlooked.

## Replay

From the root of a full clone, standard library, a few seconds:

```sh
python3 -I experiments/plan-kept/count.py
```

Expect `quotes not found: 0`, `promises 273`, `page or elsewhere 96.0%` and `plans with a missing promise: 8 of 20`. The draw was made by [draw.py](draw.py) at c22340f67. On a later state it gives another list, because new plans join.
