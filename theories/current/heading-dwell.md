# T01 · Can an outside opening forecast when an ongoing turn ends?

2026-12-23 · @SeiOkami with OpenAI Codex · [#2274](https://github.com/DenisSergeevitch/whales2human/pull/2274) · [Plan](../../experiments/heading-dwell/plan.md) · [Replay](../../experiments/README.md#heading-dwell-during-an-ongoing-turn)

**Inconclusive.** The test found ten eligible ongoing turns on four reused Dominica dates. One settled into a stable heading. Only one of the seven earlier dates and none of the five later dates had enough cases, cue contrast and outcomes. The rule required three dates in each panel.

## What was compared

Compare a forecast from the wearer's turn history, posture, depth and marked activity with the same forecast given the first-to-third click span of a marked nonfocal coda on its recorder. Forecast 1 to less than 1.5 s after click one. The tag must still be turning in the same direction it had for at least three seconds before the first mark. A dwell requires at least three seconds of low absolute heading rate. A reversal, a new sweep and a posture or depth exit are separate outcomes. This endpoint differs from the earlier [reversal test](../failed/turn-reversal.md), [rotation lull](stillness.md), [roll speed](../failed/coda-roll.md) and [vertical speed](../failed/vertical-braking.md) tests.

Read [S19A](../../SOURCES.md#s19a-retagged-deployment) arrivals on each tag's [S06](../../SOURCES.md#s06-depth-and-posture) file clock, with [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) attachment boundaries and the archived [compass repair](../../discoveries/compass-repair.md) on 114b and 119b. Of 2,861 rows across 12 dates, 989 failed role eligibility, 38 lacked a qualifying prefix, 971 had competing marks before issue, 38 lacked eligible history, 812 did not have an eligible ongoing sweep, and three repeated an already accepted sweep. No eligible issue lacked follow-up.

## Results

| Tag | Compact / all | Dwell | Reversal | New sweep | Exit | No transition | History Brier | With span |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b | 1 / 7 | 1 | 3 | 2 | 0 | 1 | .140100 | .140100 |
| 090b | 0 / 1 | 0 | 0 | 0 | 1 | 0 | .000100 | .000100 |
| 100b | 0 / 1 | 0 | 0 | 0 | 0 | 1 | .002528 | .006268 |
| 115b | 1 / 1 | 0 | 0 | 0 | 0 | 1 | .011642 | .007227 |
| **Earlier, equal date weights** | **1 / 8** | **1** | | | | | **.070100** | **.070100** |
| **Later, equal date weights** | **1 / 2** | **0** | | | | | **.007085** | **.006748** |

The planned constant, the clipped dwell frequency in each training fold, scored .080254 earlier and .015625 later with equal date weights. Both models had lower loss than the constant in each panel.

After applying the wearer exclusion, all seven 061b forecasts trained only on 090b's one case, which had no dwell. Both models gave all seven forecasts .01, the probability floor. That includes the sole dwell, which followed a spread opening and started 4.5 s after issue. Both models also hit .01 for the single 090b forecast trained on 061b. Every possible earlier within-role rotation kept those eight forecasts at the floor, so all 199 planned draws gave the same zero gain. These folds leave the span's informativeness unresolved. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2274#pullrequestreview-6489263370)

The two later predictions moved in opposite directions and both outcomes were negative. A date bootstrap for their mean Brier gain of +.000337 spans −.003740 to +.004415. The full earlier slope was +.0221 per training standard deviation of log span, opposite to the prediction. The within-role contrast subset left three cases on one date and no eligible train-and-test split. Omitting 061b removed the only dwell. Omitting the compass-flagged tags changed none of the primary cases.

Shifting the sensor join by −0.5 or +0.5 s gave 12 or eight eligible bouts, respectively. On the +0.5 s shift no earlier date could be scored after excluding the matching wearer groups. The −12 s backward test had one case in common with the primary run and could not support a comparison on shared rows. The only primary occurrence open to the planned alternate-tag audit was on 090b. It had no reciprocal wearer link, including under the shifted-offset decoys. An assigned local role and a movement clock on that tag leave the direct arrival and the animal's receipt unresolved.

A separate program rebuilt eligibility, movement and source-context features from the original inputs and reproduced the ten cases, all endpoint labels and all forecasts and losses to 10⁻¹⁰. The scorer also checked that truncating the inputs at decision time leaves the features unchanged. Both calculations use the same recordings and published compass repair. The smallest useful next sample is several synchronized paired deployments with independent source attribution, reliable heading data, and both opening speeds and dwell outcomes during established turns. These ten cases do not separate a tagged orientation change after the marked sound from a turn ending as part of ongoing behavior.
