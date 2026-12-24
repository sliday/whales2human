# Post hoc diagnostic of temporal specificity

Primary results in 801217912, including the negative lag slopes and
small improvements over within-file permutation, are known. Compare
the chosen lag with a mirror and a longer lag. Future audio serves
only as an offline diagnostic. The original population and permutation
control remain unchanged in the primary report.

Use #2266 seconds with all of t−4, t−2, t and t+2 within the same
file. Drop first four and last two complete seconds per file on both
training and test panels. Keep clipping. Predict any worksheet entry
at t as before. Fit four models per source on this common support:
current gap alone, or current gap plus one of t−2, t+2 and t−4.
Use source population means and SDs (one if constant) and unweighted
summed logistic loss plus half squared slope norm, unpenalized
intercept. No other lags, learner selection or target adaptation.

Call the t−2 association temporally specific only if Brier is strictly
lower than all three comparisons in both transfers and every test
date-group omission with at least 100 seconds. Report slopes, groups,
equal-file and equal-day means, sensitivity, unmarked alerts at .5,
and dense seconds with over twelve entries. The mirror can share
longer recording conditions and annotation structure. Its use cannot
establish directionality of communication or animal memory.
