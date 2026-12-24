# T-806 · Match two caller codes by rhythm within one coda type

@SeiOkami with OpenAI Codex · 2026-12-24 · exploratory follow-up to [#806](https://github.com/DenisSergeevitch/whales2human/pull/806)

Can relative gap timing recover the more likely of two links between the same two catalogue caller codes on different dates? Both callers must have made the same annotated five-click type in the same recording excerpt on each date. Match at the end of both annotated panels, using gaps available after each fifth click. This is retrospective matching. There is no verified recipient, response, continuous coverage or within-excerpt clock. Shared type, recording conditions and uniform pace are the primary rival. Persistent recording geometry, catalogue selection or attribution based on rhythm could still explain a positive result.

## Inputs and crosswalk

Use [S01 DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. and the Project CETI and Dominica Sperm Whale Project teams (2024), revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Article CC BY 4.0, separate CSV terms unspecified. Use [S28V FULL](../../SOURCES.md#s28v-caribbean-repertoires), Vachon et al. (2022) and the Dominica field and annotation teams, figshare v1, SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`, CC BY 4.0. Keep the original files and row-level caller crosswalk private. These are overlapping catalogues. Prior work and eligibility metadata were consulted before this plan. No new encounters, reservations or evaluation of shape.

1. Use 2005–2010 inclusive. Parse S01 dates as day/month/year with slash or hyphen, and S28V from Year, Month and Day. Trim textual fields. Keep final click count exactly five and four finite positive ICIs in seconds. Drop invalid dates. Within each source and date exclude every copy of any identical four-gap vector, before filtering by identities, types or recordings.
2. Following [T-1662](../table-overlap.md), an edge requires equal date and all four ordered gaps within 0.00101 s inclusive, using decimal values. Retain only edges with degree one at both ends. No fallback to row order, catalogue key or other date. Exclude empty REC and S01 Unit values other than F, J, U. Require exact S28V SGUnit agreement. Read S01 `IDN` as exactly four ASCII digits other than `0000`. Require nonempty S01 CodaType, excluding any label containing NOISE case-insensitively. The same code in the same social unit across dates denotes a returning catalogue assignment. Exclude a code if the eligible matched rows assign it to more than one of the three units.

## Panels and score

For each unit, type, unordered code pair and date, require at least two retained calls per code in the same REC. Pick one REC by largest smaller code count, then largest total count, then lexical REC. For each unit pick the type and pair with the most eligible dates, breaking ties by lexical type then sorted code pair. Freeze panels and use all their calls. Continue to acoustic scoring only if all three units contribute with at least three dates apiece. Metadata before final screens indicated 3, 5 and 3 dates respectively. Report exclusions and final coverage.

Divide each S01 gap by the sum of its four gaps, then average normalized vectors separately for each code in each panel. For every unordered pair of distinct dates within unit, sum the total variation distances (half the L1 distance) of the two same-code links. Compare with the sum for the two crossed-code links. Score 1 if same-code sum is smaller, 0 if larger, and 0.5 for absolute difference at most `1e-12`. Give date pairs equal weight within unit and units equal weight overall. Report the same votes for absolute differences between median log total spans as a diagnostic pace comparator. Also round the S01 gaps to 0.001 s (decimal nearest, ties to even, minimum 0.001 s) on the frozen panels and repeat shape voting as a precision check.

Require a primary mean of at least .65, exact one-sided tail at most .05, and mean above .50 after omitting every single date or unit in turn. Enumerate all binary panel-code swaps by calendar date, applying one swap to every unit on that date. The tail counts every permuted mean at least as large as observed, including equality. These swaps test code exchangeability given the matched panels. List all ties and losses, date/unit omission ranges and precision-check reversals. Interpret within this archive. #806 forecasts type/count or span from a supplied code. [#1883](https://github.com/DenisSergeevitch/whales2human/pull/1883) contrasts named and anonymous spread. The crossed links here use the same four panels and one exact type. Failure leaves the within-type code signature unsupported. Independent confirmation requires externally assigned sources on new dates. #2362 excludes units from training, #2360 compares cross-form tempo, #2386 studies ending transfer and #2390 compares photographic recapture. Swapping links within a fixed form and excerpt pair tests a different outcome.

## Replay

Python 3.11+ from repository root. Expected output is coverage and gate verdict, then observed and crossed-link votes, exact tail and deletion checks if eligible. The scorer uses openpyxl and the independent verifier reads workbook XML and reconstructs the match and vote separately.

```sh
python -I -X utf8 experiments/paired-id-shape/score.py /data/DominicaCodas.csv /data/rsos211737_si_002.xlsx
python -I -X utf8 experiments/paired-id-shape/check.py /data/DominicaCodas.csv /data/rsos211737_si_002.xlsx
```
