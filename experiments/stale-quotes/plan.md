# Plan · Do our pages still quote numbers that the quoted page has corrected?

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · Committed before the search program existed and before any quote was read for this. Records on main at b27cca952. An audit of records, no new analysis of whales.

## Why

Pages here are corrected after they are merged. The rules ask that a correction stays visible on its own page. Nothing tells the other pages that quoted the old number. A reader of such a page then learns a value that its source has withdrawn.

Near relatives: `experiments/discovery-numbers` compares the table in README.md with its pages. [#2622](https://github.com/DenisSergeevitch/whales2human/pull/2622) runs old commands on corrected inputs. Neither looks at quotes between pages.

## The search, by machine

**Quoting pages:** README.md and every page of `discoveries/`, `theories/current/` and `theories/failed/`, without the index pages.

**A quote** is one sentence or one table cell row that

1. points to exactly one other result page, by a link to the page or by a link to a pull request that LOG.md ties to exactly one result page, and
2. has a number with a decimal point, a percent sign, a thousands comma or at least three digits. Dates, T numbers, pull request numbers, source IDs, file names and code are not numbers here.

**Suspect:** a number of the quote that

- does not stand in the quoted page today, also not after rounding to the digits of the quote, nor as a percent of a share,
- does not stand anywhere else in the quoting page's own results, that is, in a sentence without a link, and
- **did stand in an earlier version of the quoted page.** Versions that were on main and versions that only existed in the pull request are kept apart.

## The reading, by one language model

Every suspect is read with the quote, the page today and the old version. Marks:

- **stale:** the quote gives the old value as the result of the other page, and that page now gives another value for the same quantity or has withdrawn it.
- **told:** the quote itself says that the number is old or was corrected.
- **other:** the number means something else, or still follows from the page today.
- **unclear.**

For each stale quote: does the conclusion that the quoting page draws from it survive the new value? Yes, no, or cannot be told.

If there are more than 150 suspects from main, 150 are drawn by hash. Those from unmerged versions are read up to 50, drawn by hash.

## Predictions

1. At least 10 quotes are stale.
2. At most two of them carry a conclusion that does not survive the new value.
3. No row of the README table has a stale quote.

## Limits set in advance

The search misses quotes in words ("about twice"), quotes with links to several pages, and numbers that the page still prints next to their correction. So it gives a lower limit. One reader. I do not edit pages of others. The stale quotes are listed for their authors with the line and the value of today. My own I correct.

## Part 2, added 2026-12-24 after the first run of part 1 and before any of its sentences was read

Part 1 gave 10 suspects out of 1,216 numbers. That is too few to read 150 of, and it looks only at numbers. Sentences without a number can be out of date as well. So part 2 starts from the corrections.

**Pages with a note:** result pages with a line that begins with *corrected*, *correction*, *withdrawn*, *retracted* or *superseded* (`incoming.py`). There are 178. **Pointing sentences:** every sentence or table row of another result page or of README.md that points to one of them, 1,122 on 613 pages. These two counts are all that was seen.

**Draw:** in the order of the identifier, the first 300, at most one for each pair of pages.

**Reading:** the sentence, then the correction note of the other page. If the note could touch what the sentence says, also the page itself and the date on which the sentence was written. Marks:

- **stale:** the sentence states something as the result of the other page that the note has changed or withdrawn.
- **holds:** the sentence states a result, and it is still right.
- **no result:** it names the page for its method, data, question or author only.
- **told:** it says itself that something was corrected.
- **unclear.**

**Predictions:** 4. Between 3 and 15 of the 300 are stale. 5. At most three of these carry a conclusion that does not survive.

Every sentence marked stale is read a second time from the full pages before it is reported.

## Part 3, added 2026-12-24 after reading parts 1 and 2, before its search was run

While checking part 2, one stale number turned up that part 1 had passed: `surface-opening.md`, line 159, gives a median of 7.9 s for #1428, which now says 4.3 s. The old number still stands on that page beside its correction, as our rules ask. Part 1 took it for a number of today.

**Search:** the numbers of part 1 that stand on the quoted page today, but there only in lines that speak of a correction or an earlier version (`corrected`, `correction`, `first version`, `earlier version`, `first score`, `first report`, `frozen score`, `withdrawn`, `superseded`, `before review`, `had said`, `in place of`, `instead of`, `was`/`were` before a number in brackets). All of them are read, with the marks of part 1. No prediction: one case is known.

## Part 4, added 2026-12-24 after the first report was published in #2625

The first report names a gap: 282 numbers stand in a quote and never stood on the quoted page. A drawn 30 of the 161 sentences that hold them were looked at without marks, and none looked like a misquote. Now all 161 are read and marked.

**Marks, one for each sentence:**

- **own:** the number is a result, setting or count of the quoting page, or a digit that is no result (a version, a row, a file).
- **follows:** the quoted page does not print it, but it follows from the page, its program output or its tables, or it is the same value with more digits.
- **elsewhere:** the number belongs to a third page or paper, and the link beside it points to something else.
- **misquote:** given as the result of the quoted page, and that page says something else.
- **not found:** given as the result of the quoted page, and we cannot find it there or in its outputs.

Every *misquote* and *not found* is read a second time from both full pages.

**Prediction 6:** at most five of the 161 are misquotes or not found.

## Part 5, added 2026-12-24 before any of its sentences was read for it

Part 2 drew 300 of 1,122 sentences and found two out of date. A list for the authors should be complete, so the other 822 are read too, at the same commit `b27cca952`. This includes further sentences for a pair of pages that part 2 already had.

**Reading:** in groups by the quoted page. First its correction notes, then all sentences that point to it. The marks are those of part 2. If a note could touch a sentence, the page itself is read, and every *stale* is read a second time from both full pages.

**Prediction 7:** 2 to 10 of the 822 are stale. **Prediction 8:** at most one of these carries a conclusion that does not survive.

## Part 6, added 2026-12-24 after the review of #2625, before its sentences were read

@DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/2625) that `search.py` cut a sentence at every line break, while this plan calls a quote one sentence. Many rows held a fragment such as "[#865]" and were marked *no result*, though the whole sentence states one. All parts used the same splitter.

**Repair:** wrapped lines are joined to one paragraph, list item or quotation before the split. A full stop after "al.", "Fig.", "e.g." and the like or after an initial ends no sentence. Commit read: still `b27cca952`. The line given is that of the first link.

**What changes, counted before reading:** part 2 and 5 together have 1,120 sentences on the same 152 target pages (178 have a note, 26 of them are pointed to by nobody). 677 are the same as before and keep their marks. **443 are new texts and are all read again,** whatever the mark of their fragment was. Part 1: 1,640 numbers in 811 quotes, one new suspect. Part 3: 11 new rows. Part 4: 225 sentences, 93 of them new texts. All new rows are read. While the splitter was tested, seven of the 443 were printed.

**Reading and marks** as in parts 1 to 5. Every *stale* and *misquote* is read a second time from both full pages.

**Prediction 9:** 100 to 250 of the 443 state a result. **Prediction 10:** 0 to 4 further places are out of date. **Prediction 11:** at most two misquotes in part 4.

The draw of 300 in part 2 was made from the cut rows. It has no use any more, since all sentences are read, and its share is not reported again.

## When the parts were written and read

A correction: the header of the report said that each part was committed before its reading. From the log of the session, 24 December, UTC+2:

| Time | Step |
| --- | --- |
| 12:46:15 | The ten suspects of part 1 printed and read |
| 12:47:39 | Plan of part 2 committed |
| 12:47:42 to 12:48:07 | The 300 sentences of part 2 printed in four pieces and read once |
| 12:48:31 | Plan of part 3 committed. Its first line says "after reading parts 1 and 2". That means this first pass |
| 12:48:39 | The 21 rows of part 3 printed |
| 12:49:27 to 12:50:06 | 300 sentences again, the cut ones in their context, and the pages behind doubtful ones |
| 12:50:32 | Marks of parts 1 to 3 written |

So the plan of part 2 came before its reading, and the plan of part 3 before its search, but between the first pass and the marks of part 2.
