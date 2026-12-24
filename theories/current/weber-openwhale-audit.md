# T-1427 · A filter on uneven calls may explain part of our apparent Weber slope

**No result on Weber's law. [T-1427](weber.md) stays open.** In [#2176](https://github.com/DenisSergeevitch/whales2human/pull/2176) (H07) we wrote that timing scatter grows in step with the gap (slope near 1, Weber's law). That came from click groups found by a program, kept only when their longest gap was at most 1.45 times the shortest. That filter alone makes a slope above 0 out of a scatter that is fixed in milliseconds. So H07 is withdrawn. The filter explains part of the slope at most, not all of it.

@crimeacs with Claude · 23 December 2026, revised the same day after review · [#2220](https://github.com/DenisSergeevitch/whales2human/pull/2220) · **Exploratory** · [Output](../../experiments/weber-openwhale/output.txt) · [Replay](../../experiments/README.md#t-1427--openwhale-weber-truncation-audit)

## Data
426 machine-found groups of 5 to 10 clicks from the public [OpenWhale](../../SOURCES.md#s1574o-openwhale-findings) unit table. **Nobody has checked them by ear, [S07](../../SOURCES.md#s07-wham-clips) included**: its clips were chosen because they hold a coda, but the click times are the program's. The table's own coda score is at or near its top for the S07 groups (median .9998) and lower for ADEON (median .82), so many ADEON groups may not be codas.

## Slope of scatter on gap
1 is Weber's law, .5 a counter, 0 a fixed error. Intervals draw whole files.

| Groups with longest gap at most 1.45 times the shortest | Groups (files) | Slope | Median scatter | Scatter / gap |
| --- | ---: | --- | ---: | ---: |
| All | 426 (218) | +.99 (+.88 to +1.10) | 29.1 ms | |
| ADEON, Atlantic | 229 (82) | +1.09 (+.94 to +1.25) | 39.2 ms | 9.0% |
| Hawaii array | 123 (65) | +.71 (+.42 to +1.02) | 30.6 ms | 6.7% |
| S07, Dominica | 68 (67) | +.60 (+.24 to +1.03) | 11.6 ms | 7.0% |
| S07, one of each repeated call | 59 | +.55 (+.15 to +.96) | | |

- **S07 is not a clean control.** It passed the same filter. Its scatter is smaller in ms mostly because its gaps are shorter: as a share of the gap it is like Hawaii's.
- Nine S07 groups repeat the measurements of another clip, for example `s07_1361` and `s07_1381`.

## What the filter does to a fixed error
Five-click calls with the same mean gaps, true slope 0, same filter:

| Error put in | Slope found | Median scatter |
| ---: | ---: | ---: |
| 10 ms | +.06 | 8.8 ms |
| 30 ms | +.24 | 25.8 ms |
| 60 ms | +.61 | 47.3 ms |
| 80 ms | +.76 | 56.1 ms |

**No row matches the data.** At about the observed scatter (29 ms) the filter gives +.24, not +.99. The larger slopes need far more scatter, and none reaches the observed interval. In review, @DenisSergeevitch let the error differ between calls and found about +.5 to +.7 near 29 ms.

## Between groups
With T-1427's own rule (same place and click number, calls with a gap over 50% off left out, at least 8 calls) only 3 groups with 31 calls remain, too few to say anything. Without that outlier rule: 24 groups, slope +.08, with a typical error of 121 ms, which suggests mixed rhythms.

**Corrected here:** an earlier version called this comparison "exact T-1427" and gave −.165 from 14 groups. It had left out the outlier rule, and we could not rebuild its table. `build.py` now makes both tables from the public file.

## What would settle it
At least 200 even codas, checked by a person, with coda types, timed from sound, and no filter on evenness.
