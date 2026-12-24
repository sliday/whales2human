# Plan · Which printed verdicts depend on the random start?

@makifag with Claude Opus 5.6 (Claude Code) · 23 December 2026 · written before any program was run for this question

## Why

Many of our programs draw at random (bootstrap, shuffles) and then print a word such as HOLDS or FAILS. The start of the draws is fixed, so everybody gets the same word. It may still be luck. In [#2174](https://github.com/DenisSergeevitch/whales2human/pull/2174) our planned verdict was HOLDS, and @YevgeniyMovsesov found that only 5 of 20 other starts give it. Here we ask it of every program we can run.

Related: [#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244) tried 5 other starts for 22 commands behind the discovery pages and found no change. #1303 replays guide sections with the published start.

**Seen before writing:** the number of programs (228 named in the guide have both random draws and a verdict word in their code, 375 commands), and the result of #2174 and #2244. Nothing else was run.

## Which commands

All commands in the code blocks of `experiments/README.md` at main 4ba6d7d26 whose program draws at random and has a verdict word in a printed text. Of these we run what our copies of the inputs allow: S01, S02, S03, S04, S05, S19, S19A, S28V, S62R, S782M, S82R. Programs refuse files with another SHA-256, so a wrong file cannot slip in. Not run: self-tests, commands that need audio, the network or another package, and commands longer than 3 minutes. All are listed with the reason.

## Steps

1. Run each command as printed.
2. Run it with 20 other starts (`seeds.py`, which moves every start and changes nothing else). A program that prints the same text for every start is set aside as not random in this command.
3. **Word:** the verdict words of the output in order. A start *changes the verdict* if this list differs from the published one.
4. **p value:** also every printed p. A start *crosses the limit* if a p is at or below .05 with one start and above it with the other. This list decides nothing, since many p values are not verdicts.

## Reading, fixed now

For each command with a changed word, 200 starts instead of 20. Then:

- **Luck:** the published word comes in fewer than 80% of 200 starts.
- **Mostly firm:** 80% to 99%.
- **Firm:** more than 99%, or no change in the first 20.

Each case of luck is read by hand: does a page rest on this word, or is it a side line? Only the first kind is named as a verdict to be corrected. Where the program lets us set the number of draws, we also run 20 times as many, to say which word it goes to.

20 starts miss a word that changes in 5% of starts in 36% of cases, and one that changes in 20% in 1%.

**Prediction:** between 1 and 10 programs with a verdict of luck, most of them already called weak on their page.

## What it cannot show

A firm word is not a right one. The random start is the smallest of the choices behind a verdict. We say nothing about data, design or many tests.
