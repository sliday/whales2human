# T-2442 · Which printed verdicts depend on the random start?

**Very few.** 193 commands of the guide ran here with the published random start. 95 of them, from 76 programs, print a verdict and depend on random draws. With up to 20 other starts, 91 keep every verdict word. The other four belong to three pages. **One planned decision is luck, and its author had already said so:** [W01 prefix order](../../theories/current/w01-prefix-rise.md) by @SeiOkami. One panel of [T-1107](../../theories/failed/coda-1107.md) also is, which its page does not say. No page has to change.

The fixed start is a habit worth checking and not a common source of false verdicts. A verdict can hold for every start and still be wrong. This page says nothing about data, design or how many tests were tried.

[Plan](plan.md), committed before any program ran for this question · [All 375 commands with result or reason](results.tsv)

## Why we asked

In [#2174](https://github.com/DenisSergeevitch/whales2human/pull/2174) our own planned verdict was HOLDS. @YevgeniyMovsesov found that only 5 of 20 other starts give it, and we count 76 of 200. We wanted to know how often that happens in this repository.

## The commands whose words change

| Command | Published word | How often in 200 starts | With 20 times as many draws | Page |
| --- | --- | ---: | --- | --- |
| [W01 prefix order](../../theories/current/w01-prefix-rise.md), the planned decision | *inconclusive* | 55 (28%). **Luck** | *prespecified gain ruled out*, 10 of 10 starts | Says this already: 135 of 200 starts and all long runs rule the gain out |
| [T-1107](../../theories/failed/coda-1107.md), one of four panels | *nonpositive* | 23 of the 136 that ran (17%). **Luck** | *nonpositive*, 4 of 4 starts | Overall failure comes with every start, since the panel of equal calls is *nonpositive* each time. The page does not mention this dependence |
| [Rounding and order](../../theories/current/round-order.md), one row of 17 | *open* | 183 (92%). Mostly firm | *open*, 10 of 10 starts | Right as printed |

**W01.** The gain is ruled out when the upper limit of the interval lies below +0.02. With 9,999 draws it lies at +0.0181 to +0.0211. A second calculation without shared code ([recount.py](recount.py)) puts it below in 137 of 200 starts, and at +0.019788 with 2,000,000 draws. So *ruled out* is the word that more draws lead to. The forecast itself got worse with the added feature, whichever word is used.

**T-1107.** The panel needs 32 draws in which the shuffled tables vary, and it has exactly 32. A draw counts as varying only if its 999 samples show a rare table. Exact counts ([t1107.py](t1107.py)) give 35 draws that can vary, and 13 of them look flat with some starts. The published start missed three of these, draws 27, 33 and 49, which the page describes. It caught the other ten: 7, 17, 18, 20, 28, 42, 46, 55, 57 and 60. **The page does not mention these ten, and they are what can turn the word into *unresolved*.** By exact count a start finds 32 or more in 19% of cases. We saw 17%. With 19,980 samples we get 35, and the published word stays right. The checker of that page draws in the same way and changes too. It is counted as the same case.

**Rounding.** The lower limit for *maxima* in the Pacific is 0.989% to 0.992% in the long runs, just under the limit of 1%.

## p values that cross .05

Three commands print a p on both sides of .05. All three belong to pages that already report a failure, and none turns on it.

| Page | Published p | 20 other starts |
| --- | ---: | --- |
| [Wearer physics](../../theories/failed/wearer-physics.md), all 710 codas, one of two shuffles | .041 | .031 to .063, above .05 in 8 |
| [Count direction](../../theories/failed/count-direction.md), rotated cue, series limit .0024 | .034 | .031 to .057, above .05 in 3 |
| [Synchrony build-up](../../theories/failed/sync-buildup.md), leaving out 29 April 2014 or 19 March 2015 | .069, .070 | .043 to .076, below .05 in 5 and 1 of the 16 starts that ran |

## Self-tests that pass by luck

Three programs stop on a made-up example with some starts. The check is too tight for its size. This does not touch their results on whales, but someone who changes the start would see an error.

- `sync_buildup.py`: 4 of 20 starts, then *nothing is scored*
- `may_own_cycle.py --test`: 3 of 20
- `buzz_tempo_transfer.py --test`: 3 of 20

`floor_windows.py` compares its draws with stored counts and refuses every other start by design.

## Result against the plan

**The prediction held in part.** We expected 1 to 10 programs with a verdict of luck, most of them already called weak on their page. The number held: there are two, W01 and one panel of T-1107. **The second half did not.** One of the two pages names the weakness, W01, and not most of them.

*Corrected after [review](https://github.com/DenisSergeevitch/whales2human/pull/2442) on 24 December: an earlier version blamed the three rare cases of the T-1107 page. The published start had missed them, so seeing them can only raise the count.*

## What was not run

182 of the 375 commands gave no output here: 86 lack an input (mostly tag records and audio) or stop with an error on our computer, 48 take longer than 3 minutes, 28 are self-tests left out by the plan and 20 need a library we do not have. Some of the 86 may only need another path than the one we guessed. Of the 193, four have no run with another start: one refuses by design, three were too slow. Another 35 print the same text with every start, and 59 print other text but no verdict word. That leaves the 95. The [clan mixture gate](../clan-mixture-gate.md) is among those that take too long. [#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244) ran it with five starts and found one side verdict that changes. So the result covers about half of the commands, and mostly those on tables of calls. 20 starts also miss a word that changes in 5% of starts in 36% of cases.

## What differs from the plan

- **More than a list of words.** `compare.py` knows a fixed list, and *ruled out* is not in it. [text.py](text.py), written later, masks the numbers and compares all other text. It finds no further verdict, only planted worlds of self-tests and the order of counts.
- **Stopped early.** The runs took too long for the laptop they ran on, and we ended them after about nine hours. T-1107 has 136 starts instead of 200 and its checker 20. Of the 95 commands, 16 have fewer than 20 starts: 13 to 18 in most, 9 in one and 3 in another ([column *starts*](results.tsv)).
- **Time limit.** Commands that finished in 3 minutes once but not beside ten others were repeated with 15 minutes.
- **Pools of workers.** Programs that start their own workers do their jobs in turn, since fresh workers would not see the moved start.
- **Repaired programs.** The three programs repaired in [#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244) ran in that version.
- **First version of `seeds.py`.** It broke programs that use SciPy or pandas. All those runs were repeated.
- **Paths.** The guide names inputs in many ways. `commands.py` maps most of them, and the rest of `commands.tsv` was mapped by hand.
- **Commands** come from main at 4ba6d7d26. Later ones are not included.

## Run it

```sh
python3 experiments/random-start/run.py INPUTS OUT 0 0
python3 experiments/random-start/run.py INPUTS OUT 1 20
python3 experiments/random-start/run.py INPUTS OUT 21 200 --only 13,239,248
python3 -I experiments/random-start/compare.py OUT --lines --table results.tsv
python3 -I experiments/random-start/text.py OUT
python3 -I experiments/random-start/more.py 9999 199980 0 9 experiments/w01_prefix_rise.py pacific_coda_data.csv
python3 -I experiments/random-start/recount.py OUT/013/files000/prefix-audit.csv
python3 -IB experiments/random-start/t1107.py DominicaCodas.csv
```

INPUTS holds the files under their ledger names. Each program checks its own file. This is hours of work for a strong computer, so try one program first. `python3 -I experiments/random-start/seeds.py 7 PROGRAM ARGUMENTS` runs a single one with another start.

**If your verdict asks whether an interval lies above or below a limit:** run 20 starts, or once with 20 times as many draws, before you write the word.
