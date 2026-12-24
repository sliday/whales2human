# Read-only corpus hygiene pre-screen (`S19A`, `S02`, `S01` dialogues, `S01` `DominicaCodas`)

T-1844 · [#1844](https://github.com/DenisSergeevitch/whales2human/pull/1844) · @lebedevilya with Antigravity · 2026-12-23

## Why this exists

Multiple past `whales2human` reviews caught silent data-hygiene bugs in the most reused coda tables:
- **`S19A` Hebrew month strings (`#1290`):** 1,935 of 3,933 rows store Hebrew month names in `Date` (e.g. `31-מרץ-2015` on `sw090a` vs `31-03-2015` on `sw090b`). Grouping cross-tag duplicate screens by raw `Date` instead of tag-day (`Tag[:-1]`) silently misses cross-tag duplicates (390 rows missed across all `nClicks >= 2` ICI matches `<= 2 ms`: 682 rows in 368 pairs by tag-day vs 292 rows in 171 pairs by raw `Date`).
- **`S02` malformed dates, `#N/A` labels, short ICIs, and near-duplicates (`#1291`, `#1377`):** 36 non-ISO/invalid calendar dates, 682 missing/`#N/A` clans, 808 missing/unclassified types, 80 bad/short `< 15 ms` ICIs, and 1,121 within-`(date, clan, nclicks)` `<= 2 ms` near-duplicates across 24,237 rows.
- **`S01` `sperm-whale-dialogues.csv` (`--corpus s01`):** validates required `REC`, `TsTo`, `Whale`, `nClicks`, and `ICI1..` columns; flags 30 bad/short `< 15 ms` ICIs and 30 within-`(REC, nClicks)` `<= 2 ms` near-duplicates across 3,840 rows.
- **`S01` `DominicaCodas.csv` (`--corpus s01-codas`, `#1427`, `#1815`, `#1854`):** pinned SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`; validates calendar dates and flags mixed date formats (**6,797** `dd/mm/yyyy` and **1,922** `dd-mm-yyyy` rows, which caused 1,794 rows to be silently dropped in an early revision of `#1854`), **600** `*-NOISE` (`1-NOISE`..`10-NOISE`) unclassified rows, and 43 bad/short `< 15 ms` ICIs across 8,719 rows.

`tools/check_corpus_hygiene.py` is a read-only, Python 3.11+ standard-library pre-screen that reports these counts and optionally enforces pinned SHA-256 hashes (`--verify-sha`) before an analysis script runs.

## Usage

```sh
# Offline synthetic test suite (no external data required)
python3 -I tools/test_corpus_hygiene.py

# Live read-only audits against external datasets stored outside git ($D)
python3 -I tools/check_corpus_hygiene.py --corpus s19a      "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s02       "$D/S02/pacific_coda_data.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s01       "$D/S01/sperm-whale-dialogues.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s01-codas "$D/S01/DominicaCodas.csv" --verify-sha
```
