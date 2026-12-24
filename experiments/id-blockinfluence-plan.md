# Does one gallery recording drive false assignments across exclusions?

Exploratory on known [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
block_base outcomes. #1729 perturbed query coloration. #2130 removed
whole dates for another classifier, #2142 gated short histories and
#2145 required two reference-day votes. #2141 removed shared components
touching hidden names and thinned one label. Here exhaustively remove
each single transitive PCM component, one at a time, without selecting
a deletion for deployment.

Reuse the 15 single omissions of #2144. Require the exact 583 baseline
decisions with six entire held dates and earlier and later training
dates. Keep the .80 unique-winner rule. For each distinct remaining
gallery component, drop all its remaining clips from training and the
gallery and refit the full verifier. Record lost candidates or loss
of a cross-date pair class as unsupported and exclude those deletions
from comparisons. Separate deletions reducing the number of supporting
dates for any remaining name from those preserving every name-day cell.
For a control, reuse the intact pair model and refresh only the
gallery after each same deletion. The primary comparison refits.

Record baseline calls, supported removals, every transition and its
denominator. Summarize lost and gained correct answers, newly issued
and withdrawn missing-name errors, changes between false names,
and changes in errors on enrolled clips. Count distinct affected trials
and query clips and repeated transitions across deletions separately.
For the date-preserving and date-losing strata, report each component,
gallery day and query date. For lost hits, withdrawn and new missing
issues report the largest one and five component shares and the largest
gallery-day share of transitions. Include opportunity counts, maxima
and totals. Also recompute concentrations dropping each query date's
results. A single-component concentration claim requires at least
half of transitions of that kind attributable to the same component
in the date-preserving refits overall and after every query-date
omission with support on at least two query dates. Report absent
support. This descriptive stress test cannot rank recording quality,
establish independent errors or verify individual identity.
