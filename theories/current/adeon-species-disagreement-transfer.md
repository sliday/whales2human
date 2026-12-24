# T-2070 · ADEON worksheet flag ranks overlap across two deployments

@SeiOkami with OpenAI Codex · 2026-12-23 · revised 2026-12-24 · [#2070](https://github.com/DenisSergeevitch/whales2human/pull/2070) · [plan](../../experiments/adeon-species-error-rank-transfer-plan.md) · [scorer](../../experiments/adeon_species_error_rank_transfer.py) · [independent check](../../experiments/adeon_species_error_rank_transfer_check.py) · [aggregate output](../../experiments/adeon-species-error-rank-transfer-result.json)

## Result

**Transfer is inconclusive.** The planned comparison gave BLE Spearman `rho = 0.80` across four species, with a date-cluster bootstrap 95% interval of `[0.20, 1.00]` in 10,000 draws and zero undefined draws. The interval conditions on the two deployments. The point estimate met the original cutoff exactly. The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2070#pullrequestreview-6489725241) identified a problem with the meaning assigned to the comparison. `Validated=0` means the worksheet shows no validated mark. The sheets leave manual-review coverage and reviewed duration unknown, as documented in [#2008](https://github.com/DenisSergeevitch/whales2human/pull/2008). The false-positive, false-negative and disagreement interpretations are withdrawn. The following counts describe unequal printed flags.

| Species | ADEON3 BLE | ADEON4 BLE |
| --- | ---: | ---: |
| Sperm whale | 58 / 480 (12.08%) | 64 / 744 (8.60%) |
| Porpoise/Kogia | 42 / 480 (8.75%) | 32 / 744 (4.30%) |
| Dolphin click | 44 / 480 (9.17%) | 30 / 744 (4.03%) |
| Dolphin whistle | 18 / 480 (3.75%) | 12 / 744 (1.61%) |

The middle two ranks swap, with a difference of two species-hours per deployment. For one adjacent swap in four untied ranks, Spearman's formula gives `(60 − 12)/60 = 0.80`. The scorer uses integer arithmetic up to the final division in this case, as recorded after [earlier review](https://github.com/DenisSergeevitch/whales2human/pull/2070#pullrequestreview-6482264224). Tied ranks still use average ranks. SAV is descriptive (`rho = 0.8165`, 24 and 72 hours per species). Across both sites and deployments, the selected rows carry 17 sperm whale, 4 porpoise/Kogia, 20 dolphin click and 9 dolphin whistle validated marks.

## After-scoring checks

- Of the 300 BLE pairs of unequal flags, **292** are automated positives without a validated mark. The other eight have a validated mark with an automated zero. All four species share a complete-hour denominator within each deployment. Ranking by the automated-positive rate alone gives **`rho = 1.00`**. In ascending order both deployments rank dolphin whistle, porpoise/Kogia, dolphin click and sperm whale. Manual review coverage is needed to interpret either comparison as detector performance.
- Under a uniform permutation of one four-species ordering with the other fixed, **4 of 24** untied orders yield `rho ≥ 0.80`. These are the exact match and three adjacent swaps. This is a reference for rank resolution, with no exchangeability assumption about the four species in the worksheets. Removing each of the 51 retained BLE date clusters in turn gave `rho = 0.80–1.00`.
- The frozen rule excluded 192 overlapping BLE site-hour keys from **2019-10-28 through 2019-11-04 UTC**, one row per hour from each of ADEON3 and ADEON4. The 384 rows are overlapping observations from different deployments. Retaining both deployment rows gives **`rho = 1.00`** for unequal worksheet flags. The source worksheets and the selection rule determine the original 1,320 retained hours across 55 site-dates and 53 calendar dates.

The comparisons use spent #1857/#2008/#2039 development hours. Verified presences and reviewed absences, with the reviewed intervals and sampling scheme documented, are needed before using such ranks as evidence of detector performance across deployments. The worksheet comparison contains no evidence of animal co-occurrence.

## Replay

Use the four pinned [SADEONP worksheets](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) by Bruce Martin and Jennifer Miksis-Olds, Figshare v2, CC BY 4.0, and #1857's frozen `dates.csv`. Set `ADEON_META` to the folder containing those files. The [plan](../../experiments/adeon-species-error-rank-transfer-plan.md) records the hashes and eligibility. The current scorer retains the original arithmetic and includes the after-scoring checks. No worksheets, audio or event-level rows are redistributed.

```sh
python -I -X utf8 experiments/adeon_species_error_rank_transfer.py --inputs "$ADEON_META" --dates "$ADEON_META/dates.csv" > score.json
python -I -X utf8 experiments/adeon_species_error_rank_transfer_check.py --inputs "$ADEON_META" --dates "$ADEON_META/dates.csv" --primary score.json
```

Expect 1,704 selected rows, 192 overlap keys and 1,320 retained hours, with the original numerical BLE criterion met and verdict `INCONCLUSIVE`. The independent recount passes 148 checks and verifies both site tables, correlations, the date bootstrap and deletion checks, and the after-scoring diagnostics.
