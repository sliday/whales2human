# What happens when the same rule deletes clicks on two tags?

24 Dec 2026 · @Shalimov04 with OpenAI Codex · exploratory measurement check.

[PR #2446](https://github.com/DenisSergeevitch/whales2human/pull/2446) found a 27.41% reduction of error using A's simultaneous irregularity on these same eight dates. If joining gaps across paired deletions can produce this pattern, even recordings from **different dates** should give a large simultaneous gain that shrinks when only original consecutive gaps count. This could happen without any common prey, sound path or interaction. [T-1930](../theories/current/strangers.md) used different dates to challenge a hunt-cycle comparison. Here we cross the dates **before** deleting clicks, then change only which intervals count on the same opportunities.

## Data and clocks

All dates were used before. The previous results, including +1.90% with earlier clicks, are known. No new outcomes or modified scores inspected. Rebuild from [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques et al. and field teams, supplement f35af43, `clall.txt` SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. After header use whitespace fields 2 (sss in seconds), 3 (tag, remove quotes), 4 (depth z, NA missing). Per tag sort by time, retain first input row at ties. Use double precision throughout.

For the same-day replay take [#2446's pairs and implementation](https://github.com/kviz781/whales2human/blob/17f3fe3aec2d23324c8dd46f0c98f28055e9ddcc/experiments/search-irregularity-coupling/score.py), with [T-429 offsets](next_click.py). Add seconds to the right tag. Keep 078c only below 16346.25 tag seconds on the left segment of its clock jump (with a) and only above that on the other (with d), before offsets. Pool directions, views and segments by deployment date including any continuation past midnight. No other table, reannotation or clip counts separately.

| Date | Left | Right | Seconds |
| --- | --- | --- | ---: |
| 2014-04-29 | sw14_119a | sw14_119b | 1870.17 |
| 2015-03-02 | sw15_061b | sw15_061c | 3833.84 |
| 2015-03-19 | sw15_078a | sw15_078b | 1224.22 |
| 2015-03-19 | sw15_078a | sw15_078c | 2466.84 |
| 2015-03-19 | sw15_078c | sw15_078d | 586.55 |
| 2015-03-31 | sw15_090a | sw15_090b | 1449.72 |
| 2015-04-01 | sw15_091a | sw15_091b | 2011.47 |
| 2018-05-20 | sw18_140a | sw18_140b | 2093.46 |
| 2019-08-29 | sw19_241a | sw19_241b | 4230.11 |
| 2021-08-03 | sw21_215a | sw21_215b | 13570.05 |

For the **different-day control**, take the first pair per date in table order, pair dates 1 with 2, 3 with 4, 5 with 6 and 7 with 8. Within each date pair exchange the right tags, with **zero offsets** on both resulting pairs. Use tag elapsed seconds, no adjustment to line up dives. The unit is the two dates together. No tag from that unit can train its test. These pairs are physically impossible listening opportunities, even if an individual was tagged twice.

## Rebuild and change one thing

- Flag any mark with another tag's original mark within ≤0.15 s in either direction, simultaneously across the complete pair. Need ≥10 unflagged times per stream. The grid starts at the later first unflagged time, ends at the earlier last unflagged time, floor the span divided by 30 to full bins, left included and right excluded. Use this grid throughout. No interpolation or padding.
- **Bridge**, the original measurement. Within each window require ≥8 unflagged clicks with no missing depth. Difference consecutive unflagged times, including across deleted marks. Require ≥6 intervals from 0.25 through 2.50 s inclusive. Use the middle 50% width of natural log intervals (75th minus 25th percentile, linear interpolation at (n−1)p), their median log, median depth of all unflagged marks and depth change from first to last unflagged divided by their time difference.
- **Adjacent** uses the identical unflagged marks, but omit intervals with even one flagged mark between endpoints. All other requirements, including ≥6 gaps, stay fixed. **Intact** omits the flag screen in the window, with the same requirements on the original clicks and gaps. Its assignment may include copies, so this is a diagnostic only.
- Each direction A to B. Reproduce the original forecast on every k with valid bridge A and B at k and B at k+1. Also compare earlier and simultaneous A on the subset with A valid at k+1. Expect 6,958 and 6,670 rows and gains within 0.01 percentage point of +1.90% and +27.41% respectively. A mismatch blocks interpretation until resolved. This replay inherits a possible 0.15 s look ahead, since a mark near the end of k can be vetoed from k+1.
- **Main comparison**, separately for real and different days. Require all three representations valid for both tags at k and k+1. Same rows for all variants. Compute both earlier A (k) and simultaneous A (k+1). The latter is a measurement diagnostic. Report counts of flagged marks and bridged regular gaps, losses through the screens, per-unit gains and individual error examples.

## Score, timing and decision

Follow the [original fit](https://github.com/kviz781/whales2human/blob/17f3fe3aec2d23324c8dd46f0c98f28055e9ddcc/experiments/search-irregularity-coupling/plan.md). Fit each variant, group of recordings and cue separately. Hold out one date unit, train on all other units of the same group. Forecast B's next width. Baseline uses all four B features from k. Add just A's width. Ridge with unpenalized intercept, features centered and scaled by training means and population SD (replace SD ≤1e−12 with 1), sum of squared errors plus sum of squared slopes. Average squared test errors over rows per unit, then equally over units. Gain is 100 times (1 − mean added error / mean baseline error). Report per-unit results and delete each unit in turn, refitting. These ranges describe sensitivity. Four constructed pairs of dates cannot support population inference.

**Primary prediction.** On different days, simultaneous bridge gain ≥10%, at least 10 percentage points above adjacent and positive excess in every unit deletion. Ten points is over a third of the published simultaneous gain. Require all four units and ≥200 common directed rows overall (else inconclusive). If any gain condition fails, retire this explanation at that size. On real days report whether that excess also exceeds 10 points. No allocation of the real effect to biology by subtraction.

**Forward check.** On each group repeat the matched comparison for earlier A with identical current windows but release at end of k +0.15 s. Exclude marks before that release from both next windows, including the first 0.15 s. Add a control with the same bridge histories but intact B outcome, so A's later marks cannot delete B's target clicks. Also score an intact target with intact history. Use the intersection of the three measurements for both streams and windows as above. Report any sign reversal. Treat results as conditional on coverage. Check earlier features against a calculation truncated at release. Repeat the real-day forward check with −2 and +2 s added to each right-tag offset separately as two common clock stresses. Neither covers arbitrary jumps. Keep [the March and travel limits](../theories/failed/next-click.md) visible. Do not infer distinct animals, direct arrivals, hearing, absence of sounds or causal order from the tag labels.

No biological test or new confidence claim. One primary diagnostic, all other contrasts are controls. Independently reconstruct the main control and verify scores. Replay with Python 3.12 and NumPy, `python3 -I experiments/paired_deletions.py PATH_TO_CLALL`.

## 24 December 2026 · Fixed target challenge after the score

The different-day result on 2,492 rows was +29.01053% with bridges and +1.23289% with adjacent gaps. The same-day result on 5,014 was +31.22325% and +2.30091%. Those comparisons also change the scale of B's outcome. Before scoring the following additional comparisons, freeze B's features, target and baseline errors at their bridge values. Change **only A's width** to adjacent, then intact, on the identical matched rows. Repeat for the post-release forward rows, with no offset stress. Same fits, weights and deletion rules. Expect the simultaneous gain to lose at least ten percentage points in both groups on substituting adjacent A. If it does not, limit the explanation to changing both measurements together. This is a post hoc challenge. It cannot upgrade the original decision.
