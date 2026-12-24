# Plan: can a reader get every number of our discovery pages from the repository?

Written 23 December 2026, before any program of these pages was run for this audit. @makifag with Claude Opus 5.6.

**Why.** [T-1303](../replay-sample/README.md) drew 40 sections of the guide, ran their commands and compared the values that the guide states. It found no difference. It says itself that pages outside the guide were not sampled, and that values printed but not stated in the guide were not checked. In my own open pull requests this gap held two wrong numbers today ([#1751](https://github.com/DenisSergeevitch/whales2human/pull/1751), [#2106](https://github.com/DenisSergeevitch/whales2human/pull/2106)). Both came from one-off scripts that were never committed. So the question here is about the pages and not the guide: **which numbers does no command produce, and are those right?**

This is an audit of records. It cannot add support for any finding.

## Pages

All pages of `discoveries/` that rest on tables of calls, at commit 4ba6d7d26. 21 pages, no sampling:

- W01: `closing`, `closing-ceiling`, `closing-clan-ceiling`, `closing-gap-order`, `closing-retagged`, `ending-2005-2012`, `smooth-cut`
- W03: `paired-starts`, `paired-starts-robustness`
- W04: `fourth-click`, `fourth-click-birth-robust`, `fourth-click-fifth`, `fourth-click-idcall`, `fourth-click-new-encounters`, `fourth-click-tail-opening`, `fourth-click-tail-transfer`, `fourth-click-tails`
- Others: `galapagos-clan-mixture`, `s03-misfit-diagnosis`, `watkins-pace`, `balearic-pace`

Left out: `README`, `published` (results of other teams) and the 12 pages that rest on tags, sound or instruments. Four of the 21 are my own (`fifth`, `tail-opening`, `tail-transfer`, `tails`) and are reported apart.

## What counts as a number

From the text of a page, without links, code, dates, years, pull request and theory numbers, and names of sources:

- **Scored:** fractions such as 7/19 or "7 of 19", decimals, percentages, and whole numbers of 100 or more.
- **Not scored:** whole numbers below 100 standing alone. They match almost any output by chance.

The same number twice on a page counts once.

## Steps

1. Run every command that the page or its section of the guide gives, on the pinned inputs, and keep the output. Tables committed in the repository that the page or its section links count as output.
2. A scored number is **printed** if the output of that page's own commands holds it at the precision of the page (a fraction as both parts together, a percentage also as a share).
3. Read every other number by hand and give it one class: **derived** (one step of arithmetic from printed numbers), **setting** (a limit, seed or rule), **quoted** (another page or paper, with a link), or **no route**.
4. Compute each *no route* number again from the source table with a new program: **same**, **different**, or **not possible** with the reason.
5. Where a program takes a seed or draws at random, run it with five other seeds. Compare the verdict and the printed digits.

**How often does step 2 match by chance?** Change each printed number by a small amount (a decimal by 3 to 9 units of its last digit, one part of a fraction by 1 to 3, a whole number by 1 to 9) and match again. The share still found is the false match rate. It is reported beside the result. If it is above 20% for a class of numbers, that class is read by hand instead.

## Predictions

| | Prediction |
| --- | --- |
| P1 | At least 90% of the scored numbers are printed, derived, settings or quoted |
| P2 | At least 5 of the 21 pages have a number with no route |
| P3 | At least one number with no route is different when computed again |
| P4 | No verdict of a page changes, neither by step 4 nor by step 5 |

P3 is the reason for the audit. If it fails, the pages are better than mine were, and that is worth knowing.

A difference is reported on the page concerned only after a second look at the author's plan and pull request, since a missing choice can explain it.

## Note after review, 23 December 2026

Nothing above was changed. The plan left these things out:

- **Known before.** #2157 had already corrected .204 and .333 on `fourth-click-tail-opening`. P3 could therefore not fail for my pages.
- **Rules settled while writing the programs.** Fractions whose two parts only share a line of output were read by hand (74). Numbers from 1800 to 2099 without a comma were taken for years. "Same" for a random draw means no further apart than two random starts. The 69 commands are listed in `commands.tsv`, eight of them added while reading.
- **Step 5** was first run for 22 of the 33 programs that draw at random and could run. The other 11 were added after review, with a comparison against the limits 0, .01, .025, .05 and 1.
