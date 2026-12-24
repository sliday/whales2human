# T-397 · Regular-click boundaries at ADRIFT effort edges

@SeiOkami with OpenAI Codex · 2026-12-24 · Exploratory follow-up to [#441](https://github.com/DenisSergeevitch/whales2human/pull/441).

Does the change in published recording effort locate apparent regular-click starts and stops? If observation limits truncate encounters, entrances will gain starts relative to ends, and exits will gain ends relative to starts, compared with adjacent full-effort hours. A local change in activity can raise both endpoint types. An accumulation of ends at entrances and starts at exits predicts the reverse contrast. Timing relative to deployment and recovery, whale movement and noise could still influence a positive contrast. The acoustic observation is an analyst's regular-click interval on one drifter. Caller and recipient identities are unavailable. This retrospective audit concerns recorded boundaries and makes no behavioral forecast.

## Inputs and eligibility

Use [S441A](../SOURCES.md#s441a-adrift-encounters), Rankin et al. (2024), NOAA SWFSC ADRIFT 2021–23, CC0 1.0, release `b2a26508f8e19e3606fb503770e9b51c05ca07d9`. Verify SHA-256 before reading the inputs.

| Input | SHA-256 |
| --- | --- |
| `pmBin_adrift.rdata` | `e677f5a57f8f0118bec95f1a7040551a43fa60bd7545165080174e85049fd656` |
| `ADRIFT_pmLogs.rds` | `52fc23b56a3e1d2f689bbc782bfddd91ea454b7aa16f984bc16aa6c3ef3fd2b3` |
| `PmMasking.rds` | `8fb0be0aaa8b0d4283359ccccca38eed82a43ee14987b2d373a28b62ad26fb4a` |

Join by exact DriftName. Convert POSIX UTC seconds to integer milliseconds using nearest millisecond with ties to even. Require unique keys on the 3,600-second grid and identical (DriftName, UTC, pctEff) maps in the regular and slow single-category tables. Ignore both tables' call values. Full means pctEff equals 1. A reported lower value means incomplete effort with unknown placement within that hour. An absent row means unknown effort. Do not infer silence from either.

For each maximal run of consecutive full hours, make an entrance at its first hour's lower edge and an exit at its last hour's upper edge. A case consists of the first or last full hour and two consecutive hours inward in the same run. Require all three hours to lie within one UTC date and exclude the case if any logged mask on the same drifter overlaps their union by positive duration. A mask touching only its outer endpoint has zero overlap. The date is the date of the edge hour, including an exit at 00:00 of the next date. Keep both eligible directions if their hours overlap. Report coverage and results separately for boundaries adjacent to incomplete or absent rows, and report the counts by direction and exclusions.

Select exact `Pm`, `Clicks` intervals. Collapse exact duplicate (DriftName, start, end) rows and require end > start. For hour [a,b), count starts with a ≤ start < b and ends with a < end ≤ b so an interval ending exactly at a grid edge contributes to the preceding hour. Count each distinct interval separately. Exclude the other acoustic label. Expect retrospective annotations that can bridge short gaps.

## Comparison and decision

For each case subtract the mean of the two inner hourly counts from the edge-hour count, separately for starts (S) and ends (E). Score S−E at entrances and E−S at exits. Display the four component rates and the two direction scores. Average cases within each drifter/date/direction, then average those means across drifters within date/direction. Give UTC dates equal weight within each direction and average the two directions equally. This contrasts correctly oriented with oppositely oriented endpoint excess on the same hours.

Connect dates sharing a drifter through eligible cases, taking transitive components. Keep all eligible cases, including zeros, in the score and uncertainty. A component is informative in a direction if any of its included windows for that direction counts at least one endpoint. Require ≥10 informative components overall and ≥4 in each direction. Otherwise report insufficient support. Bootstrap whole connected components 10,000 times using Python `random.Random(397)`; draw as many components with replacement as observed, retaining multiplicity in the date means. Skip draws missing a direction and report their number. Use linear empirical quantiles at .025 and .975, sorting the retained replicates and interpolating at (n−1)p. Recompute the score after removing each eligible calendar date and each eligible drifter, with equal direction weighting throughout.

Support requires a primary score ≥0.05 net endpoints per edge-hour, a 95% interval entirely above zero, positive scores in both directions, and a positive score with both directions estimable in every single-date and single-drifter omission. With adequate support, an upper bound below 0.05 rules out the planned size on these data. An upper bound below zero supports the reverse. Otherwise report inconclusive.

## Prior exposure and replay

[#441](https://github.com/DenisSergeevitch/whales2human/pull/441) used the same deployments, excluded partial and mask-affected hours for a slow-click forecast, and checked regular intervals in hours missing from the grid. It did not compare oriented endpoints at published effort transitions with nearby fully covered hours. Before aligning intervals, inventory found 123 entrances and 86 exits before the same-date filter. Use all eligible drifters and dates in one exploratory analysis. No fitting split or reserved data. No audio, coordinates or original rows published.

Implement and run `python -I -X utf8 experiments/adrift_effort_edges.py DATA_DIR` with Python 3.11.9, rdata 1.0.0 and one thread, with DATA_DIR containing the three pinned files. Independently reconstruct the window counts and primary contrast with `python -I -X utf8 experiments/adrift_effort_edges_check.py DATA_DIR`. Reconcile every discrepancy before reporting.
