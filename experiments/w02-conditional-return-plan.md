# W02 - Does opening tempo improve a conditional return-survival forecast?

## Question and closest results

At the fifth click of the first eligible wearer call in an excursion, does a fast opening (<0.500 s from click one to click five) improve prediction of that wearer's return to 10 m or shallower during the next 20 minutes, after accounting for elapsed time already underwater and pre-call vertical speed? This is a same-whale return-time forecast; it does not identify a listener or establish what the call means.

The closest result is W02 in [discoveries/dive.md](../discoveries/dive.md): its 20-minute binary forecast gets 42/45 trips right, while earlier descent gets 43/45; the first-to-fifth-click rule was chosen on these same seven dates. [#802](https://github.com/DenisSergeevitch/whales2human/pull/802) reweights the same 45 binary outcomes by date. [#876](https://github.com/DenisSergeevitch/whales2human/pull/876) checks the same binary endpoint on six other already-scored dates. Neither reports survival-time prediction conditional on dive phase and speed. [#1499](https://github.com/DenisSergeevitch/whales2human/pull/1499) finds no new eligible calls at the end of the guarded records. The discriminating observation here is whether adding tempo improves held-date survival probabilities at 5, 10, 15 and 20 minutes after conditioning on time underwater at the cue and the same pre-call speed.

All outcomes are reused and already seen. This is an exploratory correction/reanalysis, not a blind test or biological replication.

## Fixed cohort, source and clock

Use exactly the 45 rows in [experiments/dive-events.csv](dive-events.csv), with no replacements: first eligible wearer call per excursion, click five deeper than 10 m, same W02 duplicate and conflicting-click exclusions, and at least 1,205 seconds of valid S06 follow-up. Units are calls nested in 12 tags and seven recording dates: 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. Date is the outer fold and summary unit; all same-date views stay together. Dates/recorder groups are not independent animals: W02 has repeated wearers across dates and shared dives across two tag views on 31 March.

S01 dialogue source: pinned Sharma et al. 2024 release, `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (CC BY 4.0 article; no source rows will be redistributed). S06: Jacobs et al. 2024 v2, pressure `p` and `fs` from the 12 files pinned in `experiments/inputs.sha256`: `sw14_106a` 22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c; `sw14_106b` 88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae; `sw14_114b` f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6; `sw14_119a` 1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48; `sw14_119b` 782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e; `sw15_061b` 3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861; `sw15_078a` d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c; `sw15_078b` d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef; `sw15_078c` 88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704; `sw15_085a` 4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc; `sw15_090a` 3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371; `sw15_090b` 277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8. S06 v2 terms are CC BY 4.0. Only aggregate derived measures will be published.

Use the W02 clock rule: `t5 = TsTo + ICI1 + ICI2 + ICI3 + ICI4`; floor `10*t5` to the 10-Hz sample. Recreate depth as in `experiments/dive.py`: replace raw sample zero by sample one, take trailing five-sample median, shift the centered median two samples right and mark the first four results missing. The W02 50-consecutive-sample shallow visit is depth <=10 m. No acoustic propagation or listener clock is asserted.

## Outcome and covariates fixed before scoring

For each row, event time is seconds from click five to the first start of 50 consecutive depth samples <=10 m. A visit beginning at offset `<1200.0 s` is an observed return. If none begins before 1200 s, set time to 1200 s and right-censor there. A start at exactly 1200 s is censored, matching W02's strict `visits[:12000]` rule. The 1,205-s gate observes the complete 50-sample confirmation for every possible start before 1200 s. Thus administrative censoring is fixed at 20 minutes and no prediction beyond 20 minutes is evaluated.

The baseline covariates, available by click five, are:

1. **Time already underwater:** seconds since the start of the current deep spell, where its start is the first sample >10 m after the latest preceding qualifying 50-sample shallow visit. If there is no such preceding visit in the available file, retain the row using time from the first valid pressure sample as a lower bound and add a left-censored-phase indicator. Do not use future depth to set this value.
2. **Pre-call vertical speed:** `(depth(t_first_click - 1 s) - depth(t_first_click - 6 s))/5 s`, the W02 movement window, in m/s. Pressure increase is descent.

Tempo is `1` when the first four gaps sum to `<0.500 s`, else `0`. Do not drop rows because their phase start is left-censored; report their number and give the lower-bound sensitivity explicitly. If any of the 45 rows lacks valid decision-time movement or the full 1,205 s, stop and report the mismatch before modeling; do not substitute another call.

## Frozen models and score

Fit a two-parameter Weibull accelerated-failure-time model by maximum likelihood with administrative right censoring at 1,200 s. Both models use the same rows, folds, objective and optimizer. B0 uses an intercept, training-standardized log1p(time-underwater in minutes), left-censored-phase indicator, and training-standardized pre-call vertical speed. B1 adds the binary fast-tempo indicator. Standardization means and SDs come from the six training dates only; an SD of zero is set to one. Fit each fold with deterministic L-BFGS-B, start slopes at zero and log-shape at zero, bounds `[-8,8]` on coefficients and `[-3,3]` on log-shape, and minimize the negative total censored log-likelihood plus `0.125 * sum(slope^2)` (fixed Gaussian ridge penalty; intercept and log-shape unpenalized). No feature, penalty, shape or optimizer tuning after scoring.

Use leave-one-date-out prediction: fit on six dates and predict every row of the seventh, then repeat for all seven. At each horizon `h` in `{300,600,900,1200}` seconds, target `Y=1` when no shallow visit starts before `h`, otherwise `Y=0`. From the fitted survival probability `S(h|x)`, compute squared Brier error. A date's IBS is the arithmetic mean across its rows and four horizons; primary IBS is the equal-date mean of seven date IBS values. The incremental tempo gain is `IBS(B0) - IBS(B1)`; positive favors tempo. Report exact B0/B1 IBS and their difference, per-date deltas, all 45 row predictions/outcomes/misses, and the range of the seven leave-one-date-out arithmetic means after omitting one date. No row-level p-value or individual-level CI will be claimed. Practical support requires gain >=0.020 Brier units, positive gain on at least five of seven dates, and a positive mean after every single-date deletion. If gain <=0, label no incremental support; any other result is inconclusive. Movement is already in both models; no causal inference follows.

Keep all same-date or shared-dive views in one outer fold; do not split tags from a date. The date is the independent score unit: average all row losses within each date before averaging dates, so multiple tag views or the two documented shared-dive pairs on 31 March do not multiply the date's weight. Report the 31 March leave-out result explicitly. Also report a sensitivity excluding the two published possible caller-mismatch rows 2100 and 2152, without refitting any cutoff or changing the primary cohort. Report the largest date's influence. The tiny seven-date sample and repeated whales limit inference even if the practical rule passes.

## Reproduction and adverse result

After the verified Draft authorization, reconstruct and score once with:

```sh
python -I experiments/w02_conditional_return.py --dialogues FILE --tags DIR
python -IB experiments/w02_conditional_return_check.py --dialogues FILE --tags DIR
```

The first command must verify all pinned input hashes and the 45 existing W02 decisions, then print event/censor counts, phase-left-censor counts, fold/date denominators, each horizon's Brier scores, all event misses, and grouped/date-deletion sensitivities. The second implementation must independently reconstruct the 45 event/censor times and reproduce model predictions, all Brier values and deltas to 1e-6. Any mismatch is a calculation error to resolve before interpretation. No scoring, outcomes beyond the already published 20-minute summaries, code or non-plan files are part of this first commit.

The adverse result is no gain over elapsed dive time plus movement, or an apparent gain that misses any frozen practical support condition. Even a positive exploratory result cannot establish independent prediction on new whales, listener response or meaning; the next test is continuous synchronized deployments with independently identified callers and complete return follow-up on new encounters.
