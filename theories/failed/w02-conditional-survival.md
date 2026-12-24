# T-1973 · Does tempo improve a return-time forecast?

**Inconclusive under the frozen practical rule.** On the same 45 W02 caller trips, adding the fast-opening flag to an elapsed-underwater-time and pre-call-speed survival forecast improved equal-date integrated Brier score from **0.0479998 to 0.0298238** (gain **+0.0181760**). The plan required at least +0.020, positive gains on five of seven dates, and a positive average after every date deletion. The date condition passed (**7/7**), and each leave-one-date-out mean remained positive (**+0.014642 to +0.020483**), but the gain missed the predeclared magnitude by 0.001824. This is an exploratory reanalysis of already-seen outcomes, not a new or blind test.

## What was compared

At click five of the first eligible call per excursion, model the time until the tag wearer begins a five-second visit at 10 m or shallower. Returns starting before 1,200 s are events; trips without a return by 1,200 s are administratively right-censored there. The source gate supplies 1,205 s of depth after the cue, enough to confirm every return start before the horizon. The two Weibull accelerated-failure-time models used exactly the same rows and leave-one-recording-date-out folds. Both included time already underwater at the cue (with a lower-bound flag if its start was outside the record) and vertical speed measured 6 to 1 s before the first click. The second added only the W02 fast-opening flag. Probabilities at 5, 10, 15 and 20 minutes were scored by Brier loss, averaging rows within date and then dates equally.

There were 24 returns before 20 minutes and 21 censored trips. No row had a left-censored phase start. Date-level gains were positive on all seven dates: +0.004335 (16 Apr 2014), +0.016232 (24 Apr), +0.026930 (29 Apr), +0.023142 (2 Mar 2015), +0.011750 (19 Mar), +0.039378 (26 Mar), and +0.005465 (31 Mar). Removing the two previously questioned caller rows 2100 and 2152 left a gain of +0.017753. The independent checker reconstructed the same 45 event/censor labels and matched primary and date-level IBS values within the planned 0.000001 tolerance.

## Where the forecast gained and missed

The Brier scores below give each recording date equal weight. The miss counts are numbers of observed returns for which the model assigned at least 0.5 probability to remaining underwater at that horizon. The replay lists all 45 rows and their four outcomes, including the row and horizon of every event miss.

| Horizon (min) | Baseline Brier | With tempo | Gain | Observed returns | Baseline misses | Tempo misses |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 0.084516 | 0.052179 | +0.032337 | 21 | 4 | 2 |
| 10 | 0.057828 | 0.026547 | +0.031282 | 22 | 2 | 1 |
| 15 | 0.024235 | 0.020062 | +0.004173 | 24 | 1 | 1 |
| 20 | 0.025419 | 0.020508 | +0.004912 | 24 | 1 | 1 |

Most of the Brier gain came at 5 and 10 minutes. At 15 and 20 minutes, the tempo model corrected one miss on 26 March 2015 and introduced one on 2 March 2015. At 20 minutes the latter caller returned despite the tempo model assigning a 0.675 probability of remaining underwater, up from 0.000151 in the baseline.

With the original folds and predictions fixed, omitting **31 March 2015** removes that date’s 12 rows, including the shared-dive tag views, from evaluation and leaves a gain of **+0.020295** over 33 rows on six dates. **26 March 2015** had the largest influence on the mean. Omitting that date's 10 rows lowers the gain to **+0.014642**, a change of −0.003534. The full frozen comparison still falls below its practical threshold.

## Post-score sensitivity to depth at click five

The frozen baseline used vertical speed and elapsed dive time. Following [review](https://github.com/DenisSergeevitch/whales2human/pull/1973#pullrequestreview-6488405926), add the natural log of the trailing-median depth in metres at click five to both models, standardized on the training rows of each fold. The 45 trips, held dates, targets and fitting procedure stay the same. The depth-augmented baseline scores **0.026714**, better than **0.029824** for the frozen tempo model. Adding tempo on top of depth scores **0.020927**, a gain of **+0.005786** over the depth-augmented baseline. The gain is **−0.002570 on 24 April 2014**, and removing **2 March 2015** from evaluation leaves **−0.000091** with the depth-adjusted predictions fixed. The original gain may partly reflect the caller's depth at click five. This sensitivity leaves the frozen verdict inconclusive.

## Limits and next test

W02's original binary score was 42/45 for sound and 43/45 for earlier descent. The new score adjusts for time underwater and speed, but it uses the same seven dates and repeated tagged whales; the small, date-grouped sample does not provide a biological replication or a listener test. The two same-dive views on 31 March share a date fold and therefore receive only that date's weight. This result does not meet the planned practical-support threshold and does not overturn W02's movement rival. A decisive test needs new continuous deployments with independently identified callers, complete dive-onset history and return follow-up.

Plan: [`experiments/w02-conditional-return-plan.md`](../../experiments/w02-conditional-return-plan.md), first commit `a5a0d6d400020a6534374334dd813ecc8d57843b`. Replay: [W02 conditional return survival](../../experiments/README.md#t-1973--w02-conditional-return-survival). Source terms and versions: [S01](../../SOURCES.md#s01-dominica-dialogues), [S06](../../SOURCES.md#s06-depth-and-posture). @SeiOkami · [#1973](https://github.com/DenisSergeevitch/whales2human/pull/1973).
