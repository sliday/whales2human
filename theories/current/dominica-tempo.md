# T-1899 · Different coda types ranked recordings alike on 58.90% of date-balanced comparisons in Dominica

[#1899](https://github.com/DenisSergeevitch/whales2human/pull/1899) · [First plan commit](https://github.com/weals-theater/whales2human/blob/f350b94f4fa87fe06095270ef444a311fd3cb0df/experiments/dominica-tempo/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · [plan](../../experiments/dominica-tempo/plan.md) · [Mediterranean parent #1882](https://github.com/DenisSergeevitch/whales2human/pull/1882)

**The rule cleared its original thresholds on Caribbean recordings.** On 29 qualifying dates, two coda types ranked the same pair of recordings by tempo alike 58.90% of the time, against 50% under independent random directions. Restricting the comparison to forms with different numbers of clicks gave 57.48%. A large share of the dates had one recording pair. The range from resampling dates includes 50%, so the finding remains exploratory.

## What transferred

If one recording has shorter four-click calls than another, does it also have shorter eight-click calls of a shared type? Each comparison uses two recordings from one day and one recorded social unit. Compare median spans **within** each form, then see whether the same recording was faster in both. Agreement gets one point, a tie in either gets half. Average comparisons per recording pair, recording pairs per date and dates equally. File order plays no part.

| Sample | Dates | Recording pairs | Agree / opposite / tie | Equal-date mean | Omit one date |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Mediterranean parent](https://github.com/DenisSergeevitch/whales2human/pull/1882), all shared forms | 57 | 308 | 616 / 535 / 2 | 64.35% | 63.71–65.50% |
| Parent, different counts | 47 | 174 | 378 / 312 / 0 | 59.17% | 58.28–60.45% |
| Dominica, all shared forms | 29 | 130 | 244 / 210 / 4 | 58.90% | 57.43–61.01% |
| Dominica, different counts | 29 | 124 | 220 / 188 / 4 | 57.48% | 55.96–59.53% |

The plan requires at least 10 main dates and five in the different-count check, a main score of at least 55%, a different-count score above 50% and both scores above 50% after any date deletion. All four conditions held. The parent supplied the comparison rule and reference numbers. No Mediterranean rows entered the calculation.

## How much depends on sparse days?

The main comparison beat 50% on 17 dates, tied on two and fell below on ten. For different counts those numbers were 18, one and ten. Sixteen dates supplied just one recording pair each. On 7 February 2005, forms 1+3D and 8I ranked the files alike. On 31 January 2009, 1+1+3 and 9R ranked them oppositely. The two pairs on 2 June 2012 both disagreed. The next day provided 24 pairs, the most on any date, with 71.53% main agreement.

Pooling all 458 comparisons gives **53.71%** (246 points), below the 55% date-balanced target. This gives recordings sharing many forms much greater weight. Pooling the 412 different-count comparisons gives 53.88%. The same weighting sensitivity appeared in the parent.

| Planned sensitivity on Dominica | All forms | Different counts |
| --- | ---: | ---: |
| Omit each contributing unit in turn | 57.11–60.99% | 55.51–60.27% |
| Use workbook decimals without rounding | 57.83% | 56.46% |
| Exclude the numeric label 699 | 59.22% | 57.74% |

**Additional uncertainty check after scoring.** Resample 29 date means with replacement 10,000 times, seed 1882, independently restarting the same sequence for each comparison. The 250th and 9,750th sorted means give 47.25–70.87% overall and 45.29–69.76% across counts. These describe sensitivity to the observed dates. Repeated units and adjacent days may be dependent. A candidate under the frozen decision rule can still be compatible with little or no effect.

## Which recordings count

Use [S82R](../../SOURCES.md#s82r-recording-identifiers), sheet allcodas, historical keys 1–4930, including hidden rows. Group by Unit and calendar date, substitute REC for file, and use the last token of ELKI2name with nClicks for form. Sum the first nClicks−1 positive intervals after rounding to 0.1 microseconds to suppress spreadsheet precision artifacts. The catalogue keys select a subset and have no chronological meaning.

All 4,930 historical rows have full dates across 83 days in 2005–2012. Excluding 241 unclassified rows and four exact repeated vectors including the originals left 4,685 calls, 25,018 clicks and 204 recording entries in 92 unit-day groups. Of 350 recording pairs, 220 had fewer than two shared forms. The remaining 130 drew on 2,478 calls with 13,264 clicks in 99 recording entries. The different-count condition excluded six more pairs, leaving 2,402 calls with 12,884 clicks in 94 entries. No scores were assigned to the 54 dates without a qualifying pair.

These Caribbean field encounters are separate from those in the Balearic and Hellenic surveys. The historical calls overlap material used for [other questions in Dominica](../../theories/current/coda-815.md), including S01 and S28V views. We included no duplicate tables. Unlike [a comparison of social units across dates](https://github.com/DenisSergeevitch/whales2human/pull/1122), this test holds the unit and date fixed. Recording labels do not guarantee disjoint sound, the same caller, or a calibrated clock. Type assignment can depend on the intervals themselves. No listener is identified. A stronger check needs independent timing calibration, type labels fixed separately, and repeated recordings of localized callers.

## Replay

Roee Diamant, David F. Gruber, Shane Gero and Gašper Beguš (2026), Project CETI, with collection and attribution by the Dominica Sperm Whale Project. See [S82R](../../SOURCES.md#s82r-recording-identifiers) for terms and the original study. No separate workbook licence identified. Save the [pinned workbook](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx) externally as `$D/S82R/Results.xlsx`. Both programs check the SHA-256 in the plan. Run from the repository root with Python 3.11 or newer, standard library only.

```sh
python3 -I experiments/dominica-tempo/run.py "$D/S82R/Results.xlsx"
python3 -I experiments/dominica-tempo/check.py "$D/S82R/Results.xlsx"
```

The first command prints every date, exclusions, estimates and the two sensitivity reruns. Append `--cases` for the recording pairs and form comparisons. Codex planned the adaptation, wrote and ran both implementations. The second program reads the workbook with a separate SAX parser, builds pairs of forms before looking for shared recordings and works in integer ticks and rational scores. It reproduced all win, loss and tie counts, both denominators and the two date means to nine decimal places. It also prints the added resampling check.
