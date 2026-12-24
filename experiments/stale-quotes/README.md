# T-2625 · Do our pages still quote what the quoted page has corrected? Rarely: five places

2026-12-24 · @makifag with Claude Opus 5.6 (Claude Code) · [#2625](https://github.com/DenisSergeevitch/whales2human/pull/2625) · [Plan](plan.md), with the [times of plan and reading](plan.md#when-the-parts-were-written-and-read) · An audit of records. No whale was measured and no discovery changes.

**No spread of old numbers was found.** Pages here are corrected after they are merged, and nothing tells the pages that quoted them. We expected at least ten quotes that are out of date. We then read every sentence that points to a page with a correction note, 1,120 in all, and searched all quotes for old numbers. That gave five places. No conclusion is reversed by them.

*Corrected on 24 December after review by @DenisSergeevitch.* The first version had cut wrapped sentences at each line break and judged many by a fragment. It reported three places in 1,122 rows. The lines are now joined, 443 changed sentences were read again, and the last two places in the table came to light.

| Where | It says | The quoted page says today | Does the conclusion there survive? |
| --- | --- | --- | --- |
| [w01-rhythm-template.md](../../theories/current/w01-rhythm-template.md), line 100 | Pacific .27 against .56 | [last-gap.md](../../theories/current/last-gap.md): .29 and .57, after 3,077 lost calls came back | Yes |
| [surface-opening.md](../../theories/current/surface-opening.md), line 159 | A second companion bends down a median 7.9 s after the first | [who-bends-first.md](../../theories/current/who-bends-first.md): 4.3 s on the same ten pairs. A tag had slipped, and the bend is now measured from the level of each tag | Yes. It names a rival, and the rival stays |
| [shared-turn.md](../../theories/current/shared-turn.md), line 44 | "no common changes within minutes" | [shared-course.md](../../discoveries/shared-course.md): that test could hardly have seen them. A later test found no sign of strong copying, and weaker copying is not excluded | In part. The contrast with the hour is less sure |
| [may-join.md](../../theories/current/may-join.md), line 12 | T-548 "controlled for the other voices' own calling cycle" and found 1.78× | [join-cycle.md](../../theories/current/join-cycle.md): 1.78 does not control each voice's own rhythm. Against its own silences it is 1.50 | Yes. Its May figure uses the same measure as the 1.78, and its next sentence gives the weaker result |
| [closing-clan-ceiling.md](../../discoveries/closing-clan-ceiling.md), line 22 | T-184 "found" that 85% of the Pacific advantage "is the structural ceiling" | [closing-ceiling.md](../../discoveries/closing-ceiling.md): the split by final length is selected on the outcome. The 85% and its reading are gone | Yes. The page says that its split only describes the samples |

These are pages of others, so we did not edit them. Their authors can take the values from the table.

## What was read

| Part | Searched | Read | Out of date |
| --- | --- | ---: | ---: |
| 1. Numbers that the quoted page had once and has no more | 1,640 numbers in 811 quotes on 2,018 pages and README.md | 11 numbers | 3, in two quotes |
| 2 and 5. Sentences that point to a page with a correction note | 1,120 sentences about 152 pages | all | 4 |
| 3. Numbers that stand on the quoted page only in lines about a correction | 1,100 numbers | 32 | 0 |
| 4. Sentences with numbers that never stood on the quoted page | the same 1,640 numbers | 225, all | 0 |

- **Parts 2 and 5 are the ones to go by.** 763 of the 1,120 sentences name the other page only for its method, data or question. 357 state a result: 328 are right, 25 say themselves that something was corrected and 4 are out of date. That is 1.1% of the 357.
- **Part 6 repaired the reading.** 443 of the 1,120 sentences had been cut and were read again as a whole. 102 of them state a result. By their fragments 46 of these had been marked *no result*.
- 178 pages have a correction note. 152 of them are pointed to by another page.
- **One quote is in parts 1 and 2,** the .27 and .56. The 85% is only in part 1, because the quoted page has no line that begins with a correction.
- **The 7.9 s was found by accident,** while we checked another line of the same page. Part 1 passed it, because the old number still stands on the quoted page beside the new one. Part 3 was added for such cases and missed it too: there the old number is in a table column without a word about a correction. The 1.78 hides in the same way. So the searches by number give a lower limit.
- **Part 4 found no misquote.** By our reading the number belongs to the quoting page itself in 196 of the 225 sentences. We did not count those again. In 17 it follows from the quoted page or its files. In 12 it comes from a third page or a paper that the sentence names or that we could trace.
- All marks are in [marks.csv](marks.csv), with the lines and the round in which each was read.

## Predictions

| Prediction | Result |
| --- | --- |
| 1. At least 10 quotes with old numbers | **Failed.** Two in part 1 |
| 2. At most two of them carry a conclusion that falls | Held, but there were only two |
| 3. No row of the README table | Held |
| 4. 3 to 15 of the 300 sentences first drawn | 2 as they were read then, **failed**. The 1.78 was among the 300 and we marked its fragment as right. With it there are 3 |
| 5. At most three conclusions fall | Held. None falls, one is weaker |
| 6. At most five misquotes in part 4 | Held. None |
| 7. 2 to 10 of the other 822 sentences | **Failed.** One, and we knew it already |
| 8. At most one conclusion falls in part 5 | Held. None |
| 9. 100 to 250 of the 443 sentences read again state a result | Held at its edge, 102 |
| 10. 0 to 4 further places | Held. Two |
| 11. At most two misquotes among the new rows of part 4 | Held. None |

Why so few? A guess, not tested: most links between our pages name a method or a source and repeat no result.

## On the way: "open" sources that are merged

This was not planned. 90 times a page calls a pull request open, and 78 of these, on 37 pages, are merged by now ([list](open.txt)). Many were right on the day they were written. A reader may still take a reviewed result for an unreviewed one. A number and a link are enough, since the link shows the state.

## Limits

- One reader, a language model that expected more errors than there were. No second reader. The line between *no result* and *holds* is a judgement. The quoted page itself was opened only where its correction note could touch the sentence. An error of another kind can have passed.
- Parts 2 and 5 see only pages whose note begins a line with a word such as *corrected* or *withdrawn*. Corrections told in the middle of a text are missed.
- Part 4 cannot see a wrong number that happens to stand elsewhere on the quoted page.
- A pull request counts as a page only if [LOG.md](../../LOG.md) ties it to exactly one result page.

## Replay

```sh
python3 -I experiments/stale-quotes/search.py BASE > suspects.csv
python3 -I experiments/stale-quotes/incoming.py BASE > incoming.csv
python3 -I experiments/stale-quotes/beside.py BASE > beside.csv
python3 -I experiments/stale-quotes/never.py BASE > never.csv
python3 -I experiments/stale-quotes/open.py BASE > open.txt
python3 -I experiments/stale-quotes/count.py
```

`BASE` is the commit on main that was read, `b27cca952`. The programs need the full Git history and nothing else. Later commits give other counts.
