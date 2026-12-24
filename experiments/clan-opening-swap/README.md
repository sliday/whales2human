# Two same-length coda swaps can reverse an apparent Pacific area difference

T-1125 · @SeiOkami with OpenAI Codex · 24 December 2026 · [#2490](https://github.com/DenisSergeevitch/whales2human/pull/2490)

[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/10f62d2eb2b33c95a09e11a6e4eee711dde0bbe2/experiments/clan-opening-swap/plan.md) · [Original opening-rhythm result](../clan-openings/README.md) · [Source and credit](../../SOURCES.md#s02-pacific-codas)

Adding opening rhythm raised seven-area balanced catalogue accuracy from **67.74% to 81.43%** on the original panels. **Three of eleven area differences of at least ten percentage points could tie or reverse with two same-length substitutions on separate dates.** Ecuador initially led Tonga in gain by 12.50 points. Replacing one coda in each of two Tonga panels corrected two rhythm-model errors, kept the count-only decisions fixed and gave Tonga a 7.50-point lead. Across all seven areas, the worst-case gain remained **+9.88 points** with up to three same-length substitutions.

## Exact bounds on the original panels

[Follow-up #1504](https://github.com/DenisSergeevitch/whales2human/pull/1504) used matched earlier outside-area donors to classify the listed clan from ten complete codas. We kept the original donor fits, target cases and weights. Every substitution removes one selected call and adds one unselected eligible call of the same click count from the same date–repertoire group. Every clan comparison that uses the panel receives the change. Each edited date contributes at most one swap. For a given contrast, individual date effects add because the fits and weights are fixed. Taking the most adverse or favorable date effects gives exact bounds at each budget.

All figures are percentage points of opening-rhythm gain over count-only accuracy. Entries with MNP and PER summarize two distinct contrasts with identical count-preserving bounds. The primary rule covers all eleven unedited differences of at least ten points.

| Higher area → lower area | Unedited difference | Minimum, one swap | Minimum, two swaps | Minimum, three swaps | Maximum, three swaps |
| --- | ---: | ---: | ---: | ---: | ---: |
| CHL_N → MNP or PER | 20.83 | 16.67 | 16.67 | 16.67 | 25.00 |
| ECU → MNP or PER | 25.00 | 25.00 | 25.00 | 25.00 | 25.00 |
| ECU → TON | 12.50 | 2.50 | −7.50 | −7.50 | 22.50 |
| GAL → MNP or PER | 15.28 | 2.78 | 0.00 | −2.78 | 15.28 |
| PNG → MNP or PER | 22.22 | 22.22 | 22.22 | 22.22 | 22.22 |
| TON → MNP or PER | 12.50 | 2.50 | 2.50 | 2.50 | 32.50 |

The two GAL contrasts use the same witness. Two edits on separate GAL dates make two rhythm decisions incorrect while both count decisions stay incorrect. The contrasts tie at two edits and reverse at three. The other eight contrasts remain positive through three edits. Both models started at 100% in MNP and PER, which each have one scored season and only two and three panels, respectively. An area’s gain depends in part on how much room the count model leaves for improvement.

| Swap rule | Unedited pooled gain | Range with one swap | Range with two swaps | Range with three swaps |
| --- | ---: | ---: | ---: | ---: |
| Same click count | 13.69 | 11.90 to 15.12 | 10.48 to 16.55 | 9.88 to 17.14 |
| Any eligible click count | 13.69 | 10.12 to 20.83 | 6.55 to 24.40 | 3.69 to 27.98 |

Unrestricted substitutions recompute both models. One unrestricted swap suffices to tie or reverse every material contrast separately. Each table endpoint optimizes its own objective. After dropping any one area, the worst-case pooled gain with up to three same-length swaps ranges from +7.36 to +11.53 points. Across the wider swaps, the omission minima range from +0.60 to +6.39 points. These bounds are conditional on the observed pool and the edit budget. They give no sampling probability. The [10,000 random redraws](https://github.com/DenisSergeevitch/whales2human/pull/1504#issuecomment-8013489432) answer a frequency question under a different sampling rule.

## Coverage and verification

Use the pinned [Pacific S02 v2 catalogue](../../SOURCES.md#s02-pacific-codas) from Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and the Pacific survey and archive teams. Both commands check the SHA-256 against the frozen plan before reading. The repository source ledger identifies unclear separate redistribution terms. This analysis uses the same spent S02 recordings as #1504 and distributes no source rows.

From 24,237 rows, the date screen excludes 37, the length and gap screen excludes a further 8,217 and the near-copy check excludes 106. Of 256 date–repertoire groups, 196 have a consistent clan label and 60 lack one. Of 56 candidate area-year clan pairs, 36 lack matched donor support and two additional pairs lack target support. The 77 eligible group–pair cases span 49 distinct panels on 49 dates, 18 pairs, nine area-years and seven areas. The baseline count and rhythm models missed 31 and 18 cases, respectively, with no ties. The main run evaluates 39,126 same-length and 58,570 unrestricted substitutions across the 49 panels.

The secondary implementation shares the pinned reader, independently reconstructs the paired libraries using probability products and recursive averages, checks exact bounds by enumerating combinations of dates and replays the witnesses. It agrees on 77 decisions, both substitution denominators, 19 objectives and 205 distinct bound witnesses. The frozen rules were used throughout. The optional detailed output logs each original miss and the case flips behind each extremizing witness. Keep that output outside Git.

~~~
python -I -X utf8 experiments/clan-opening-swap/score.py PATH_TO_S02
python -I -X utf8 experiments/clan-opening-swap/check.py PATH_TO_S02
~~~

Use Python 3.10 or newer. Tested with Python 3.11.9 and the standard library. The scorer prints the verdict “fragile,” gives the three minimum budgets as two and reports exact fractions. Add the --details flag only for local witness inspection. No manual selection is required.

This is a sensitivity analysis of repertoire-derived catalogue labels. A new test of geographic differences needs independent clan assignments, comparable recording protocols and enough separate survey seasons per area.
