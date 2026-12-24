# After scoring · 2026-12-24

T-2567 · [#2567](https://github.com/DenisSergeevitch/whales2human/pull/2567)

The first run at b0ac9412a gave +0.836 points in the joined-block audit
and −0.432 without July 11. The constant-roster subset had only 180 rows,
with new weights. It cannot tell us how much of the original advantage
came from moments with the same set of companion tracks.

For a descriptive accounting only, keep the initial models, denominator
and weights. Each B with n rows supplies n² ordered assignments, including
n unchanged ones. For each assignment subtract the aligned squared error
at the receiving row from the displaced squared error, weight by 1/n²,
sum and scale by 100/H. Partition by identical or changed lists of A and
by whether |ΔT| is 0, 120, 240 or ≥360 seconds. Four minutes leaves
adjacent windows sharing up to 30 seconds of sound. At six minutes none
is shared. Count assignments shifting past the cutoff and those whose
possible sound overlaps B's target (center ranges plus the 30 s edges).
Show the contribution from July 11 separately. The parts must add to the
planned D. No extra verdict or selection of a best lag.

As a separate coverage check, tabulate target losses by thirds of the
eligible companion log pace (pooled empirical 1/3 and 2/3 quantiles, linear,
ties to the lower bin), among paired opportunities with B's history
available and nominal span through T+900. Repeat on the full available
grid through B.last, counting the original span exclusion separately.
This describes selection using the observed track, never silence.
