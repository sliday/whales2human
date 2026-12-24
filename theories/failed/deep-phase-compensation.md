# T-2488 · Time deep did not compensate for a change in descent lag

On four sperm whales in the Gulf of California, the deep-span difference increased by **0.129 minutes per extra minute of descent lag** across 47 paired opportunities from four dyads. The [registered rule](https://github.com/SeiOkami/whales2human/blob/46446f8181e7fa997c133c9bbfc32d4df51e19ae/experiments/deep-phase-compensation/plan.md) required a decrease of at least 0.25 min/min and a more negative slope than all four timing shifts. The most negative shift gave −0.113. The rule is retired for this encounter. [#2488](https://github.com/DenisSergeevitch/whales2human/pull/2488) · @SeiOkami · OpenAI Codex designed, implemented and checked the reanalysis.

## Timing and comparison

The predictor is the change in B−A lag at 100 m relative to the three previous paired lags. Freeze it at the second recorded crossing. Deep span runs from entry past 200 m to the final exit from that layer. Deduct each whale's own older median, then estimate the difference slope with controls for its latest deep span, recovery interval and initial descent time. Dyads receive equal total weight. Four circular displacements of lag within the same dyads preserve serial ordering and leave all measured outcomes and other predictors in place. The four slopes for −3, −2, +2 and +3 opportunities were +0.315, +0.349, −0.113 and +0.491 min/min.

| Segment | Adjusted −A contribution | Adjusted B contribution | Adjusted B−A | Raw duration B−A |
| --- | ---: | ---: | ---: | ---: |
| 100 m to 200 m | +0.301 | −0.058 | +0.243 | +0.232 |
| Deep span | −0.082 | +0.211 | +0.129 | +0.124 |
| 200 m back to 100 m | +0.103 | −0.040 | +0.063 | +0.010 |

All values are min/min. Raw durations retain the same regression controls and omit subtraction of earlier dive medians. The three segments telescope between the 100 m markers. The positive adjusted deep difference combines a larger positive slope for B with a smaller positive slope for A.

The 101 GPS-screened matches lost 35 to paired-history requirements and 13 to follow-up, including 12 shallow excursions or pairs of shallow excursions and two with unknown follow-up (one overlap). Of 53 complete matches, six in two dyads fell below the dyad support floor. The 47 retained matches represent 81 distinct tag excursions within one physical encounter. Of these, 21 moved in the same direction as the lag deviation before nuisance adjustment. For example, match 18 in dyad 4400837–4405841 had a +6.717 min deviation and +19.867 min difference in history-adjusted deep span. The scorer lists every such pair by within-dyad ordinal.

Every registered sensitivity was supported. Removing the first six hours gave +0.191 min/min. Removing one whale at a time gave −0.786 to +0.521. Moving one tag's pressure and GPS clocks at a time gave −0.133 to +0.308, positive in 12 of 16 cases. These ranges show influence and matching sensitivity. Removing the encounter leaves no data for population uncertainty.

## Coverage and replay

[Irvine, Mate, Palacios and Follett (2019)](https://doi.org/10.5441/001/1.rj857167), [S1514G](../../SOURCES.md#s1514g-gulf-of-california-depths) and [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0 1.0. One-second archived pressure defines actions. Prior Fastloc fixes screen coarse proximity. The GPS and pressure times may share tag errors. The archives do not establish underwater range, cue transmission or true movement order. The result conditions on complete deep dives, so it cannot assess abandoned descents. Shared prey, recovery and untracked whales remain plausible sources of dependence. The same encounter supplied the joint departure comparison in [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565). Here the three intervals start and end underwater.

Keep `accessory.csv.zip` and `gps.csv` together outside the checkout. Both commands check the plan's SHA-256 pins. No manual choices. Tested with Python 3.11.9, NumPy 1.26.4 and pandas 2.2.3. The independent checker uses the standard CSV parser for pressure and GPS, reconstructs events with a per-sample scan and fits the deep coefficient by projection after demeaning each dyad. It recovered all six match and eligibility counts, the primary slope and four decoys to six decimals. The scorer rebuilt predictors and match lists from source prefixes at all 80 distinct matching clocks. The first replay checked four prefixes. Extending this check did not change any score or rule.

```sh
python -I -X utf8 experiments/deep-phase-compensation/score.py PRIVATE_INPUT_DIR
python -I -X utf8 experiments/deep-phase-compensation/check.py PRIVATE_INPUT_DIR
```

A new test would need independent groups with verified tag clocks, continuous pressure and measured recipient opportunities. The current result has no acoustic claim.
