# Joining consecutive unsupported ADEON alerts

Owner @SeiOkami, analysis by OpenAI Codex. A worksheet sampling follow-up to [T-1152](https://github.com/DenisSergeevitch/whales2human/pull/1152). All inputs are exploratory.

## Question

Does joining adjacent automated sperm-whale flags that lack validation remove at least five more review candidates per 100 unsupported flags than expected from their local frequency? T-1152 used worksheet flags to sample recordings for a listener test. This audit asks how many separate review candidates those flags generate under a fixed grouping rule. [#2008](https://github.com/DenisSergeevitch/whales2human/pull/2008) compared disagreement by light, and [#2039](https://github.com/DenisSergeevitch/whales2human/pull/2039) compared same-hour errors across species. They used these worksheets. The deciding observation here is excess adjacent sperm-whale alert pairs after fixing the unsupported count and eligible clock positions in each six-hour cell.

## Inputs and eligibility

Use only Martin and Miksis-Olds' [ADEON Hourly Presence Worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0), accompanying Kowarski et al. ([paper](https://doi.org/10.1111/mms.12962)). Check `ADEON3_2018-11_BLE.csv`, `ADEON3_2018-11_SAV.csv`, `ADEON4_2019-10_BLE.csv` and `ADEON4_2019-10_SAV.csv` against the four CSV hashes in [the pinned manifest](../adeon-listener.sha256). The sample is BLE3, SAV3, BLE4 and SAV4 (AMAR384, 509, 705 and 679). Input inspection before the plan covered hashes, binary availability, clock and row counts (9,021, 8,447, 9,660 and 9,618). Previous work has used these worksheets and overlapping audio. There is no training, holdout or independent replication.

Read CSV as UTF-8 with optional BOM, use exact fields `Time(UTC)` and `ValidatedSpermWhale` and the unique header starting `AutomatedSpermWhale(`. Abort on hash, header, invalid clock or duplicate clock errors. Use the given `YYYY-MM-DD HH:MM` UTC clocks without rounding. Exclude a central hour unless its automatic entry is exactly `0` or `1` and the validated entry is exactly `0` at the center and both exact neighboring hours of the same file. Missing or nonzero neighbors disqualify the center. Define cells by file, UTC date and integer UTC hour divided by six and rounded down. Only eligible centers exactly one hour apart in the same cell form edges, so no edge crosses a gap, midnight, cell or recorder boundary. An alert is an eligible center with automatic entry `1`. This retrospective audit is available after validation of the hour following the later edge endpoint.

## Score and decision

Within every cell replace consecutive alerts with one review candidate per run. Each edge linking two alerts therefore removes one candidate. For a cell with n eligible positions, m alerts and e eligible edges, the rival scatters the m alerts uniformly without replacement over those same positions. Its exact expected removals are e times m(m−1)/[n(n−1)] when n is at least two, and zero otherwise. Preserve each cell's validation mask, file, date, time band and alert count. For each deployment divide observed and expected removals by all eligible alerts, including singletons, and multiply by 100. Average deployment rates equally across deployments with at least one alert. Report zero-alert deployments as undefined and exclude them from both means. Report the pooled counts, all deployment rates and observed minus expected.

Require at least 100 eligible alerts and 40 informative cells across at least eight calendar blocks and at least two deployments. An informative cell has at least one edge and 2 ≤ m < n. Blocks are consecutive 28-day UTC intervals anchored at 2018-11-05 00:00. Resample all blocks with worksheet rows jointly across deployments, drawing the original block count with replacement via Python `random.Random(23636)`. Keep the first 2,000 draws with a positive denominator in every originally defined deployment, with an attempt cap of 2,200. Use sorted differences at one-based ranks 50 and 1,950 as the descriptive 95% interval. Delete each defined deployment and each calendar block in turn, reporting all effects. Also repeat the tally requiring validated zeroes through both second-neighbor hours. This checks proximity to validated presence without changing the primary rule.

Support a practical excess if support floors and bootstrap succeed, the point difference is at least five per 100, the interval lower bound is positive, and all defined deletion differences are positive. If the support and bootstrap pass and the upper bound is below five, rule out an excess of that size under this comparison. Otherwise report uncertainty. Correlated review effort, missing acoustic coverage, local interference and missed whale presence can produce positive runs. Worksheet zeroes cannot establish silence, and runs establish neither encounters nor identities or hearing.

## Replay

`python -I -X utf8 experiments/adeon-alert-runs/run.py --inputs <directory>`

`python -I -X utf8 experiments/adeon-alert-runs/check.py --inputs <directory>`

Use only standard-library Python. Independently reconstruct eligible edges, runs and null expectations. Report aggregate exclusions, support, deployment and block differences, and keep the complete row-level decision and mismatch ledger local.
