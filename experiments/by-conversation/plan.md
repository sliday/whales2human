# Plan · Two pages of mine follow a caller number through a whole file. Do they stand by conversation?

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · Committed before either test was run by conversation. Base d9f92b0f3. Spent recordings.

## Why

@NikitaZhidkov found in [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) that on the tag of 2 March 2015 the caller numbers start again in each conversation, so "number 2" is not one fixed whale. That page checked T-1752, T-1560 and T-1866 and says that nobody went through the other programs. I went through mine. Seven of my programs read the caller numbers of S01 and are not covered there:

- **T-1530** (`call_memory.py`) forecasts the next kind of coda from the earlier codas of the same number in the file.
- **T-1751** (`order_arrow.py`), its Dominica row, takes two codas in a row of one number.
- Three W04 programs (`w04_tail_repeat.py`, `w04_tail_transfer.py`, `w04_tail_opening.py`) and their checks compare numbers only between calls less than 300 ms apart. No conversation ends in between. Nothing to do.
- `shared_occasion.py` and `odd_calls.py` use the named whales of the older table and not these numbers.

T-1530 is the one at risk. Its best supported result is that **a habit fades with time**. If the number passes to another whale, old codas say less about the next one without any fading.

## Method

The conversation of a call is the `Bout` of the S19A row of the same tag within 2 ms, as in #2595. Calls of `sw133a` are matched after taking 7,446.3 s from their time. Calls without a row join the conversation of their tag that is nearest in time. Then `REC` becomes file plus conversation, and both programs run unchanged with their published settings (T-1530 with 400 rotations, seed as published, T-1751 with 10,000 turns).

As in #2595, the same number of cuts is also placed elsewhere in the same files, 40 times, for the two gains of T-1530. If those cuts do the same, the change comes from shorter histories and not from the numbers.

## Verdicts, by the rules of the two old plans

- **P1, the habit fades:** held-out gain with p < .05.
- **P2, it reaches past the last call:** p < .05 and at least 0.05 bits.
- **P3 wear and P4 pull:** a fitted gain of at least 0.01 bits and p < .025.
- **T-1751, Dominica:** had no verdict and gets none. The new number is given.

If one of these changes, the old page says so at its top. If none does, it gets one line with the new numbers.

## Predictions

1. No verdict changes. Dates count equally in T-1530, and only two of 13 dates have files with more than one conversation.
2. The gain of P1 falls, by less than a third.

What I know already: the published numbers of both pages, by date for T-1530, and everything on the page of #2595.

## Added on 24 December, after the first results and before this run

The cut also takes the older calls of the wearer away, whose number does not change. @NikitaZhidkov showed in [#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618) that this matters for T-1752. So both programs run once more with the files whole: **in each conversation every number but 1, the wearer, becomes a new caller** (`--callers`). Settings and verdict rules are the same.

**Prediction:** no verdict changes, and P1 lies between +.110 and +.130. Known already: all numbers on the page of this audit.

## Added later on 24 December, before the direct count is run with only the numbers renewed

Going through my own saved output I found a change that the page did not tell. T-1530 has a section on a trap: a caller repeats itself more often when the call in between was of its own last kind. By file this was +14.6 points, and 11% of the moved calls reached it. By conversation ([check.txt](check.txt)) it is +14.0, and 4.5% reach it, 18 of 400. That is below .05, one-sided, in a check made after the result.

So the direct count also runs with whole files and new numbers for everyone but the wearer (`--check --callers`). **Prediction:** between 3% and 15% of the moved calls reach the difference, and they give at least half of it on average. Whatever comes out, the section keeps its warning and claims no matching: it was not planned, and moved calls already give more than half.
