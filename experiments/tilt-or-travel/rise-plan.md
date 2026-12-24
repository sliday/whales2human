# How much longer will the rise last?

2026-12-23 · @sotnik000 with OpenAI Codex · [T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· exploratory follow-up. All nine [paired series](../../theories/failed/tilt-or-travel.md#did-the-nine-paired-series-fail-because-of-competing-marks)
were recorded during rises, eight with a shorter second gap. **Exclude
the entire motivating date, 2016-05-12.** The remaining recordings
overlap [#693](../../theories/failed/depth-retrace.md) on five-second
retracing and [#1174](../../theories/failed/heard-coda-surfacing.md)
on surfacing after a recent coda. Here time an ongoing rise until it
stalls or reaches the surface layer. If acceleration predicts a longer
remaining rise it must add information beyond current speed, depth,
elapsed rise time, extrapolated time to the surface and unordered gaps.

## Split and prior knowledge

Use the seven training and five later S01 primary views from the
[original plan](plan.md), including the same release stops. Add S19A
103a (2016-04-12) to evaluation only, as in the
[third-click plan](third-plan.md). Verify the same S01, S19A and S06 v2
hashes and native sensor rates. No second view counts again. Test once
by date, never retune. Also show the 2016 subset separately. The dates
are disjoint from training and the motivating example. These are spent
recordings in one collection. Prior movements, some five-second outcomes
and the earlier papers are known. No remaining-duration score for this
rule has been inspected. No promise of different individuals or blinds.

## Decision and duration

* A is an outside label on B's tag. Use the same first three marks,
  minimum 10 ms gaps and competing-mark exclusion through mark three
  as before. No 0.8 s limit. Issue at click three. Use one decision per
  ongoing rise, earliest issue then CSV line, across all REC on the tag.
  No selection on future clicks, follow-up, or the end of a calling bout.
  Check masking later clicks. Uncertain sources, drift, filtering, echoes
  and travel times preclude a verified listener or causal interpretation.
* At time t use the median depth D and pitch P over [t−1,t) on native
  ticks starting at zero. Depth is positive down. At each integer tag
  second k from 3 onward the tag is rising when D(k) > 1 m and
  D(k−2) − D(k) >= 0.20 m. This rejects small pressure changes and
  ends at a near-surface layer or loss of upward speed. Require one
  continuous run from floor(first) through floor(third) plus the same
  rise test at exact first and third times. Require finite history
  through issue including every model input. Record the first active
  whole second of this run. No gaps in the run history.
* Target seconds from issue to the first later inactive whole second,
  capped at 60. A capped case has at least that much observed time.
  Require readings through the event or the cap. A missing end is
  unscored, never a stop. Report surface, slowdown and cap separately.
  The clock measures the remaining duration of a pressure-defined
  movement, not the rest of the dive. No later coda is required.

## Comparison fixed before scoring

At issue t let v = (D(t−2) − D(t))/2. Compare simply continuing to 1 m
at speed v, clipped to 60 s, and the pooled training median. Fit ridge
on seconds with free intercept, training population standard deviations
(constant columns zero), penalty 10 on slopes and equal training rises.
Clip predictions to [0,60]. Baseline features in order:

1. log D(t), v, (D(t−5) − D(t))/5, P(t) in radians, P(t) − P(t−2),
   log(1 + seconds since first active integer), clipped time to 1 m,
   and total absolute change in D over five one-second steps ending at t.
2. Counts of wearer-labelled and outside starts in this REC in the 10 s
   preceding A onset. Log sum of the two gaps in seconds and absolute
   contrast |q| where q = (first − second)/(first + second).
3. Add only signed q. Expect a positive slope. Each forecast knows the
   same opening length and unordered gaps. A swimmer already approaching
   the surface may simply change its speed as part of the shared dive.

Average absolute error in seconds within date then equally across dates.
Print every later forecast, losses by date, sign and omission, and
percentile limits across all ordered date resamples. Require at least
one second and 5% saving over baseline, both simple alternatives beaten,
majority of dates improved, positive slope, positive saving without the
busiest test date and when refitting without the largest training date
(earlier date breaks ties). Require greater saving than reversing the
two gaps on test with frozen fits. Compare to all within-date circular
shifts of signed q across scored rises, including identity, freezing
|q| and duration as a diagnostic of placement only. If over 10,000
combinations use 999 seeded draws (1955). Require gain above the 95th
percentile. Singletons stay. Also reverse only the order (sign) within
each date as a block, retaining each pair of gaps. Report all such
combinations. These diagnostics are not randomized experiments.

Challenge timing by rebuilding the same test with movement 10 s earlier,
keeping annotations fixed (placebo only), and at ±0.5 s. Require smaller
gain at the placebo and no sign reversal in gain for the small shifts.
Check a stricter 0.40 m drop over two seconds throughout, a 120 s cap
and selection at least 60 s apart instead of once per run. Report all
regardless of outcome. Independently reconstruct primary cases and
forecasts. Retire a failed rule. Fewer than three scored test dates,
ten test rises or both signs represented on fewer than two test dates
leaves the mechanism inconclusive even if the point forecast helps.

Replay with Python 3.14 and the same NumPy and SciPy as before:
`python3 -I experiments/tilt-or-travel/rise.py S01.csv S06_FOLDER S19A.csv`.

### Additional independence checks before scoring

The [S19A](../../SOURCES.md#s19a-retagged-deployment) Name and Unit
columns identify repeated wearers across dates even when only a sibling
tag overlaps. Refit without 114 and 119 (named overlap with test days),
then also without 106 and 061 (shared known units). Report the latter
on known evaluation units, omitting 103a with unknown wearer. These are
proxies, not proof of distinct participants. Check for full-length copies
of each scored S01 opening on sibling tags with all gaps within 2 ms
and report sibling role labels retrospectively. No use of these matches
in eligibility. No particular animal is assigned to prior start counts.
When changing the cap, change the extrapolation and prediction clip too.
Keep the first eligible decision even if later censored. For angular
and pressure history use native medians with left endpoints included,
right endpoints excluded, and integer second zero at sample zero.

### Follow the long rises to their actual end

After the first score, four of eight later rises reached the minute
limit. They accounted for every test case on 091a and 103a. The other
four were short rises on 100b. The signed slope was negative and the
planned update increased equal-date MAE by 0.4404 s. The 120 s version
also lost (0.5868 s). The 60 s spacing variant saved 0.1124 s and
the stricter threshold saved 0.0092 s. Keep the primary verdict.

Before looking beyond the planned horizons, follow each selected rise
to the first inactive sample under the same pressure rule. Require a
complete record to that point or label it missing. Repeat training
and evaluation without upper clipping of the outcome, surface estimate
or fitted prediction, keeping the zero floor. Print the actual endpoint,
elapsed rise time at issue, both errors and every uncapped test case.
Also count how many test gap orders survive independent ±2 ms
perturbations of each gap (difference strictly over 4 ms). This is
a sensitivity scale, not a measured error bound. Check the observed
timing against swapping the gaps on these cases.

As a further exploratory stress test of dependence on the split, hold out
each contributing date once across all 13 available dates (still exclude
the motivating pair). For each fold withhold the complete date, refit
from the other dates only and report baseline and updated MAE for both
the primary 60 s and uncapped targets. These folds recycle the training
dates. They cannot provide another independent test. No new rule or
choice between versions based on these checks.
