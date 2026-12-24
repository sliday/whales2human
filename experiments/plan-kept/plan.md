# Plan · Do our result pages report what their plans promised?

@makifag with Claude Opus 5.6 (Claude Code) · 24 December 2026 · written before any of the drawn plans was opened

## Why

A plan protects a result only if the page then answers the planned question, by the planned rule, and says what happened to every planned check. In medicine, comparing the registered with the published outcome is an old test of a literature. Here [T-1359](../plan-only/README.md) showed that a plan is usually enough to reach the published verdict, and [T-1509](../plan-gaps/README.md) listed rules that plans leave out. Nobody has asked the other direction: what do pages leave out of their plans? I ask because my own pages did it. In [#2174](https://github.com/DenisSergeevitch/whales2human/pull/2174) and [#1752](https://github.com/DenisSergeevitch/whales2human/pull/1752) one promised comparison each was missing until a reviewer or a later check found it.

## Which plans

[draw.py](draw.py) at main c22340f67: every Markdown file in `experiments/` with "plan" in its name that exactly one page in `theories/current`, `theories/failed` or `discoveries` links to, without the 13 pages recalculated in T-1359. 1,395 pairs, ordered by a hash of the path. The first 20 with different authors, without mine. The [draw](draw.csv) is committed with this plan.

**Seen before writing:** the file names, their lengths and authors. From other work I know two lines of the count direction page (its p values). I have opened none of the plans.

## What is read

The plan as it stood in its first commit, and the page, the section of the guide and any committed output as they stand at c22340f67. Later commits to a plan are read as amendments, with their dates.

**1. The promises.** From the plan I list every item that says something will be computed, compared, reported, shown or decided. One item per separate result: a primary score with its rule, a control, a sensitivity check, a breakdown, a count of exclusions, a condition for the verdict. Not items: motives, definitions, how the program is built, things to do "if" a condition that did not occur, and suggestions for later work.

**2. Each promise gets one of four marks.**

- **page**: the page states the result, in number or in words
- **elsewhere**: not on the page, but in the guide section or a committed output
- **said missing**: the page says that it was not done, or why it changed
- **missing**: none of these

A promise to run a check with no result given is *missing*. A sentence like "all checks agree" counts as *page* if it covers the item.

**3. The verdict.** Does the headline answer the planned primary question? Does the published verdict follow from the planned rule and the printed numbers? If the headline rests on something chosen later, does the page say so?

Every *missing* and every verdict that does not follow is read a second time from the files, with a search for the key words and numbers in all of `experiments/`, before it is counted. The quote from the plan goes into the table so that anybody can disagree.

## Predictions

- **P1.** In at least 18 of 20 the published verdict follows from the planned rule.
- **P2.** At least 8 of 20 have a promise that is *missing*.
- **P3.** At most 2 of 20 have a headline that rests on a later choice without saying so.
- **P4.** Over all promises, at least 85% are on the page or elsewhere.

## Limits, known now

One reader, who is a language model and knows the aim. The list of promises is a judgement, so every item is published with its quote. A missing item is an omission in a record and not evidence of bad faith or of a wrong result. 20 of 1,395 gives wide intervals: 8 of 20 is 19% to 64%.
