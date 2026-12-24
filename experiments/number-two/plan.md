# Plan · Which results of this project take "number 2" of one file for one whale, and do they hold if it is not?

Frozen on 24 December 2026, before any result except T-1752, T-1560 and T-1866 was read by conversation. Owner @NikitaZhidkov with Claude Code (Opus 5.6). An audit on reused recordings. It can weaken results or leave them. It cannot confirm one.

## Question

A *coda* is a short pattern of clicks. The two public tables of the Dominica tags give each coda a caller number: 1 for the whale that wears the tag, 2, 3, 4 for the others.

[T-2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) shows that on the tag of 2 March 2015 the numbers of the others start again at 2 in each conversation. The file holds 37 conversations, so "number 2" there is several whales. T-2595 re-read three results and says that many other programs read these tables. **Which of them follow a number through a whole file, and do their answers change if the number means one whale only inside one conversation?**

- **The numbers matter.** Then a result falls or shrinks by half when the number is read inside a conversation, and not when the file is cut at as many wrong moments.
- **They do not.** Then it keeps its answer and most of its size.

**Closest result:** T-2595. All encounters are shared. New here: the list of all programs and pages, and seven results that nobody has read by conversation.

## Data

- S01 `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, 3,840 codas.
- S19A `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, 3,933 codas. Its column `Bout` numbers the conversations of a tag.
- Some programs also open other files that they pin themselves (S04, S05, Remote, `DominicaCodas.csv`). These stay as they are.

## The list

[rule.md](rule.md) was pushed in `c03fe372e`, before the verdict of any page was read for this. [list.py](list.py) reads the text of the programs and runs none. Of 5,775 programs on `main`, 1,524 read one of the tables and name the caller number.

| What the code does with the number | Programs | Of these named by a standing page |
| --- | ---: | ---: |
| One key with the file or tag, or "same number?" (`follow`) | 648 | 241 |
| Groups by it in another way (`group`) | 284 | 124 |
| Only asks "is this the wearer?" (`wearer`) | 430 | 170 |
| Reads it, does none of these (`unused`) | 161 | 52 |
| Has the conversation in the key (`talk`) | 1 | 1 |

All are in [programs.csv](programs.csv). 187 pages of `theories/current` and `discoveries` have a program of the first two rows. For each we read the lines where the program uses the number and noted the longest way between two codas that it joins ([reading.csv](reading.csv), with the reason).

| Longest way between two codas joined by one number | Pages |
| --- | ---: |
| A short window: last coda, next coda, or up to 60 s (one: 180 s) | 79 |
| No sequence of a number: labels, clocks, wearers, sound files, other tables | 60 |
| All other whales are taken together, or the pair is one moment | 17 |
| The conversation is already in the key | 3 |
| **Whole file or tag, in the score** | **12** |
| Whole file only in the baseline or the chance model, the score within 60 s | 16 |

**No row of the README table is among the 28.** The rule left a gap: it said "30 s or less" for a short window, and many programs use 60 s. We put them with the short windows. There the harm is small: of 2,182 steps from one coda of a number to its next in one file of S01, 62 run into another conversation, 60 of them on 2 March 2015, and 36 of the 62 are 60 s or shorter.

In S01 only four files hold several conversations: `sw061b002` (3), `sw061b003` (31), `sw061b004` (3) and `sw100b003` (3). In S19A only `sw061b00` (37). **So a program whose key is the file and the number can go wrong on one date and one more file.** Programs whose key is the tag or the date and the number can go wrong everywhere.

## What we run

Of the 28 pages, 13 have a standing answer. Three of them were re-read by T-2595. Three are not run: the page on [ranges](../../theories/current/one-whale-ranges.md) widens the range of T-548, the page on [boundaries](../../theories/current/overlap-boundaries.md) uses the count of T-129, and [reply power](../../theories/current/reply-power.md) needs 1,000 made-up tables for each of 20 programs and uses the whole file in rotations only. The other seven, most linked first:

| Order | Result | Standing answer | What we compare (its distance from "no effect") | Its own rule for the answer |
| ---: | --- | --- | --- | --- |
| 1 | [T-129](../../theories/current/role-free.md) | Codas start inside another whale's coda more often than expected, 663 against 374.7 | ratio − 1 | ratio above 1 with any one date left out |
| 2 | [T-548](../../theories/current/join-cycle.md) | Others start within 1 s after the wearer more often than their own rhythm says, with one baseline per number: 1.92 (1.03 to 3.60) | log of the hazard ratio | 95% range above 1 |
| 3 | [T-1027](../../theories/current/voice-dependence.md) | The timing of one voice depends on another | mean score of the primary test | its printed reading |
| 4 | [T-1389](../../theories/current/coda-1389.md) | The number with the longer coda tends to have the longer one again: 72.9%, last coda 54.8% | 72.9% − 54.8% | beats both rivals, also with any one date left out |
| 5 | [T-1852](../../theories/current/coda-order-reversibility.md), test 2a | A *no*: no direction of time in the calls of one number | smaller of the two p values | its own frozen rule |
| 6 | [Tempo windows](../../theories/current/tempo-agreement-windows.md), S01 | Tempo of two whales is closer within 15 s than further away | excess within 5 s | both ranges above 0 |
| 7 | [T-765](../../theories/current/idle-roles.md) | Two predictions held: the idle whale calls next, and each number keeps its own rhythm | lead over the rival | limits of its plan, with any one date left out |

**T-1752 runs first as a check of our machine.** T-2595 found 1,590 pairs, +.049 and p about .045 by conversation.

## How

The programs of the authors stay as they are on `main` at `5dfbd1e6f`. We change the table that they read: number 2 of conversation 7 becomes 702. The wearer stays 1. Nothing else in the table changes ([check](check.txt)). Their test of the file is told the checksum of the original. For three programs we call their functions with their own constants in place of the whole script, because the script also does long work that the number does not touch: T-548 (function of its option `--posthoc-voice`, without rotations), T-1852 (test 2a with its seeds), and T-1752.

**Conversation of a coda.** S19A: `Bout`. S01: the `Bout` of its file, if the file has only one in S19A. Else the `Bout` of the S19A row of that tag nearest in time.

**Control.** The same number of cuts in the same files, turned to other moments, 40 times. For T-1852 the cuts are turned inside each tag, because its key is the date. The tempo program then runs on S01 only, since its S19A part has the conversation in the key.

**Also shown, not used for the answer:** numbers renamed only on 2 March 2015, and each file with several conversations treated as several files (as T-2595 did).

## Reading

- **Stands:** the author's own rule gives the same answer and at least half of the effect is left. For the *no* of T-1852: the same answer with at least half of the steps left.
- **Changes:** the answer goes or less than half of the effect is left, at least half of the cases are left, and at most 1 of the 40 wrong cuts goes as low.
- **Cannot be told:** all other cases. Then any cutting does the same, or too little is left.

We report the size of each change, whatever the reading. We also run seven programs that we sorted as "short window" or "taken together", three of them from rows of the README table. If the sorting is right, their output hardly changes.

## Can the rule tell?

[Made-up whales](worlds.txt) on the real timetable: same conversations, numbers and counts, but each whale has the codas and pauses of a real voice of another date, and listens to nobody. 20 tables of each sort.

Each cell: stands / changes / cannot be told. The rest of the 20 tables gave no standing answer to begin with. (T-1852 is not in the table: its *no* needs no link, and its rule was tested by its author.)

| Made-up whales | T-1752 | T-129 | T-548 | T-1027 | T-1389 | T-765 idle time | T-765 own rhythm | tempo windows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Number 2 stays one whale, no link | 19/0/1 | 0/0/0 | 2/0/0 | 1/0/0 | 3/0/0 | 20/0/0 | 20/0/0 | 0/0/1 |
| Number 2 starts again, no link | 17/0/3 | 0/0/0 | 0/0/1 | 1/0/0 | 4/0/0 | 20/0/0 | 20/0/0 | 0/0/0 |
| Stays, 30% of calls start with another whale | 16/0/4 | 20/0/0 | 20/0/0 | 20/0/0 | 0/0/0 | 20/0/0 | 20/0/0 | 6/0/0 |
| Starts again, 30% | 9/0/11 | 20/0/0 | 20/0/0 | 20/0/0 | 2/0/1 | 20/0/0 | 20/0/0 | 10/0/0 |
| Starts again, whales change habits together | 18/0/2 | 0/0/0 | 1/0/0 | 1/0/0 | 10/1/2 | 20/0/0 | 20/0/0 | 0/0/0 |
| Starts again, *artefact:* each conversation has its own habits | 4/9/7 | 0/0/0 | 0/0/0 | 0/0/1 | 8/0/1 | 20/0/0 | 2/0/1 | 1/0/0 |

What this shows:

- **False alarms.** Where number 2 is one whale all along, the rule never said "changes" in any of the 40 tables, for any of the eight results.
- **It can find an artefact, about every second time.** If every conversation has its own habits and the numbers start again, reading by file makes T-1752 see a joint change that no whale made (+.106 against +.010 by conversation). The rule said "changes" in 9 of 20 tables and "cannot be told" in 7.
- **Most of these results can hardly move.** Even where numbers start again, reading by file or by conversation gives nearly the same value for all but T-1752 and T-129. They weigh dates equally or use short steps, and only one date has such files. So **"stands" is what we expect**, and it says that the result does not rest on the numbers. It does not say that the result is right.

## What was seen before

The published numbers of all these pages, and all results of T-2595. The unchanged programs ran once to see that they give the published numbers (not T-548 and T-1852, which run first with the score). **No program but `check` has read a renamed real table.** Which pages have a standing answer was judged after the rule and the machine list were pushed.

## What it cannot show

- Whether numbers are right *inside* a conversation, or whether one whale has two numbers.
- Anything about the 567 programs of the first two rows that no standing page names. Most belong to `theories/failed`. They are listed, not run. A standing page can also name more than one program, and we looked at its own program only.
- We read the lines that use the number in the own programs of the 187 pages, not every line of them. The programs that we run were read in the parts that make the score.
- Whether an effect is real. All recordings were used before.

## Note after the review, before two more results are run (24 December 2026)

A second agent of the same model reviewed the study ([its recount](review.txt)). It found that two pages were sorted into the wrong class, because the program there turns or mixes the row of a number over the whole file to work out chance. We searched the 159 pages that we had left out for more of these, by looking for shuffles and rotations in the page's own program. Seven pages move to "whole file only in the baseline or the chance model", and `discoveries/fourth-click-dominica.md` moves to "no sequence", because its own program (`retagged_w04.py`) never reads the number. [reading.csv](reading.csv) has the new sorting, so the counts 79, 60, 17 and 16 above become 72, 61, 16 and 23, and 28 becomes 35.

Two of the seven have a standing answer. Their results are known to us as published and **not yet read by conversation**. We run both in [revisit.py](revisit.py):

- **[T-138](../../theories/current/reply-gap-anchor.md):** after a coda of one number, another number starts less often than its own row, turned within the file, says. Whole windows, 13 dates: 488 against 717.15, ratio 0.680. Effect: 1 − ratio. Own answer: ratio 0.8 or less. Its main question (last or first click?) has the answer "inconclusive" and is only printed.
- **[T-395](../../theories/current/role-arrival.md):** two calls with different labels reach two tags with different delays, in one recording. Labels are mixed within a recording for chance. We compare the printed lines.

Reading, wrong cuts and the "stands / changes / cannot be told" rule are those above.

## Note after the review of the plan by @DenisSergeevitch, written before anything below was run (24 December 2026)

His [review](https://github.com/DenisSergeevitch/whales2human/pull/2618#pullrequestreview-6494888964) asked for three points before the score. We saw it only after the score, so all of this is after the score. The text above stays as it was.

**1. The list was too short.** See the note in [rule.md](rule.md). Read 1,814 for 1,524 programs, 207 for 187 pages, and 40 for the 28 (35 after the first review) pages where a number joins codas over a whole file or tag: 14 in the score and 26 in the baseline or the chance model. 17 of the 40 have a standing answer. The three pages that he named, `tempo-loop.md`, `conductor.md` and `interleaved.md`, use the whole file in their chance model only. Their own answer is "inconclusive" or "unresolved", so there is nothing to hold or lose. We print what changes in them and read nothing. **Two added pages have a standing answer and are run now** ([added.py](added.py)):

- **[T-1805](../../theories/current/call-entropy.md), its row for Dominica:** the order of the calls of one caller holds information beyond repeats. One row of calls for each number and date. As published 0.222 bits, p .005, 1,005 calls without repeats. Effect: these bits. Own answer: p < .05, the limit of its plan for this row. The seven Pacific clans have no caller numbers and are not touched. Its direction test is open for Dominica and is only printed.
- **[T-1388](../../theories/current/last-gap.md), likeness of the last gap in one caller:** compares two calls of one number up to 1,000 s apart in a recording. Two answers. *Near:* within 10 s the calls of one caller are more alike than those of two (+.343, p .005, 3,069 pairs). *Far, a no:* at 100 to 1,000 s they are not (+.056, p .12, 30,575 pairs), so the likeness is "a passing state and not a signature". A number that changes its whale would hide a signature.

Rule and wrong cuts as above. **For a *no* one thing is added:** if it reads "stands", a planted effect must still be found in at least 80% of made-up tables with the renamed numbers, else it is "cannot be told". For T-1388 we plant a lasting habit as strong as the likeness within 10 s (.32). As published this is found in 82.5% of 200 tables. We ran the programs of both pages on the published tables only, to see that they give the published numbers.

**2. A standing *no* could be held by losing data.** Right. T-1852 kept its *no* on 257 of 376 steps, and our rule asked nothing about what those steps could still show. We add a power check ([power.py](power.py)): the author's own (his diagnostic D4, same seed, 100 made-up tables) on the renamed sequences, and 400 tables with another seed beside it. His page says that its *no* rules out two things: a rule followed in 25% of steps for rhythm (found in 93% of tables), and in 30% for click counts (83%). **The *no* of T-1852 stands only if both are still found in at least 80% of tables, in the author's own run. Else the reading becomes "cannot be told".** On the published table we get his numbers exactly. With 400 tables the click counts reach 77.5% there, so this half was near the limit before.

**3. "The rule never said 'changes' in any of the 40 tables, for any of the eight results" needs denominators.** Right. A table counts only if it first gave an answer that could be lost: 40 of 40 for T-1752 and for both parts of T-765, 22 for T-548, 21 for T-1027, 20 for T-129, 7 for the tempo windows and 3 for T-1389. And the sentence "nearly the same value for all but T-1752 and T-129" is wrong for **T-548**: where each conversation has its own habits it moves from +.062 by file to −.009 by conversation. None of those 20 tables gave T-548 a standing answer, so the rule could not catch it.
