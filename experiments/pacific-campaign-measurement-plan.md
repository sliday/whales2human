# S02 campaign-linked duration and precision audit

2026-12-23 · Slot 94 · plan frozen before reading duration or interval outcomes

## Question and closest work

Does the Pacific S02 catalogue show location-year-linked differences in duration reconstruction or timestamp-grid fingerprints after matching coda structure? The rival is ordinary between-date call variation. This is a catalogue quality audit; it does not predict a whale's behavior or establish biological replication. The closest results are [T-975/#975](../theories/current/round-order.md), where rounding changed order statistics but could not recover the native clock; [T-1221/#1221](../theories/failed/coda-1221.md), which tested interval compression for label recovery; and [T-1427/#1427](../theories/current/weber.md) plus [T-1843/#1843](../theories/failed/weber-all-clans.md), which leave marking error unknown. We reuse all S02 dates and calls; no new recordings or groups. The distinction is a campaign-proxy measurement fingerprint within matched clan, type, and click-count cells, not order or shape prediction.

## Input and fixed sample

Use only Hersh et al., S02 Pacific table v2, expected SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. The input is read-only and remains outside the public tree. Row unit is one catalogue coda. Do not deduplicate or parse `coda_number` numerically. Define the campaign proxy as `(loc, year)`; keep every date intact. Exclude rows with blank or literal `#N/A` in any of `clan_name`, `coda_type`, `date`, `loc`, `year`, or `nclicks`, and keep only `3 <= nclicks <= 10`. Do not impute aliases. A matched cell is `(clan_name, coda_type, nclicks)` represented in at least two location-year blocks, with at least two distinct dates in each represented block. Before viewing outcomes, this metadata rule yields 177 cells, 26 blocks, and 574 cell-blocks. The source ledger documents 682 `#N/A` clan aliases and 808 `#N/A` coda types; those rows are excluded from matched analysis and counted in the audit output.

## Frozen measurements and comparison

Parse numeric tokens as exact decimal strings. For each eligible coda with finite positive `duration` and all `ICI1..ICI(nclicks-1)` present and finite, calculate signed reconstruction residual `duration - sum(ICI1..ICI(nclicks-1))` in seconds, its absolute value, and an exact-zero indicator. Missing or invalid required numeric tokens exclude that coda from reconstruction, but not from precision summaries when its individual ICI token is valid and positive; print exclusion counts. For each valid positive ICI, record whether it is an exact multiple of `0.001`, `0.0001`, or `0.00001` seconds (1 ms, 0.1 ms, 0.01 ms). Do not round before testing grid membership.

For each metric, average calls within date and then dates equally within each cell-block. Compare absolute between-block differences with within-block date-to-date absolute differences, first within each matched cell and then equally over cells. Report the median difference, median ratio where denominator is nonzero, cell count with between-block difference larger/equal/smaller, and every block's date count. Also print per-block reconstruction exact-zero rate and grid shares. This is descriptive: no p-value, causal claim, or post-hoc cutoff. A campaign-linked catalogue fingerprint is supported as a measurement rival only when block differences exceed date-to-date variation in the matched-cell summaries; otherwise retire this specific rival. Either result says nothing about the native sample clock or true whale-call timing. Date jackknife ranges and leave-one-location-out summaries are sensitivity descriptions.

## Feasibility, limits, replay

Schema-only inspection found 24,237 rows and 31 fields; after the frozen metadata exclusions 22,829 rows qualify, across 196 dates and 42 blocks. The exact matched rule above is feasible. All are already examined S02 observations and exploratory. A positive result requires independently re-marked source audio across campaigns to identify the measurement process. S02's source ledger notes a duration correction and no separate dataset license apparent; publish only code and aggregate results, no source rows.

After approval to score, implement a small standard-library script and independent Decimal recount. Replay command from the repo root: `python3 -I experiments/pacific_campaign_measurement.py --input "$D/S02/pacific_coda_data.csv"`. Verify the pinned SHA before any calculation; no downloads or manual choices.

2026-12-23 · Scored after Draft PR [#2077](https://github.com/DenisSergeevitch/whales2human/pull/2077) was confirmed. No thresholds, cells, or exclusions changed. The exact-sum audit was possible because the `duration` field and all required ICI fields were finite for all 22,829 metadata-eligible rows. Location-year grid rates differed strongly; this identifies only a catalogue precision fingerprint, not the audio clock or its cause.
