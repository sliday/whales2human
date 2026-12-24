# T01 · Cross-export S01/S19A record correspondence

[Plan](cross-export-event-correspondence-plan.md) · [PR #2081](https://github.com/DenisSergeevitch/whales2human/pull/2081) · [Closest work: T01 / #1456](../theories/current/paired-descent-sources.md)

## Question

Can a row in S19A be resolved to the same **catalogue annotation row** in S01, and can the dialogue export provide a second exact row key? The answer concerns table records only. A shared catalogue key, recorder label or timestamp does not establish that two views contain the same physical sound, that distinct animals called, or that a biological pair was sampled independently.

## Scope and method

The frozen primary key was exact `(normalized day-first Date, integer codaNUM2018)` from S19A to S01 `DominicaCodas.csv`. The secondary bridge was exact trimmed `(REC, TsTo)` from S19A to the S01 dialogue table. Under rule 6, invalid keys are counted first, valid keys absent from the other table count as unmatched, and shared keys repeated on either side count as ambiguous. Only keys that occur once in each table can link. We compared integer `nClicks` and exact decimal `ICI1`–`ICI9` values on those links. Missing values and zero were distinct. The source dates normalize to 97 S01 coda dates and 14 S19A dates, all 14 of which occur in the S01 coda table. All groups are previously examined and exploratory.

Pinned inputs were S01 dialogue CSV, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (3,840 rows); S01 `DominicaCodas.csv`, `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` (8,719 rows); and S19A retag table, `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (3,933 rows). Both programs verify these hashes before reading. S01 is cited under its article's CC BY 4.0, but table-specific terms are not explicit. S19A's repository LICENSE and README name different licenses and no separate dataset license is stated. The scripts print aggregates only; source rows and record keys stay outside the repository.

## Result

| Bridge | Input rows | Unique key matches | Unmatched rows | Ambiguous rows | Matched rows with metadata differences |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A → S01 coda catalogue, composite date + coda number | 3,933 S19A; 8,719 S01 | 3,774 (95.96%) | 159 S19A; 4,945 S01 | 0 on either side | 41 of 3,774 |
| S19A → S01 dialogue, exact REC + timestamp | 3,933 S19A; 3,840 dialogue | 2,784 (70.79%) | 1,145 S19A; 1,052 dialogue | 4 rows on either side (two shared duplicate key groups) | 52 of 2,784 |

All rows had parseable keys. For the primary bridge, 3,733 of 3,774 key matches agreed on all compared click fields; there were 147 field disagreements over 41 rows. Counts by `nClicks`, `ICI1` through `ICI9`: `27, 4, 12, 27, 32, 25, 11, 5, 2, 2`. For the secondary bridge, 2,732 of 2,784 matched rows agreed on all compared fields; there were 213 field disagreements over 52 rows. Counts in the same order: `44, 3, 10, 17, 26, 33, 22, 20, 19, 19`.

The primary audit links 3,774 S19A rows to catalogue keys, with 41 click-field disagreements among the linked rows. The exact dialogue key resolves 2,784 S19A rows. The checks below explain where each strict bridge lost links. These are correspondences between annotations. Evidence of acoustic source identity, hearing, independent biological events or silence would require verification beyond the exported keys.

The pre-score plan described “seven repeated rows” in each table. Each table has seven duplicate key groups covering 14 rows. Two groups occur in both tables and account for four ambiguous rows in each. The five other groups on each side have keys absent from the opposite table and account for ten unmatched rows per side. The initial implementation applied duplication before absence, giving 1,135 unmatched S19A rows, 1,042 unmatched dialogue rows and 14 ambiguous rows per side. The replay reports these historical counts under `historical_duplicate_first`. Both orders yield 2,784 unique links and 52 links with metadata disagreements. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2081#pullrequestreview-6478896626)

## Post hoc checks after review

[Review](https://github.com/DenisSergeevitch/whales2human/pull/2081#pullrequestreview-6489066204), 2026-12-24. The frozen keys and counts above still apply.

- **Dialogue recording labels.** Replace trimmed `REC` with its first six characters and retain exact `TsTo`, requiring one row per key on both sides. This gives **3,733** unique links, reproducing the earlier count in [Attribution checks under One-minute departures](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/README.md#one-minute-departures). It recovers **949 of the 1,145** strict-key misses: 834 on `sw061b` and 115 on `sw100b`. S19A uses `sw061b00` for numbered S01 sections 002–004, as documented in [#417](https://github.com/DenisSergeevitch/whales2human/pull/417). For the recovered `sw100b` rows S19A uses suffixed recording labels and S01 uses numbered sections 002 and 003. Of the 949 recovered rows, **926** agree on integer `nClicks` and exact decimal `ICI1`–`ICI9`. Exact decimal or trimmed text `TsTo` equality gives the same unique links here. The remaining 196 strict-key misses have no unique link under this alternate key.
- **Catalogue click-count ceiling.** Keep the frozen date-and-number key and tally by S19A `nClicks`. The S01 coda catalogue ends at **10 clicks**. All **3,773** S19A rows of at most 10 clicks have unique catalogue links, and all **159** catalogue misses have more than 10 clicks in S19A. One other S19A row with more than 10 clicks links to a shorter catalogue entry. This is a difference in annotation coverage and click count across exports.

## Replay

From the repository root, with `D` holding the pinned files under `S01/` and `S19A/`:

```sh
python -I experiments/cross_export_event_correspondence.py --s01-dialogues "$D/S01/sperm-whale-dialogues.csv" --s01-codas "$D/S01/DominicaCodas.csv" --s19a-retag "$D/S19A/retag.csv"
python -I experiments/cross_export_event_correspondence_check.py --s01-dialogues "$D/S01/sperm-whale-dialogues.csv" --s01-codas "$D/S01/DominicaCodas.csv" --s19a-retag "$D/S19A/retag.csv"
```

The independent list/set implementation reproduced every aggregate, including the fieldwise mismatch counts, exactly. No discovery or progress-bar claim changes. Next evidence for physical sound identity would require source documentation that defines the catalogue key or waveform-level validation.
