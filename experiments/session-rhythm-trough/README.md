# T-1762 · A five-click rhythm trough held in Watkins and failed in EC1

2026-12-24 · @SeiOkami with OpenAI Codex · [#2435](https://github.com/DenisSergeevitch/whales2human/pull/2435) · exploratory

The gap between the two proposed forms was **25.17 percentage points more occupied than the weaker form band** after averaging across EC1 dates. The historical Watkins sample had a **13.05-point depletion** by the same rule. The proposed five-point trough failed in EC1 and held in Watkins. Clan membership is unknown in Watkins. The contrast there was smaller when codas of similar total spans were compared.

## Comparison

[T-1762](../../theories/current/rhythm-universals.md) found that a smooth cloud could explain much of the resemblance between oceans. Here, a single unimodal distribution of the log ratio of the first two gap lengths to the last two predicts no local trough across the three fixed equal-width bands. The [initial plan](https://github.com/SeiOkami/whales2human/blob/71187e8112f21da688da0279cfb88cb53cbd1aa2/experiments/session-rhythm-trough/plan.md) and [pre-score explanation correction](https://github.com/SeiOkami/whales2human/commit/dae3618cb2000d6825d2ab4aacf69d5ed1fcce63) preserve the bands and all decision rules. The correction explains that .64 is twice the rounded half-log of 1.883. Native classifications use the scored bands and do not use published coda types.

For each date × Unit or date × repertoire compute the weaker shoulder minus the middle, divided by all eligible codas. Average strata within dates and dates within each archive. The interval resamples ISO week blocks. Each date carries equal weight regardless of its call count. Assignment is to the group reported in the catalogue and the timing clock ends at the last marked click.

| Archive | Calls / strata / dates / weeks | Left / middle / right / outside | Within-date trough, points (95% interval) | Same calls pooled, points | Positive / tied / negative dates |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 EC1 | 4,878 / 54 / 50 / 32 | 359 / 1,007 / 1,554 / 1,958 | −25.17 (−32.66, −17.39) | −13.28 | 6 / 1 / 43 |
| S19 Watkins CAR ≤1995 | 1,269 / 13 / 13 / 12 | 229 / 26 / 604 / 410 | +13.05 (+7.22, +19.70) | +16.00 | 11 / 1 / 1 |

Separately averaged shoulder-minus-middle margins were −21.98 and −5.00 points in EC1, and +16.76 and +43.06 in Watkins. The weaker shoulder varied across strata, so the minimum of these two averages differs from the primary estimate. The largest EC1 shortfall was −80 points on 2016-04-24. Watkins was negative on 1995-04-27 (−3.70 points) and tied on 1981-11-23. The scorer prints all date-level scores and each stratum's four counts and weaker shoulder.

## Checks

- Planting a 15-point valley passed on 200/200 EC1 and 199/200 Watkins samples with the same stratum sizes. The flat and changing single-shoulder controls each passed 0/200 in both archives. This checks sensitivity to a clear valley rather than power at five points.
- Leaving out one date, week or group at a time gives ranges of −27.64 to −21.83 points in EC1 and +11.28 to +14.45 in Watkins. Restoring near copies gives −25.56 and +13.26. Rounding gaps or arrival marks on the five planned one-ms grids gives −25.23 to −25.08 and +12.64 to +13.03.
- The three descriptive span bins (<.80 s, .80–<1.20 s, ≥1.20 s) give −43.28, −2.37 and 0.00 points in EC1 (35, 19 and 13 dates) and +2.74, +3.70 and 0.00 in Watkins (5, 8 and 5 dates). The minimum 20-coda stratum rule was reapplied, changing the included dates and groups. These checks leave duration and sampling as plausible explanations for the contrast.
- EC1 retained 5,692 of 8,719 rows before duplicate screening. The screen removed 380 potentially repeated records and the stratum floor removed 434. Watkins retained 1,296 of 32,286 S19 rows before those screens, which removed 10 and 17. Near copies can be true repeats. The original totals include rows from other regions or clans, other periods and other click counts.

## Reproducing the sensitivity checks

An [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2435#pullrequestreview-6494556992) matched the native estimates and both archive decisions. Its week intervals were −32.39 to −17.65 points for EC1 and +7.25 to +19.47 for Watkins. The plan fixes the seed but leaves the draw order unspecified. For each archive the scorer starts a fresh Python `Random(176265)` and uses `choices` on ISO weeks in chronological order. Each selected week contributes all its dates with multiplicity. The separate native check reproduces that draw sequence.

Calibration starts a fresh `Random(176266)` per archive. One stream supplies both simulated categories and week resamples across the planted, flat and changing-shoulder settings, in that order. In 200 trials per setting both calculations gave 200, 0 and 0 passes in EC1. In Watkins the scorer gave 199, 0 and 0, and the recount gave 200, 0 and 1. Both met the calibration criteria.

The scorer keeps membership fixed and uses decimal half-up rounding at 1 ms. It rounds gaps directly in one check. In the other four it sets the first click to 0, 0.25, 0.50 or 0.75 ms, accumulates the original gaps, rounds all five arrival marks including the first, then takes successive differences. The recount found upper endpoints of −25.13 and +13.05 points, compared with −25.08 and +13.03 here. The lower endpoints agreed. The cause of the small difference remains unresolved. Every variant preserved the sign in each archive.

## Reproduce

Use [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` from Sharma et al., Project CETI and DSWP, and [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) `IDcallR_SpermWhaleCodas.csv` v2 from Hersh et al. and the Watkins/WHOI archive. Retrieve originals using the ledger links and substitute local paths. Each command checks the full source hash against the [plan](plan.md). Separate table terms are unclear and source rows are kept outside the repository. No source material is bundled.

```sh
python -I -X utf8 experiments/session-rhythm-trough/score.py --dominica PATH --idcall PATH
python -I -X utf8 experiments/session-rhythm-trough/check.py --dominica PATH --idcall PATH
```

The independent calculation parses both tables separately, compares exact fractional gaps for duplicate detection, classifies with the logarithm and recomputes the week intervals. It matched every native stratum's counts and both native estimates and intervals to within 1e−12 on the score scale. The check prints the four counts and digest of all strata per archive. The expected digest prefixes are `c5ee203c2412` (EC1) and `badc1cb31311` (Watkins).

Both catalogues are spent. The EC1 observations repeat rows in S28V and modern S19, and old Watkins observations are also in S28V. This comparison shows what the marked repertoires can support after grouping by date. Multiple callers on one day, repeated whales, mark selection and recording periods can still change the apparent shape. The next deciding observation is the same contrast within independently marked, caller-resolved sessions with both rhythm forms and comparable span coverage.
