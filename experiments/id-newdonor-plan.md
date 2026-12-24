# Does the original train predict fragmentation on a new donor recording?

#1857 compared planted recovery by gain. #2234 described within-host
paths. #2236 used the exact same inserted template on other dates.
Here withhold the donor recording and date entirely. The existing
table and its aggregate outcomes are familiar. This tests offline
generalization of a tracker diagnostic, without independent caller
labels, novel animal claims or a new biological sample.

All 150 hosts join uniquely to original donor file and train number
in #1857's trains.csv (8,719 distinct keys). Only use source metadata
computed before insertion plus the requested gain. Use donor clicks,
not the planted laid count, which differs on 69 hosts. Do not use
host outcome fields or the gain response of the query donor in
training or prediction. Define multiple fragments as pieces > 1,
including missing trains as negatives. Keep the five gains together.

For each query hold out donor and host UTC dates in both roles.
BLE3 and BLE4 retain at least 26 and 6 same-device training donor
files respectively, on at least 9 and 4 training donor dates. All
nine SAV4 queries have no same-device training support. Exclude SAV4
entirely, count these omissions and evaluate the same 141 BLE host
insertions (85 donor trains, 60 donor files) in both models.

Use two fixed logistic fits with one coefficient per continuous
predictor, no selection. Both include intercept, indicators for
15/18/22/26 dB vs 12 dB, BLE4 vs BLE3, log original click count
and log original span (end minus start). Add only regular fraction,
log median regular interval, log(1 + drift degrees) and log(1 +
within-bin click error degrees). No absolute orientation owing to
the BLE3 tilt warning. Standardize continuous columns with training
weighted mean and population SD. Each training donor recording gets
total weight one, shared equally among host insertions then the five
levels. Minimize summed weighted logistic loss plus half the squared
norm of non-intercept coefficients. No hyperparameter search.

Use Brier loss averaged over the five gains per planting, then
plantings within donor recording, recordings within donor date and
dates equally. Also show held predictions by donor, date, recorder,
gain and equal host-date weighting. Omit each scored donor date,
donor file and host date in turn from summaries. Report training
support and date intersections. Require a loss reduction of at least
0.01 overall, a positive gain on both devices, by host date weighting
and after each omission before describing a stable improvement.
Differences reflect the selected loud train population, recording
conditions and tracker, with repeated hosts across gains, donors and
related calendar dates. No individual row significance calculation.
