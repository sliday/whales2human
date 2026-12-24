# Additional diagnostics after the primary score, 2026-12-23

Primary gain −0.014691. Only 12 windows could change and sw061b line 363 stands out. It has O=0 against Q=.68 and a dive probability moving from .258 to .789 on a negative. The 1200 s sensitivity gained .016898 but with no negative slopes. No new test set.

Check the full and spaced fits independently by fixed-curvature logistic iteration and another reconstruction of Q. After seeing these outcomes also report the following, without changing the decision.

- How much of the date-equal loss increase comes from line 363 alone with predictions fixed? Refit all folds without that row as an influence check only.
- Fit M+Q+O instead of M+Q+(O−Q) on all rows. Same span of predictors, different ridge penalty. Check whether the sign of the gain depends on this choice.
- Compare to training mean prevalence averaged equally over training dates. This checks model calibration against a simple forecast.
- Show the count and outcomes by O for 0<Q<1. Tabulate the number of such windows left by spacing. No subgroup fitting.
