# T-1171 · Changing-delay copies in regular search clicks

@SeiOkami with OpenAI Codex · [#1720](https://github.com/DenisSergeevitch/whales2human/pull/1720) · 2026-12-22

**Inconclusive by the frozen rule.** None of 1,049 covered pair-minutes passed the changing-delay match. The October control recovered 481 of 602 inserted copies (79.90%), one short of the 80% requirement. The same test recovered over 80% on each of the other dates. The three encounters had already been used by [T-1171](../current/side-by-side.md).

The original screen searches for nearly identical consecutive gaps. A steadily changing path delay and missed clicks can alter those gaps. This audit fitted a bounded time map on the first half-minute and checked whether it could align future table marks one to one on the second. The zero-slope map tests a constant delay. A moving copy with periodic losses tests recovery on the same timing series; rotating the second track by 10 s checks accidental alignment after breaking the observed timing. Detector effects and echoes in the original audio were not measured.

| 2017 encounter | Eligible pair-minutes | Excluded by published veto | Common covered pair-minutes | Real moving | Planted moving | Rotated moving |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Jul 16 | 1,139 | 0 | 227 | 0 | 183 | 0 |
| Sep 18 | 1,313 | 1 | 220 | 0 | 178 | 0 |
| Oct 28 | 4,375 | 0 | 602 | 0 | 481 | 0 |
| Total | 6,827 | 1 | 1,049 | 0 | 842 | 0 |

The zero-slope map passed 0/1,049 in every arm. Re-running the older veto within each minute flagged 1/1,049 real and 1/1,049 rotated windows, and 0/1,049 inserted copies. Counting each moving-map arm on its separately covered sample gave real 0/1,356, planted 1,109/1,377 and rotated 0/1,211. October plant recovery on that denominator was 644/813 (79.21%). Dropping the most prolific minute left no real or rotated compatibility and October plant recovery was 445/559 (79.61%). Dropping any one date left no real or rotated compatibility.

[The plan](../../experiments/moving-search-copy/plan.md) was committed at `349ff046`, and the shared coverage and rotation conventions were fixed at `c8ead71c` before scoring. From the repo root run `python -I experiments/moving-search-copy/score.py` with NumPy (checked with 1.26.4). Add `--cases` to print all 6,827 pair-minute rows, including fit and test misses, coverage failures, and the original veto. A separate calculation rechecked the counts from table locators and used direct grid evaluation on 1,404 model fits. Replacing second-half marks on one example per date preserved the fitted maps.

## Post hoc checks from review

[@abarsegov](https://github.com/abarsegov) found that all 207 misses for the 0.006 plant tied the true map on first-half match count. The tied true map would pass in every missed window (107/107 distinct source-track/minutes, including 58 in October). Minimizing absolute timing residuals among tied first-half winners recovered all 1,049 planted copies in that replay. The ties account for the October shortfall at the planted slope.

The slope grid is spaced by 0.001. With its 15 s pivot, half a grid step contributes about 21 ms of timing error toward the 58 s end of the test interval at the true offset, against a 10 ms matching tolerance. Fitting the offset on first-half marks can shift the error but cannot remove the error in slope. We replayed the frozen fit on the same 1,049 common-coverage pair-minutes with slope 0.0065 at the same 350 ms pivot offset, jitter and every-seventh deletion. All 1,049 off-grid plants still met moving-model coverage, including all 602 in October. Recovery fell from 842/1,049 at 0.006 to 0/1,049 at 0.0065 (October 481/602 to 0/602).

    python -I experiments/moving-search-copy/score.py --cases > cases.csv
    python -B experiments/moving-search-copy/off_grid.py cases.csv

Use UTF-8 for the CSV. The [post hoc script](../../experiments/moving-search-copy/off_grid.py) takes the original eligible rows from that CSV, regenerates the plant from the same input table, and reuses the frozen grid fit and held-half criterion. In the reviewer's separate trials with random planted offsets and slopes, 408/1,030 covered plants passed. The reviewer also found 0/1,356 separately covered real matches with refitting. Recovery at an on-grid slope therefore gives limited evidence about copies at other slopes. The frozen comparison remains inconclusive.

The fixed screen missed the inserted copies, and the expanded screen found no surviving real pairs compatible with its particular map. The calibration miss and extensive coverage exclusions leave the general copy question open. The input is the direction tracker output from NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array), as processed and published by @lemonleks for #1171. A new test needs continuous recordings with independently marked direct and reflected paths, allowing changing delays and missing detections to be measured before testing the screen. No animal identities or responses follow from this audit.
