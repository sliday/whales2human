# T01: Record correspondence across S01 and S19A exports

## Frozen question and nearest work

Can the same **catalogue annotation row** be recognized in S01 `DominicaCodas.csv`, S19A `retag.csv`, and, where available, the S01 dialogue export, so that rows reused by paired-tag analyses can be counted once? This is a record-provenance audit. A catalogue key or matching timestamp does not prove one physical sound, a caller identity, or a biological pairing.

Closest work is T01 / [#1456](https://github.com/DenisSergeevitch/whales2human/pull/1456): it crosswalked six published paired-descent forecasts, finding 12 unique links at 0.5, 1 and 2 ms and no evidence of independent flags. T-142 ([encounter register](../tools/encounter-register.md)) already groups known shared tags by date. This test asks whether source rows can be recognized and counted across exports; it does not re-evaluate attribution or those forecasts. Every date and source used here is already examined; any result is exploratory.

## Records, provenance, scope and rights

Use only pinned local copies, without copying raw rows into tracked files:

- S01 `DominicaCodas.csv`, Sharma et al. revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` (8,719 rows; 101 source date spellings normalize to 97 calendar dates).
- S19A retagged table, Assayag et al. revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (3,933 rows; 18 source date spellings normalize to 14 calendar dates, all present in S01 `DominicaCodas.csv`).
- S01 `sperm-whale-dialogues.csv`, Sharma et al. same pinned revision, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (3,840 rows). It is a partial dialogue annotation, not a complete call census.

The article carrying S01 is CC BY 4.0, but table-specific terms are not explicit. S19A repository LICENSE and README name different licenses and no separate dataset license is given. Publish only aggregate derived counts and links to source records; do not redistribute source rows, per-record IDs, tag/REC strings, timestamps, or identity claims. Schema inventory shows `codaNUM2018` is unique in each coda table; it is the primary proposed catalogue-row key, not a biological unit. Source `Date` is required because catalogue numbers alone might be reused across dates. S01 dates are day-first with slash or hyphen separators; S19A dates are day-first with numeric or Hebrew March/May month labels. `REC` alone is a recording key, not a coda key. Exact `(REC, TsTo)` has seven repeated rows in each S01 dialogue and S19A table, so those cases must not be silently counted as one-to-one.

## Frozen join and accounting rules

1. Treat a source **row** as the initial unit. Normalize date only by these exact day-first rules: S01 `DD/MM/YYYY` or `DD-MM-YYYY`; S19A `DD-MM-YYYY`, `DD-מרץ-YYYY` or `DD-מאי-YYYY` (Hebrew month tokens `מרץ` and `מאי` map only to March and May). Any other format is invalid. Primary bridge: parse `codaNUM2018` as a nonnegative base-10 integer after trimming whitespace; blank, nonnumeric or non-finite values are invalid. Match only on exact `(normalized date, integer codaNUM2018)`. Do not use fuzzy keys or infer matches from acoustic similarity.
2. Report all input rows; invalid date/key rows; key multiplicities in each file; keys unique in both files; unique exact matches; unmatched valid keys; and ambiguous keys (multiplicity above one in either table). Denominator for S19A coverage is all 3,933 source rows; all 14 normalized S19A dates are in the S01 coda date set, as checked before this plan. `unique-match rate = unique exact matches / 3,933`; ambiguous and invalid rows remain in the denominator and are shown separately. No dropped-row denominator.
3. On unique exact matches only, compare normalized date, integer `nClicks`, and common available ICI fields `ICI1`–`ICI9`. ICI comparison uses the decimal values printed in the source strings with exact numeric equality; blank vs zero is a disagreement. Report disagreements fieldwise and any record with at least one disagreement. These are metadata checks, not a second way to create a match.
4. Secondary bridge to S01 dialogues: exact trimmed `(REC, TsTo)` strings only. No clock shift, rounding or tolerance is permitted. Use one-to-one keys only; any repeated key in either input is ambiguous and excluded from unique-link numerator. Compare `nClicks` and common ICI1–ICI9 with the same exact numeric rule. Report this separately; do not chain a secondary match to repair a primary miss.
5. Keep all simultaneous tag views and records on one normalized calendar date in the same encounter group, including dates crossing midnight when already represented by one source date. Do not split dates into train/test or claim independent replication. Report only aggregate totals and counts of encounter groups; do not publish dates, per-date cells or any source identifiers. If a date cannot be normalized, group it under `unparsed` and mark it unresolved.
6. Ties mean duplicate normalized keys, handled as ambiguous; no first-row tie-break. Missing fields remain missing, not zero. Preserve source row counts and distinguish invalid, unmatched, ambiguous, and matched-with-metadata-disagreement states as disjoint categories by first applicable rule.

## Adverse verdict and distinguishing evidence

The audit establishes a complete table crosswalk only if every eligible S19A row maps to one unique S01 row on the frozen composite key and all compared metadata agree. Otherwise report the exact partial coverage and unresolved categories without relaxing keys or using a percentage threshold. Even a complete key/metadata match is inconclusive for physical sound identity if the table documentation does not define the keys as shared annotation records. It can support denominator correction for these exports only, not that two tag views came from distinct animals or independently sampled events. The strongest rival is key reuse or catalogue alignment that does not mean the underlying annotations have identical provenance; the decisive distinction would require source documentation or waveform-level audit, not these tabular keys alone.

## Replay and independent check

Inputs are the three files above at their listed hashes. Let `D` be a local directory containing those pinned source files in `S01/` and `S19A/` subdirectories. From repository root, after the plan is accepted and before any score, run:

```sh
python -I experiments/cross_export_event_correspondence.py --s01-dialogues "$D/S01/sperm-whale-dialogues.csv" --s01-codas "$D/S01/DominicaCodas.csv" --s19a-retag "$D/S19A/retag.csv"
python -I experiments/cross_export_event_correspondence_check.py --s01-dialogues "$D/S01/sperm-whale-dialogues.csv" --s01-codas "$D/S01/DominicaCodas.csv" --s19a-retag "$D/S19A/retag.csv"
```

The scorer will print aggregate counts only, no row keys. The independent checker will implement joins and count categories separately from the scorer and compare every reported aggregate. Before running either, verify all three SHA-256 digests. A hash mismatch, unexpected schema, invalid source terms, or inability to resolve calendar-date encodings is a binding stop; report the gap rather than adjusting the frozen rules. No new holdout is proposed or claimed.
