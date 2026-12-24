# Does fractional delay beat moving corrections between matched contexts?

Post hoc follow-up. [Delayties](id-delayties.md) gains are known,
including the original reverse control tie. [Refine](id-refine.md)
permuted autocorrelation offsets in a catalog task and found many
movable inputs but no change in performance. Here test the actual
sensitivity of the BLE pair decisions to shuffling fractional *cross*
correlation offsets within recording, integer lag and half.

- Use the exact same early marks and late pairs. Include all marked
  peaks as offset donors in their own strata, including unmatched late
  donors. Keep levels, group, time, integer lag and matched keys fixed.
  Recompute both early medians after each shuffle. No pooling between
  dates or panels.
- Before comparing scores, audit input support. Report distinct offset
  assignments as a product of multinomial counts over relevant strata
  (all early and any late containing matched marks), movable matched
  peaks and ties with a movable matched peak. Require each scored
  panel to have at least five such ties across at least two dates.
  Otherwise stop that panel at coverage.
- Use 9,999 permutations, NumPy PCG64 seeded 2326 anew for each file.
  Process strata sorted by half then lag, marks by sample. For each
  stratum independently permute each row of a tiled matrix. Check
  observed decisions against the frozen scores. Use the same tie rules.
- Primary contrast is the change from integer pair order accuracy,
  equally weighted dates, all matched pairs. Report the permutation
  mean, 95th percentile (higher), inclusive plus-one upper tail,
  omissions and per-date support. A specific gain requires exceeding
  the 95th percentile on each panel. Also show original ties and
  prior wins separately by counts, how many pairs ever change credit
  and how many distinct assignment outcomes and scores actually occur.
  No variation implies an uninformative check regardless of input count.
  Shared pulse trains and possible level dependence limit exchangeability.
  This cannot validate physical delays or identify sources.
