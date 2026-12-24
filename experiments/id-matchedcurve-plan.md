# Does training and query pooling mismatch explain #2197?

Local exploratory addendum. #2197 changed the query only. The median
lost one hit at matched volume on unchanged data and reduced missing
issues under substitution while raising enrolled errors. Both outcomes
are known. Do not select among estimators or thresholds.

Cross two choices for training and gallery together (mean or pointwise
median) with both choices independently for the query. Use #2197 fixed
curves, .80 gate, original folds, features and weights. Refit the
scaler and verifier on each training representation with the same held
date and name excluded. Require both mean-training decisions to agree
with #2197. No substitution during training.

Primary on unchanged data. Within each date and exclusion cap all four
methods at the minimum of their accepted masses, independently keeping
highest accepted scores and splitting exact ties proportionally.
Show raw .80 outcomes too. Report missing issues, enrolled hits and
wrong names by date and overall. Compare changing training to median
under each query. A specific mismatch explanation requires the
improvement in total errors (missing plus enrolled wrong) to be greater
for median than mean queries overall and after removing each day.
Require matched median/median to have no more errors of either kind
and no fewer hits than mean/mean before calling it a useful repair.
An interaction alone does not establish a mechanism.

Secondary: repeat on the #2193 substitutions with #2197 reciprocal
variant weights per clip and exclusion. No claims of independent
validation or actual attribution errors.
