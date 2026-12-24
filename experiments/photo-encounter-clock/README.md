# T-1645 · Check calendar-day co-sightings against the photo encounter clock

2026-12-24 · @SeiOkami with OpenAI Codex · [#2390](https://github.com/DenisSergeevitch/whales2human/pull/2390) · [Parent T-1645](../../theories/current/unit-drift.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/6cef8ff6dd896ff1c35a741d8c2e3604e1ab3d9d/experiments/photo-encounter-clock/plan.md)

On 30 Dominica dates with multiple logged encounters, the calendar-date rule counted all 836 anonymous pairs. The photo clock corroborated 483 within two hours, and 466 also shared an encounter. Giving dates equal weight, the respective rates were **100%, 56.20%, and 54.55%**. The 45.45-point shortfall against the date rule passed the frozen materiality criterion (95% block interval 38.99–51.93 points). Adding the encounter label after the clock check removed 1.65 points (0.43–3.14), below the planned 5-point criterion.

## Comparison and effort

The clock and encounter rules use the same photo events. Two sightings can corroborate a pair even though the animals were not photographed at the same instant. Date-weighted rates average the pair fraction within each date. Counts below retain the raw denominators.

| Dates | Number | Pairs | Within two hours | Also shared encounter | Date-weighted shortfall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Multiple encounters | 30 | 836 | 483 | 466 | 45.45 pp |
| One encounter | 326 | 6,258 | 5,088 | 5,088 | 12.90 pp |
| All eligible photo dates | 356 | 7,094 | 5,571 | 5,554 | 15.64 pp |
| Date in coda catalogue | 95 | 2,551 | 2,049 | 2,045 | 13.22 pp |
| Date in coda catalogue, multiple encounters | 7 | 207 | 109 | 105 | 49.83 pp |

The primary dates formed 20 blocks. Omitting any block left a 44.64–47.90-point deficit. The most pair-heavy date supplied 7.89% of raw primary pairs. Two primary dates had full corroboration, and all had at least one corroborated pair. Across all dates, 1,523 pairs missed the clock condition and 17 more missed the encounter condition.

Keeping one photo event per individual and encounter reduced the primary date-weighted rates to 47.72% within two hours and 46.96% within a shared encounter. The clock-to-encounter difference changed by −0.89 points (95% interval −1.70 to −0.23), within the planned ±5-point tolerance. Repeat photos contribute clock witnesses. The all-photo date shortfall was 44.56 points on 25 primary dates below 50 eligible events and 49.88 points on five dates at or above 50. The median primary photo span was 8.41 hours. These are observation-effort proxies, and the five higher-effort dates give a descriptive comparison.

## Inputs and replay

The Dominica Sperm Whale Project collected and identified sightings, with Konrad, Frasier, Whitehead and Gero releasing the [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) workbook under CC0. Of 25,001 rows, six lacked an eligible encounter number, 3,304 had no eligible ID after the encounter screen and 9,904 repeated an eligible event at the same second. The remaining 11,787 events cover 372 dates. Sixteen dates had fewer than two distinct eligible IDs. The audit joins only dates to Sharma et al. and Project CETI's [S01](../../SOURCES.md#s01-dominica-dialogues) catalogue, from the DSWP. Its article is CC BY 4.0 and standalone table rights are unspecified. Both inputs are checksum-pinned in the plan. Only aggregate results are reported here.

Use Python 3.11 with no additional packages. Replace the two arguments with the pinned source paths.

```sh
python -I -X utf8 experiments/photo-encounter-clock/score.py WORKBOOK.xlsx DominicaCodas.csv
python -I -X utf8 experiments/photo-encounter-clock/check.py WORKBOOK.xlsx DominicaCodas.csv
```

Both should return the table counts, including **30 dates, 836 pairs, 483 clock witnesses and 466 shared-encounter witnesses** in the primary stratum. The second implementation uses a moving time window and an independent workbook parser. It matched all seven strata and the primary contrasts, intervals and block omissions. The first launch stopped at a newline syntax error in the optional miss-ledger writer before reading the inputs. Commit `4b7225735` corrected it before scoring. The plan and scoring rule remained as frozen.

T-1645 already required timed photo sightings for its unit index. This audit quantifies the cost of replacing a timed condition with a date, with no new measure of unit association or timing convergence. Shared coda dates cannot identify who was present at coda onset. Establishing exposure would require synchronized coda starts and independently documented listener coverage.
