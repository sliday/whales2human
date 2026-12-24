# Does preserving cyclic lag order change the partition diagnostic?

Exploratory @alitsvin check after audioguardnull cb8b32e05.
All-lag permutations gave 72 versus 66.16 matches under whole-series
swaps and 48 versus 48.96 assigned. Pulsecycle and linkcycle
examined return closure. Here keep the full cyclic ordering of
ten single-pulse lags and compare independent with shared rotations.

Replay all 13 paired guarded optima as in audioguardnull with
the same admissible assignments, time tie order, raw x39 lags
and #2144 targets. Sort centers by the common PCM clock. For
each integer k from 0 to 9 assign original lag (j+k) modulo ten
to zero-based center j. Include identity and all repeated outcomes.
Minimize total L1 deviations around each series median. Break ties
lexicographically by lower numbered clip's chronological five-tuple
then the other. Reproduce the original choices at k=0.

Give each shift equal mass. Convolve exact score counts independently
by pair and separately apply one shared k per date across its pairs.
Check the latter by direct enumeration of 10^4 assignments. Repeat
within dates and dropping each date without updating admissibility.
Report expectations, exact histograms and inclusive upper tails for
matches within ±88 samples, complete series and pairs, each allowing
whole-series swaps or keeping fixed order. Primary question is
whether swap marks exceed both rotation means under every date
omission. Keep the permutation results regardless of direction.
No calibrated significance claim. Circular order invents an edge
between endpoints and ignores irregular spacing. Shared shifts
assume comparable index phase, without establishing it. No independent
replication or attribution.
