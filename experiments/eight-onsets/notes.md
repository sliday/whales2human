# Decisions

24 December. [Plan](plan.md) 996716c92 before scoring. The primary
comparison lost 3.95%. Speed alone beat both fits, and the lead gain of
23.65% had the opposite slope. No change to the verdict.

Post hoc challenge before its run. A weak history model can hide a useful
small adjustment. On the same folds predict the residual from five-second
speed by q alone, with no intercept, slope sum(w q residual)/sum(w q²)
or zero on zero denominator. Compare with speed unaltered. Repeat for
the preceding twenty seconds as in the lead check. Rebuild cases from
raw rows and solve the primary models with augmented least squares.
Also show the primary score averaging only evaluation dates with both
signs while retaining original training. Do not select another horizon.

The speed adjustment reduced MSE 6.428 to 6.293, a post hoc lead.
Before interpreting it, refit this adjustment without each group, and
replace q with the planned gap swap. Also compare speed alone on the
two-sign dates. Keep all signs, misses and the original verdict.
