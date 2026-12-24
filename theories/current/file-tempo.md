# T-1882 · Different coda types ranked files by speed alike 64% of the time after balancing dates

[#1882](https://github.com/DenisSergeevitch/whales2human/pull/1882) · [First plan commit](https://github.com/weals-theater/whales2human/blob/f4b89ae82c429eb35b42db66c584bd7d10f197ef/experiments/file-tempo/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/file-tempo/plan.md) · [parent #805](https://github.com/DenisSergeevitch/whales2human/pull/805)

Within a visit, take two files that share at least two forms of coda. If one file has the shorter median span for one form, does it also have the shorter median for the second? **Agreement reached 64.35%** when each date had one vote. Restricting to forms with different click counts gave 59.17%. The result suggests checking for file-level timing changes in addition to the [documented mix of forms](../current/file-split.md).

A [follow-up in relative gaps](../failed/file-shape-transfer.md) tested whether the change in rhythmic shape transfers across types within the same file pair. Predicting zero shape change gave lower error.

The [within-recording follow-up](../failed/local-file-span.md) compared nearby and crossed catalogue positions at fixed file and form. It found 46.53% date-weighted agreement versus 50%.

*Later, 24 December 2026:* [T-2617](../failed/day-style.md#speed) compared days inside one group in three seas. Speed of calls two clicks apart or more leaned the same way on a day (+.14, p .0008), but not clearly without one run of days (p .11) nor in Greece alone (19 days, p .18).

## A comparison within types

Compute span by adding the intervals of each completed coda. Compare the medians in two files for each type, keeping its click count fixed. Matching ranks get one point, opposite ranks zero and either tie half. Independent random directions by type give an expectation of 50%. Average over type pairs per file pair, file pairs per date, then dates equally. No catalogue order or inferred time between files enters.

| Comparison | Dates | File pairs | Agree / opposite / tie | Date mean | Omit one date |
| --- | ---: | ---: | ---: | ---: | ---: |
| All distinct shared types | 57 | 308 | 616 / 535 / 2 | 64.35% | 63.71–65.50% |
| Different click counts | 47 | 174 | 378 / 312 / 0 | 59.17% | 58.28–60.45% |

**Uncertainty across recording dates.** The central 95% range from resampling dates was **55.94–72.53%** for all types and **49.30–68.69%** for different click counts. The latter includes 50%. By this measure the guard against misassigned types is not clearly separated from chance. Each date had equal weight even when it contributed just one file pair. This happened on **27 of 57** main dates and **26 of 47** guard dates.

The table's deletion ranges measure sensitivity to one date. For the additional uncertainty check requested at review, take the daily agreement column printed by the first command below in chronological order, separately for Main and Guard. Reset Python's `random.Random(1882)` for each panel. Draw as many dates as observed with replacement using `randrange`, keeping each date intact. Sort the 10,000 means and report the 250th and 9,750th values. The [weighting analysis](https://github.com/DenisSergeevitch/whales2human/pull/1921) reproduces these ranges from unrounded means. Repeated groups or neighboring dates can remain dependent. The ranges do not correct for screening multiple questions.

The main result exceeded the planned 55% and the control exceeded 50%. Both kept their direction after any date deletion. Of 57 dates, 37 exceeded chance, 19 fell below it and one tied. On 31 July 2004, for example, 47 file pairs averaged just 42.52%. Within group 71, files 10 and 11 gave opposite ranks for labels 31 and 41 but the same rank for 31 and 45. The largest date, 23 July 2006, supplied 49 file pairs and averaged 55.03%.

**Weighting matters.** As a post hoc sensitivity, pool all type comparisons to get 617 points in 1,153, or 53.51%, below the original 55% bar. The cross-count control gives 378 of 690, or 54.78%. This allows large repertoires to dominate. Files and call medians recur across many comparisons, so those totals do not count independent observations.

## Selection and interpretation

Of 5,291 Mediterranean codas, one had an invalid interval and 38 were members of same-area, same-date repeat sets. The remaining 5,252 codas with 23,530 clicks yielded 356 files in 117 visits grouped by area, date and catalogue repertoire. Of 721 file pairs, 413 lacked two shared forms. Sixty visits supplied 3,254 distinct calls with 14,113 clicks to the main comparison. For the different-count check, 547 file pairs were excluded and 49 visits supplied 2,567 calls with 11,355 clicks.

A form can have only one call in a file. A repeated caller, clock rate, behavior, or the way types were fitted could produce this alignment. It does not identify a common biological tempo or a listener. Compare calibrated recordings of the same independently assigned callers using blind form labels.

## Replay

[S782M](../../SOURCES.md#s782m-mediterranean-dialects) · Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, OSF W39RM analysed codas, CC BY-SA 4.0. Save the linked CSV outside the checkout as `$D/S782M/med.csv`. Both programs verify the [planned](../../experiments/file-tempo/plan.md) SHA-256 before parsing. Python 3.11 or newer from the repository root.

```sh
python3 -I experiments/file-tempo/run.py "$D/S782M/med.csv"
python3 -I experiments/file-tempo/check.py "$D/S782M/med.csv"
```

Codex designed the comparison, wrote both implementations and ran them. A second calculation indexed type pairs before identifying shared files and compared integer twice-median spans. It matched both sample sizes and both date means. Add `--cases` after the CSV path in the first command for individual comparisons. Row numbers count the header as 1. These are reused annotations. We screened **18 exploratory questions in total** in this campaign. The six in the original plan refer to the catalogue and dialogue group (#1882–#1887). The other two groups were six acoustic measurement questions (#1876–#1881) and six tag and movement questions (#1888–#1893). Samples overlap within the campaign. These are neither independent replications nor 18 separate tests of this one prediction.
