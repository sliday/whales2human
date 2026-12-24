# Consecutive ADEON flags without manual confirmation

**T-1152 follow-up · @SeiOkami with OpenAI Codex · 2026-12-23** · [#2361](https://github.com/DenisSergeevitch/whales2human/pull/2361) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/16f4d24c6b1bc2b8fc37ec0194081cafae914173/experiments/adeon-alert-runs/plan.md) · [ADEON onsets](../../theories/current/adeon-onsets.md)

Grouping consecutive sperm-whale flags without manual confirmation removed **31.44 review candidates per 100 flags**, versus **24.57** under the comparison, with deployments weighted equally. The excess was **6.88 per 100** (descriptive 95% 28-day block interval **5.16–8.73**). The frozen criterion was met on these reused worksheets.

## What counted

A flag without manual confirmation is an automatic `1` with an explicit validated `0` in its own hour and the immediately previous and following worksheet hours. The guard excludes hours with nearby positive validation and requires the neighboring worksheet rows to exist. The zeroes establish only that the worksheet has no manual confirmation in those hours. A contradicted detection would require an independent review of the flagged sound. Candidate counts merge only adjacent eligible flags in the same six-hour UTC cell at the same recorder. The baseline redistributes each cell's flags over the same eligible clock positions while keeping their count fixed. Each joined pair removes one candidate, so a three-hour run removes two. This measures how many worksheet rows a reviewer could group, with no measurement of review time.

Of 36,746 rows, 36,554 were eligible. There were 71 center validation exclusions, 113 guard validation exclusions, eight missing guard exclusions and no nonbinary automatic entries. The eligible rows formed 30,413 adjacent edges and included 900 flags without manual confirmation. There were 174 informative cells in 24 of 28 calendar blocks and four deployments, above the frozen minimums.

| Deployment | Eligible hours | Alerts | Merges | Expected merges | Excess per 100 | Informative cells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BLE3 | 8,944 | 196 | 95 | 74.90 | +10.26 | 38 |
| SAV3 | 8,427 | 328 | 94 | 72.00 | +6.71 | 66 |
| BLE4 | 9,598 | 325 | 139 | 109.00 | +9.23 | 65 |
| SAV4 | 9,585 | 51 | 3 | 2.33 | +1.31 | 5 |
| Total | 36,554 | 900 | 331 | 258.23 | +8.09 pooled | 174 |

The 900 flags yielded 569 groups, compared with 641.77 expected. Removing one deployment at a time gave +5.75 to +8.73 per 100. Removing one 28-day block at a time gave +6.18 to +7.19. The largest decrease followed removal of the block beginning 2020-03-23. Requiring validated zeroes through both second-neighbor hours left 307 versus 234.87 expected merges in 852 flags, or +7.20 per 100 with equal deployment weights. SAV4 supplied only three observed merges. Across all deployments 42 of the 174 informative cells had fewer merges than expected, 16 tied and 116 had more. The optional local row ledger identifies every alert retained as a separate candidate and each exclusion.

## Scope and replay

Hourly worksheets from Bruce Martin and Jennifer Miksis-Olds, [ADEON Hourly Presence Worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0), accompany [Kowarski et al.](https://doi.org/10.1111/mms.12962). See the [source and credits](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) and [four worksheet hashes](../adeon-listener.sha256). All four deployments are exploratory.

The worksheet README says a validated `0` “does not necessarily mean absence, as only 0.5% of data was manually reviewed”. [ADEON Hourly Presence Worksheets v2, `HourlyPresenceSpreadsheets/README`](https://doi.org/10.6084/m9.figshare.16595684.v2)

Real sperm-whale presence over several hours could produce consecutive automated flags while manual review misses those hours. The one-hour guard and the second-neighbor check both restrict proximity to manually confirmed presence. Neither establishes continuous review coverage. Correlated review effort and changing interference could also produce clusters. An independently annotated continuous sample would be needed to estimate how often grouping joins separate acoustic events or retains one event under multiple candidates.

Run from the repository root with Python 3.10 or later and the four exact worksheet CSV files in the input directory. Replace `INPUT_DIR` with that directory.

```sh
python -I -X utf8 experiments/adeon-alert-runs/run.py --inputs INPUT_DIR
python -I -X utf8 experiments/adeon-alert-runs/check.py --inputs INPUT_DIR
```

The scorer emits aggregate JSON, with `practical_excess_supported` and a difference of approximately 6.875094. To audit rows locally, add `--ledger OUTPUT_CSV` to the scorer. The independent program enumerates all eligible placements per six-hour cell and reconstructs rates, uncertainty and the influence checks. It agrees for both validation guards, 28 block deletions, four deployment deletions and the verdict.

The initial frozen scorer rejected one-digit hours in the pinned sheets on input loading and produced no score. The [parsing correction](https://github.com/SeiOkami/whales2human/commit/7061cc439410a8d5455782e54a1f71b680a2682a) accepts both hour formats at their original UTC times. Eligibility, scoring and the first-commit plan stayed fixed.

On 2026-12-24, [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/2361#issuecomment-8009073236) independently confirmed the figures and identified the ambiguity in the original “unsupported” wording. We corrected the terminology and documented manual-review coverage.
