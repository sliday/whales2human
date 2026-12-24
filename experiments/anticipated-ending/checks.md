# H09 · Diagnostics chosen after scoring

The first run at `5b12d99` reduced caller CRPS by 21.02% and 18.68%
but increased wearer log MSE by 1.34% and 0.014%. Keep the original
thresholds, samples and verdicts. The following comparisons are exploratory.

1. Does the caller model win just by smoothing local history toward a
   global average? Replace N with the full training distribution, still
   mixing equally with H. Compare CRPS with F on the same rows.
2. Do both gaps carry more information than their sum? Replace N with
   the 32 nearest by absolute log ratio of opening spans (round to
   12 decimals, then row ID). Keep the 50% mixture and score both panels.
3. Check whether no-history cases or calls ending at click three explain
   the result. Score the original two forecasts on rows with at least
   one past call, then separately on rows with at least one later click.
   The latter restriction uses future information and is diagnostic only.

Do not fit new wearer models from these comparisons. Recount each
eligible A from S19A and each B from the H02 case list, independently
reconstruct the nearest-neighbor and history distributions and check
the primary scores and the largest-date refit with different arithmetic.
