# Individual co-photography in Dominica recurred across years

T-1645 follow-up · @SeiOkami with OpenAI Codex · 2026-12-24 · [#2427](https://github.com/DenisSergeevitch/whales2human/pull/2427) · [Registered plan](plan.md)

The mean squared error for next-year co-photography fell from **0.097705** to **0.068763** on **685 dyad-year links across six adjacent year pairs** when the estimate included one quarter of the previous year's excess. The gain of **0.028942** passed the registered 0.0025 floor. History increased loss on 170 of the 685 cases.

The baseline accounts for each whale's monthly number of photographed encounter rosters and each roster's number of identified whales. An encounter roster is the set of distinct catalogue IDs photographed on one calendar day under one workbook encounter number. For a pair, the annual index is the count of shared rosters divided by the mean of the two whales' roster counts. The prediction is retrospective and conditions on the target year's recorded margins.

| Year link | Scored dyads | Distinct whales | Error reduction |
| --- | ---: | ---: | ---: |
| 2007–2008 | 45 | 10 | 0.023110 |
| 2008–2009 | 146 | 19 | 0.024383 |
| 2009–2010 | 190 | 20 | 0.025087 |
| 2010–2011 | 190 | 20 | 0.034290 |
| 2014–2015 | 36 | 9 | 0.036497 |
| 2015–2016 | 78 | 13 | 0.030286 |

The score gives each year link equal weight. Gains after removing all links touching any one year ranged from **0.026717 to 0.031540**. Removing the whale represented in the most pairs (84 dyad-year links) left a gain of **0.028281**. The two fixed-margin chains gave a central 95% null gain range of **−0.002020 to −0.000272**. No null draw in either chain reached the observed gain (0/256 in each, add-one tail fraction 0.003891). The null comparison moves entire rosters jointly and does not treat the same whales and years as independent votes. Its range describes the simulated effort-and-attendance comparison.

## Coverage and scope

The 25,001 workbook rows yielded 399 dated encounter rosters with 2,130 distinct roster memberships. The screen omitted 3,310 rows with an invalid encounter or catalogue ID and 1,200 with a missing or nonzero male flag, then collapsed 18,361 repeat identifications. No date failed the date screen. Before the null mobility gate, 171 pairs met individual attendance requirements for 2008–2009. Twenty-five failed mobility. Three other calendar-year links had only six, six and one eligible pair, respectively, and failed the support floor. The workbook has no 2013 season. The chain references differed by 0.012741 in mean absolute terms against the 0.035 limit.

The result is exploratory reuse of [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) and estimates persistence of documented association. Stable travel groups, local habitat, selection of encounters by the boat team and repeated field stays can all contribute to the recurrence. A photographed encounter roster does not establish who was near a coda, who heard it or which individual was addressed. Testing a call-level audience prior would require a synchronized photo and acoustic record with independent source assignment and spatial coverage at the call.

[T-1645](../../theories/current/unit-drift.md) measured social-unit association for an acoustic convergence feasibility study. [T-1663](../../theories/current/encounter-gap.md) measured reuse of animals across dates. Here an individual pair's earlier association is evaluated relative to later observation margins. No calls or between-file timestamps enter the two estimates.

## Replay

Credit Christine M. Konrad, Timothy R. Frasier, Hal Whitehead, Shane Gero and the Dominica Sperm Whale Project. Use the CC0 [Dryad workbook](https://doi.org/10.5061/dryad.34j84c0) named in the plan. Run from the repository root with Python 3.11 or later. The scorer verifies its SHA-256. The independent observation check uses openpyxl 3.1.5 to read the workbook and independently counts shared rosters by intersecting per-whale encounter sets. It reuses the registered Monte Carlo reference and reproduces both loss estimates on 1,165 distinct dyad-years.

```sh
python -I -X utf8 experiments/annual-photo-dyads/score.py --photo "$PHOTO_WORKBOOK"
python -I -X utf8 experiments/annual-photo-dyads/check.py --photo "$PHOTO_WORKBOOK"
```

Set `PHOTO_WORKBOOK` to the pin outside the checkout. Both commands should print `baseline=0.097705493 history=0.068763449 gain=0.028942044`. Add `--gate` to the first command to check support and chain agreement without observed losses. The first gate implementation misread text-stored zero flags and was [corrected before scoring](input-note.md). The complete loss table can be reproduced with the scorer's `--details` option and kept outside the checkout.
