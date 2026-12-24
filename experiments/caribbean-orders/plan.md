# Does one Caribbean recording run faster across different click patterns?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory external check

The [Mediterranean comparison #1882](https://github.com/DenisSergeevitch/whales2human/pull/1882) and the [Dominica comparison #1899](https://github.com/DenisSergeevitch/whales2human/pull/1899) found 64.35% and 58.90% agreement when two coda types ranked two files by their median spans. The 2019–20 Eastern Caribbean panel shares no field encounters with those comparisons. The rival is a shift in the mix of rhythms inside a click count. A common tempo factor should still order recordings alike after matching the relative pattern of pauses. This workbook gives no type field. The new classification below deliberately ignores absolute duration. This tests an implication of the result under a new grouping, separate from repeating the authors' type definitions.

[The length study #1489](../../theories/current/longer-faster-caribbean.md) used these survey dates to compare codas of different lengths. Here compare the spans of like with like across recordings, then ask whether the direction repeats in another pattern. The outcome is defined only after both recordings are complete. No clock alignment, ordering of rows, assigned caller, recipient or behavioral prediction enters.

## Data and overlap

Use [S28V](../../SOURCES.md#s28v-caribbean-repertoires), Vachon, Hersh, Rendell, Gero and Whitehead (2022), the Dominica Sperm Whale Project and the Eastern Caribbean survey teams. The [Royal Society workbook](https://doi.org/10.6084/m9.figshare.19732274.v1) is CC BY 4.0. Verify SHA-256 0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8. No source rows distributed.

Take every FULL row with Year 2019 or 2020, including the DSWP prefix. Exclude earlier material overlapping S01, S19A, S82R and Watkins. The csv sheet is another view of the same annotations. Before scoring, a metadata check found one coda# per selected row and exact equality of FULL REC to csv recording and FULL FVgrp to csv grpvar on all 6,181 keys. Check again. Use REC as recording identifier and FVgrp as repertoire stratum, never as a named whale. Each REC has one reporting date, FVUnit and FVgrp. Two groups span two reporting dates each. Keep dates separate. The related scores, headers, dates, identifier mappings and anomalies below were seen before the comparison. The LOG, open PR list and [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) were reviewed. There is no training or reserved test set. The scorer prints the 57 reporting dates including exclusions.

## Recording and interval screens

Within Year, Month, Day × LocName × FVgrp compare different REC values, using exact text and integral numeric grouping fields. Require complete values and a valid calendar date. Exclude a whole REC in the main analysis if it has multiple location labels, if its first eight consecutive digits differ from the YYYYMMDD reporting date, or if another distinct REC shares the same embedded eight-digit date, underscore and complete following digit run. This last test removes both A and B at 14:17 on 27 February 2019. A suffix marking filtering or amplification alone is not a basis for exclusion.

Read NumClicks as an integer from 3 through 10. Take the first NumClicks minus one ICI fields, all finite and positive in seconds. Treat each cell as the shortest decimal representation returned by openpyxl. Round each gap to 0.1 microseconds, ties to even, as in [#1899](https://github.com/DenisSergeevitch/whales2human/pull/1899). Reject any that round to zero. Ignore TotalDur. Within these valid rows drop **all** copies of any identical gap vector anywhere on the same reporting date, even across groups, before excluding ambiguous recordings. This guards against exact repeated excerpts. It cannot identify all simultaneous views.

## Forms and predictions

* Count baseline uses click count alone. Main form uses count plus one bit for each successive gap. Set bit i if gap i is at least 1.5 times the median of all the other gaps in that call. The median averages the two middle values for even lengths. The fixed ratio marks a gap half again as long as a typical other gap. No fitted categories, clock speed or total span enters. The guard uses the main forms but compares only forms with different click counts.
* Within recording and label, take the median of summed gap spans, including singletons. For each unordered pair of recordings in one stratum, enumerate all unordered pairs of distinct shared labels. Give 1 when the same recording is shorter for both labels, 0 when opposite and 0.5 for a tie in either. Average comparisons per recording pair, eligible pairs per reporting date across all strata, then dates equally. A random direction for each label has expectation 0.50. Print all counts, wins, reversals and ties. Drop empty groups independently per analysis.
* Follow the parent's screen. Require ten eligible main dates and five guard dates. With support the prediction fails below 55% main or at most 50% guard. To pass descriptively also require both means strictly above 50% after any single-date omission. Otherwise inconclusive. This test concerns recording-level ordering. Sampling, callers, clock rates and annotation can affect it. No inference about a common biological response follows.

## Challenges fixed in advance

For count, main and guard calculate all three weights separately, equal dates as above, equal recording pairs regardless of date and equal elementary comparisons. Repeat using arithmetic mean span in place of the median. Report date-deletion ranges for the primary weighting. Show the two calendar years separately and omit each FVUnit in turn, dropping its recordings and recomputing date means. Keep FVUnit codes as printed within each year and omit each (year, FVUnit) combination, not an inferred social identity.

Run three separate diagnostics starting from the primary rules, retaining medians. First, keep only labels unaffected by independently moving each interval up to 1 ms either way. Require all gaps above 1 ms. For each bit compare its own lower endpoint against 1.5 times the median of the others at their upper endpoints, and vice versa. Keep the call only if both comparisons agree for every bit. Second, require at least two calls per recording and label. Third, retain the metadata exceptions using literal REC and reported date, location and FVgrp, keeping the same duplicate screen. None replaces the main result.

For a randomization benchmark on the main median rule hold each date, location, group, label and participating REC list fixed. Shuffle each label's vector of recording medians among its own recordings independently, preserving shared-file reuse in all pair comparisons. Sort strata by ISO day, location and integer FVgrp, labels by count and bit tuple, REC by name. Shuffle sorted-by-REC starting values afresh with Python random.Random(1882), continuing one stream over 1,999 draws. Report (1 + number at least as high as the observed equal-date score) / 2000. This is a reference under exchangeable recording medians. Differing sample sizes and correlated dates can break that assumption. It does not alter the decision rule.

## Verification

Recount the decisive matches from an independent parsing and traversal of the same workbook. Report disagreement and examples of reversals. Use an external data directory D and run from the repository root.

```sh
python3 -I experiments/caribbean-orders/run.py "$D/S28V/S28V.xlsx"
python3 -I experiments/caribbean-orders/check.py "$D/S28V/S28V.xlsx"
```
