# Plan · Which results on S01 change if a caller number is followed only inside one conversation?

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · Committed before any program ran on the changed table. Base e4b64a129. An audit of programs, on spent recordings.

## Why

@NikitaZhidkov found in [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) that the caller numbers on the tag of 2 March 2015 start again in each conversation. Three results were checked there and two in [#2605](https://github.com/DenisSergeevitch/whales2human/pull/2605). Both pages say that many other programs read the same table and that nobody went through them.

## What is changed

In the [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue table the name of a recording is a file and, in most cases, the second at which a conversation starts, such as `sw061b001_124`. Four files have no such second: `sw061b002`, `sw061b003`, `sw061b004` and `sw100b003`. They hold 3, 31, 3 and 3 conversations by the column `Bout` of [S19A](../../SOURCES.md#s19a-retagged-deployment).

[make.py](make.py) gives the calls of these four files names of the same form, file and first second of the conversation. **Nothing else in the table changes**, not a number, time or row order. A call without a row in S19A joins the conversation of its tag that is nearest in time.

## Which programs

The programs from the 375 commands of [#2442](https://github.com/DenisSergeevitch/whales2human/pull/2442) that gave an output on our computer and whose code, or a module that it loads, names the checksum of this table and reads both `REC` and `Whale`. The programs checked in #2595 and #2605 and the W04 programs named there are left out. That gives the commands in [commands.tsv](commands.tsv). They include the twenty retired reply tests behind [T-2103](../../theories/current/reply-power.md).

Each command runs twice, on the published and on the changed table, unchanged and with its published random start. A wrapper answers the checksum question for the changed table, because every program refuses another file. Limit 150 seconds a run.

## What is compared

1. **Verdict words**, by the list in `compare.py` of #2442.
2. **Printed p values** that change sides of .05, or of the limit that the program itself uses.
3. **Any other wording**, with numbers masked.

A changed verdict is then looked at by hand: is the new name used to follow a number, or does the program need the old name for something else, such as finding an audio file or a date? Only the first kind counts. For each that counts, the same number of cuts is put at other places in the same files, 20 times. If most of those change the verdict too, the length of the history matters and not the number.

## Predictions

1. At most three programs change a verdict.
2. No failed or inconclusive test turns into support.
3. No result now called supported loses its verdict.

## Limits set in advance

The conversations are the annotators' own. A result that stands here may still suffer from wrong numbers inside a conversation. Programs that did not run here are listed by #2442 and stay unchecked. I do not edit pages of others. Changes are listed for their authors.
