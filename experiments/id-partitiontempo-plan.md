# Does temporal structure improve selection of acoustic partitions?

Exploratory after [#2167](https://github.com/DenisSergeevitch/whales2human/pull/2167)
and [#2172](https://github.com/DenisSergeevitch/whales2human/pull/2172).
Earlier #1561 and #2163 compared assignments. Here keep the acoustic
split fixed and ask which proposals to retain after all seven supplied
marks. The 67 S07 components and previous scores are familiar.
No localization or inference of identity.

Train separately on all 146 S04 and 391 Remote unclipped #2167 examples.
Use #2190 original chronological spectral masks, reconstruct sorted marks
as there, and use #2172 S07 times and masks unchanged. Predict exact
spectral row agreement (zero for one or 3+ rows). Same file-balanced
penalized logistic fit as #2167 in each source, standardizing there only.
Verify acoustic scores against #2172 before comparing. No true grouping,
filename, date or label features. No test tuning.

- A uses the four #2167 features.
- T uses mean, population SD and minimum of six log gaps in seconds.
- O uses smaller proposed group size, adjacent switch count and absolute
  difference in mean chronological rank between proposed groups.
- W uses pooled within-group sum of squared deviations of log gaps
  from each group's mean divided by five, absolute difference between
  mean log gaps (zero for a singleton split), and absolute difference
  between group spans divided by the total span.

Compare A, T, A+O, A+T and full A+T+O+W. Permute the mapping of mask
bits to chronological ranks independently per test component 999 times
(default_rng 2167, #2172 decisions file order, same draws for both fits).
Keep sizes, A, times, true credit and the proposed split for evaluation
fixed. Recompute O and W only in the full score. This is a diagnostic
of reliance on temporal alignment, with no exchangeability claim.

Match each #2172 gate's total proposals (26 S04, 18 Remote) globally
and separately within dates at their gate counts. Fractional inclusion
at boundary ties. Report correct, false single-row splits, wrong doubles,
3+ errors, missed exact opportunities, dates and global reranking after
dropping each date at the remaining gate count. Show per-case decisions.
Require in each fit at least one more exact selection than A, A+O and
A+T globally and within-date pooled, no increase in single-row errors
vs A, positive global gain over A after every date omission and global
correct count strictly above the shuffled 95th percentile. Report
failures. Same dates and components recur across comparisons.
