# T-754 follow-up · Do two pauses divide codas into balanced groups?

2026-12-23 · @SeiOkami with OpenAI Codex · exploratory

In Pacific and Mediterranean codas, do the two longest interior gaps divide marked clicks into three comparably sized groups? Under the rival, their separate preferred positions follow the local mix of repertoires, annotation practices or recordings. Once those positions are preserved within the same local type, the combination in a real call is no closer to three equal groups than a crossover between calls. Measure within-coda mark order at the last annotated click. This is a retrospective test ending with the same coda. Caller identity is unknown and there is no recipient outcome.

## Inputs and eligibility

Use Taylor A. Hersh and Pacific field and archive teams' 2022 [S02 v2](../../SOURCES.md#s02-pacific-codas), SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, and Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis, Rendell and the Balearic and Hellenic survey teams' 2026 [S782M](../../SOURCES.md#s782m-mediterranean-dialects), SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. S02 has no apparent separate data license. S782M is CC BY-SA 4.0. Publish scripts and aggregate results only. Both catalogues are spent, with no fit, new dates or reserved split. Prior outcomes below were known. Before this plan only metadata and cell-count ceilings were inspected for this test.

Parse UTF-8 CSV, allowing a BOM, in source row order. Keep integer click counts n = 6–9. Require a valid S02 YYYY-MM-DD date consistent with integer year, or a valid S782M date from integer year, month and day. Cells are (date, loc, grpvar, clan_name, coda_type, nclicks) in S02 and (date, loc, grpvar, file, codatype, nclicks) in S782M. Trim field edges and reject any missing cell field (case-insensitive empty, NA, NaN, #N/A, None or Null). Use only ICI1 through ICI(n−1), parsed as exact decimal seconds, each finite and at least 0.015 s. Never use the published duration, coda numbers or position within a file.

Among eligible rows of the same date, loc and count, skip later rows within 0.002 s inclusive at every gap from any earlier retained row. Compare before ranking, regardless of type and file. This can remove true repeats and leave duplicate views. Date is the uncertainty group across all files or proxies. S02 has no verified file ID, so date × location × group is a proxy. Even different dates may share units, devices and survey conditions.

## Cross two ranked positions within a cell

Gap j lies between clicks j and j+1. In each retained row rank only gaps j = 2 through n−2 by duration. Keep a unique longest and unique second longest. Ties below second place do not affect eligibility. In a cell, compare every unordered pair of rows with respective ranked positions (a,b) and (c,d). Real pairs use (a,b) and (c,d). Crossed pairs use (a,d) and (c,b). Drop pairs when a=d or c=b because a crossed break would collide. Drop pairs with a=c or b=d because the two score totals would be identical by construction. In the remaining comparisons retain equal scores as zero differences. No minimum prominence is applied.

For positions p<q, the three groups have p, q−p and n−q clicks. Their imbalance is the sum of squared deviations from n/3. Compute each real or crossed pair's average imbalance over its two codas. The score is crossed minus real, in squared clicks, on the same pairs. Positive values support balanced groups. Crossovers preserve the two rank-position margins in the same cell. Repeat with all four real and crossed gap-position separations at least two, so neither pair of gaps shares a click timestamp. Pointwise marking error can couple adjacent gap ranks. The sensitivity weakens that explanation and cannot resolve shared annotation or label construction.

## Decision and replay

Average pairs equally per cell, cells equally per date, and dates equally per basin. Report eligibility and exclusion counts, pairs, distinct codas, cells, date scores and both imbalance scores. For each basin and panel require ≥100 distinct contributing codas, ≥20 contributing cells and ≥10 dates for inference. Resample date scores as intact units with replacement, sorted by date, with Python random.Random(754) reset for each basin and panel, 10,000 draws of the original date count. Report the 250th and 9,750th sorted means (counting from one). Report deletion ranges over dates and years and the result without the date contributing the most pairs, ties earliest. Comparisons reuse codas and dates may remain dependent.

The shared direction passes in a panel if both basins meet support, both lower limits exceed zero and all one-year omissions remain positive. Retire the shared positive prediction if either supported basin has upper limit at or below zero. Otherwise call that panel inconclusive. Claim robustness to shared click marks only if the sensitivity also passes.

[T-754](../../theories/failed/triplet.md) fixed the separators at three clicks in from both edges in longer calls. Here the two strongest breaks can occur anywhere inside the call, with exact control for each rank's positions. [T-1762](../../theories/current/rhythm-universals.md) reported an across-basin outline dominated by endings. Neither its terminal-gap score, [T-1709](../../theories/current/accent.md)'s clan accent nor [#2342](https://github.com/DenisSergeevitch/whales2human/pull/2342)'s rhythm–tempo distance weight tests this conditional interaction.

Planned replay and independent verification, Python 3.11+ from the repository root, using local copies of the two cited releases:

```sh
python -I -X utf8 experiments/interior-break-balance/run.py "<Pacific CSV>" "<Mediterranean CSV>"
python -I -X utf8 experiments/interior-break-balance/check.py "<Pacific CSV>" "<Mediterranean CSV>"
```
