# Does structured sample loss explain the markfit drop?

The 92 to 73 forced rerank change and concentration on 5560 are
already known from markfit. This conditional randomization diagnostic
retains every natural query, original query variables, chronological
schedule, component partition, fitting recipe and score cutoffs.
Markstress changes the test side. Markfit removes ambiguous history.
Here compare that history selection with size-matched deletions.

1. Reproduce every natural #2221 and markfit first, rerank, .80 base
   and .80 agreement decision. Keep the 144 queries, including the
   12 new arrivals. Do not mask names or refit using later dates.
2. Draw 199 independent deletion maps per condition using NumPy
   default_rng seeds 23261 and 23262. Traverse sorted strata and
   sample without replacement from clips in the frozen feature order.
   Reuse each map across folds. Primary matches the exact number
   removed within each IDN × date cell. Secondary additionally fixes
   original component status (singleton, multi-clip same name,
   multi-name). Preserve original component membership even if a
   component loses members. Do not match on outcomes. The maps
   condition on observed deletion counts retrospectively.
3. Primary statistic is forced all-prior rerank correct out of 144.
   Report range, mean, median, 5th/95th percentiles and fraction at
   or below 73. Separately report conditional baseline loss relative
   to 92 and remaining difference to 73, pooled and by IDN and date.
   Omit one evaluation date at a time without retraining. Also show
   first choice, .80 base and agreement issues, hits, errors and
   absent errors. Count distinct deletion maps, effective histories,
   possible maps and per-stratum flexibility. Count lost model support
   explicitly. Repeated folds and clips preclude biological inference.
