# Does a median query curve resist a single misplaced pulse?

Exploratory follow-up on known data. #1399 and #1754 used reference
medians of strongest lags. A median of peak locations or of pairwise
similarities does not determine the peak of a pointwise median.
#2193 measured cross-row perturbations and #2195 vetoed decisions
unstable to deleting a mark, losing to a score ranking at equal volume.
Here change only the full query representation. No veto or tuning.

## One fixed transformation

Use all #2144 block_base single exclusions (190 missing and 393 enrolled)
and separately every #2193 block_one substitution. Verify the mean-curve
predictions against both tables. At each integer lag 89–220 take the
median across all available mark curves of the absolute autocorrelation
after centering and dividing by zero-lag energy, zero for silence.
Average the two central values for even counts. Only then take the
earliest maximum location and the same 30 bin maxima. Leave timing,
training observations, reference aggregation, query eligibility and the
unique top >=.80 rule unchanged. This may mismatch the training scale.
No other robust estimator, refit or cutoff.

## Decision and sensitivity

Use unit weight for each original clip and exclusion. For substitutions
assign each such unit uniformly over all its admissible variants.
Show the original and median at .80. Separately within date and exclusion
pool missing and enrolled, cap both methods at the lower issued mass,
retaining highest respective scores among accepted answers and splitting
boundary ties proportionally. This diagnostic requires a whole batch.
Show weighted false issues for excluded names, correct and wrong enrolled
answers, and donor-label issues. Count loss of correct names to refusal
or wrong name and new wrong answers relative to the mean on both panels.
On the stress panel also show changes versus the intact decision under
each method on the same eligible clips. Reuse #2193 distinct donor rule.

Call protection supported only if at equal volume the median reduces
missing false issues strictly on substituted queries overall and after
deleting each contributing date, without reducing correct hits or
increasing enrolled errors overall. On intact data require no more
missing or enrolled errors and no fewer hits overall at matched volume.
Show all dates separately, raw opportunities and number of differing
folds. These dependent comparisons use known catalogue labels with
possible acoustic circularity and future gallery days. They cannot
establish natural corruption rates or independent animal identity.
