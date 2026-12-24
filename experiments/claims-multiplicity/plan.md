# Plan · Two claims recounted from the text, and the whole project counted once

Written 2026-12-23 and committed before any outcome below was computed. Base revision `15e5f526d`. Analysis by Claude Code (Opus 5.6). Owner and PR number unassigned.

## What I had already seen

The [W01](../../discoveries/closing.md) and [W04](../../discoveries/fourth-click.md) pages with all their published counts, [T-28](../../discoveries/fourth-click-new-encounters.md), [T-193](../../discoveries/closing-clan-ceiling.md), [T-197](../../discoveries/fourth-click-birth-robust.md), the source and method text for S01 to S05, the headers and first rows of the source tables, [T-955](../selection-audit.md), the [null bench](../../tools/null-bench.md), the [encounter register](../../tools/encounter-register.md), 12 random [LOG](../../LOG.md) rows and the openings of 10 random theory pages. No scoring program of W01 or W04 was opened. No count over the log was made except its number of rows (about 1,660). Part A is a **recount and sensitivity check of reused recordings**, never a replication.

`assets/progress.json` cites W01 for three checks of the PATTERN stage. It does not cite W04 anywhere. W04 is audited as a listed discovery, not as a check on the bar.

## Part A

### Reading the data

All gaps in seconds, taken from the ICI columns up to the click count minus one (S05 has no count: use the gaps before the first zero or blank). A row whose number of positive gaps differs from its count minus one is dropped and counted.

- **S01 dialogues.** `swYY_DDD` in REC gives the year and day of year. DDD 106, 114, 119 (2014), 061, 078, 085, 090 (2015) are the seven development dates. Two rows on the same day from different tags (letter), of equal length and with every gap differing by less than 2 ms, are one call: keep the first in file order.
- **S01 older table.** `DominicaCodas.csv`, day first, years 2005 to 2012, W04 only.
- **S04.** 27 launch worksheets, first sheet, click times from column five. Dates 140 and 143 of 2018. Same duplicate rule. W04 also leaves out `sw143a_Coda_8`.
- **S02, S03, S05.** Every row, grouped by `date` as written. S05 is one date.
- **W04 on S01 dialogues.** The page excludes "disputed duplicate assignments" and rebuilds row 110 from sound. The text does not define the first and the second is manual. I score the table as published under the W01 duplicate rule and also with *both* copies dropped, and report the difference rather than tune it away.

### W01 as I read it

Eligible: nine clicks or more, gaps 1 to 8 at least 15 ms, gaps 1 and 2 at most 230 ms. Pace: median of gaps 1 to 6, or, if gap 1 or 2 is at least 100 ms, of the six after the larger (tie: the first). Pace from 30 to 60 ms inclusive. Trigger: first gap i ≥ 8 of at least 100 ms, at click k = i + 1. Correct if n − k ≤ 2. Peers: other eligible calls of the same date and collection with n ≥ k, no gap 8…k−1 of 100 ms or more, elapsed time at k within 100 ms, pace within 10 ms. Rank by |elapsed| + 4 |pace|, take up to three, ties in file order. Expected = mean over peers of (n − k ≤ 2).

### W04 as I read it

Gaps 1 and 2 at least 220 ms, gap 3 from 15 ms to below 160 ms. Ratio = gap 3 / mean(gap 1, gap 2). Sharp below 1/3. Hit: n ≥ 7. Peers: mild calls of the same date and collection with max/min at most 1.15 on each of the first two gaps, ranked by summed squared log differences, up to three.

### Reproduction verdict

*Reproduces* if every published count of a row matches exactly. Otherwise the difference is listed case by case after reading the original program, which I open only at that point.

### Rivals, in order of simplicity

| | W01 | W04 |
| --- | --- | --- |
| R0 base rate | share of eligible calls, same collection, with n − 9 ≤ 2 | share of all gated calls with n ≥ 7 |
| R1 counting alone | other eligible calls of the same date that reached click k, **whatever their gaps**: share with n − k ≤ 2 | mild calls of the same date, no gap matching |
| R2 published peers | as above | as above |
| R3 ceiling / composition | forecasts whose n ≤ 11 cannot be wrong at k ≥ 9; score only n ≥ 12, and split by clan | peers from the same date **and the same caller label within the recording** (S01), or the same unit (older table); names of the types the hits belong to |
| R4 annotation | time from the last click to the next call of the same local caller for triggered and untriggered calls; largest gap inside any call, per collection, as an estimate of the cut-off; how far a cut-off alone would carry the forecast, by continuing each trigger gap with the growth ratio seen just before it until it passes that cut-off | share of hits and non-hits that overlap another marked call |

R3 conditions on the outcome and is descriptive.

### Unit of evidence

Per date: O − E. Primary: exact two-sided sign-flip test over dates with O ≠ E, 100,000 random flips above 20 dates, seed 20261223. Also: number of dates up, tied and down, a date bootstrap (10,000) of pooled O − E and the equal-date mean, and the loss of the largest date. Sensitivity: one case per local caller and recording.

**Supported by dates** if at least 6 dates are informative, the sign-flip p is below .05 and O − E stays above zero without its largest date. **Carried by calls only** if the pooled result is positive but this fails.

### W04 and the choice of its cut-offs

The rule was chosen on the same data. Grid: opening minimum 180, 200, 220, 250, 300 ms × gap 3 below 130, 160, 200 ms × ratio 0.25, 0.30, 1/3, 0.40, 0.50 × outcome at least 6, 7, 8, 9 clicks (300 rules). Score: date-stratified standardized excess of sharp hits (Mantel–Haenszel z). Shuffle whole gap-tails (n) among calls within date, 2,000 times, and compare the published rule and the best of the grid with the largest score over the grid. This corrects for the grid I wrote down, not for every idea that was tried.

## Part B

### Unit

One **log row** of the Contributions table. Several rows can share a PR, so every total is also given per PR (positive if any row is positive).

### Extraction

`extract.py` reads LOG.md, theories/ and discoveries/ only. For every row: date, id, owner, PR, linked page and its folder, source IDs, every p-value or null tail, every 95% interval with whether it excludes zero, and a verdict from rules on the text.

| Verdict | Meaning |
| --- | --- |
| POS | the row's main scored prediction is stated as held, supported, transferred, passed or found |
| NEG | stated as failed, retired, worse than or no better than its comparison |
| OPEN | inconclusive, below its own floor, abstained, mixed |
| NONE | no new test: recount, correction, tool, proposal, credit, coverage search |

[T-955](../selection-audit.md) stopped because NEG and OPEN cannot be told apart reliably. So the **primary contrast is POS against the rest**, and NEG/OPEN is reported with its own error.

**Order of work.** Write the rules while looking at a tuning sample of 60 rows (seed 1). Freeze and commit them. Draw a fresh check sample of 100 rows (seed 2, no overlap) and label it from the row and its page **before** seeing the program's labels. Labels come from an AI agent, once. If POS-against-rest disagrees on more than 10% of the check sample, the program's totals are not used and all rates come from the check sample alone, with intervals. In addition read every row the program calls POS.

### How many would chance give?

No row has to state a level, so there is no single answer. I give a range: (a) 5% of tests; (b) 2.5%, for a two-sided 95% interval in the predicted direction; (c) 5% of the tests replaced by the false-alarm rates measured by the null bench (median and extremes of its table); (d) from the p-values themselves, the share expected below .05 given the density above .5 (Storey). Reading: P ≥ 2E under (a) *and* above (c) at its median: more than chance is needed. P between 0.5E and 2E: chance suffices for the count. P ≤ 0.5E: positives are rarer than a 5% level would give, so the bars are strict or the tests rarely resolve. The count cannot say which finding is real.

### p-values

One p per PR: the first in the row's evidence cell, otherwise the first in the page's text before its second heading. Bins 0–.05, …, .95–1 and .00–.01 … .04–.05 against .05–.06. Report the share below .05, a test for a pile just below .05 (.04–.05 against .05–.06) and the same for all extracted p-values. One-sided p-values for a wrong-direction effect pile up near 1. That is not an error, and it biases (d) upward for nulls.

### Reuse of dates

Groups of recordings: the seven S01 development dates; the six later dates scored by F04 (tags 091, 097, 100, 115, 133, 134); sw103a on 2016-04-12; 20 and 23 May 2018; the birth on 8 July 2023; S02; and the others by source ID. S01, S06 and S19A views of one date are one encounter. Order by PR number (the clone is shallow, so commit times are not available). For each group: the number of PRs that scored it. Then, among pages that touch one of the already scored groups (later dates, sw103a, May, birth), whether they (i) say the date was used before, (ii) use words such as held-out, unseen, untouched, fresh, new date or independent for it, (iii) both, (iv) neither. "Held out" in the sense of leave-one-date-out is not a claim of new data and is separated by reading. Read every page in class (ii).

**A fair reading.** Reuse that is labelled is not an error. Only an unlabelled claim of unseen data on a date scored earlier counts, and only for the wording.

## What would change my mind

W01: if R1 already gives E ≈ O in both oceans, the forecast is counting. If dates carry O − E in both, the claim stands as worded. W04: if same-caller peers remove the excess, it is a caller or repertoire marker. Part B: if POS far exceeds every version of E and spreads over independent recordings, multiplicity is not the project's problem.

No whale recording is newly opened. No individual contributor is ranked.

## Notes added after outcomes were seen (2026-12-23)

- **Year of a tag.** This plan reads `REC` as holding a year. It does not. The tag gives the day of the year only, so `readers.py` carries the year of each tag, taken from the date list in `experiments/README.md`.
- **May 2018 in W04.** The page does not say which sheets were left out. All sheets gave 7/16. Dropping calls with a blank `Focal` gives the published 7/11 and 3/47. [#1449](../from-words/README.md) had reported this before us. Both versions are given.
- **Added comparisons.** Merging Pacific dates less than four days apart, and ranking by gap three alone, were added after the first run. They are labelled as such.
- **Extra labels.** The frozen rules passed the check but found only 6 of 11 held rows. I then labelled 100 more rows outside `theories/failed/` (seed 3) to estimate how many were missed.
- **p-values.** The reader was repaired after the check sample. Both versions are in the code, and the result page says what changed.
- **Reuse wording.** The plan gave no exact word rules. The first version matched almost every page and was replaced once.
