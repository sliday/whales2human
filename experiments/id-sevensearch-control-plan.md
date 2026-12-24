# Distinguish suppression by a nearby pick from the seven-pick limit

After 151 misses in the primary search, trace the strongest local
maximum within 88 samples of each missed reference. If absent record
no candidate. If the greedy algorithm had already kept seven peaks
when this maximum would be considered, record budget loss. Otherwise
record suppression by a stronger selected peak within 441 samples.
Compare recovery for the quieter and louder reference row on each of
the 35 two-row cases, using median unfiltered demeaned RMS on reference
cuts to define the two roles. Report the mean within-row recovery over
cases, paired wins, per-date results and date omissions.

As one diagnostic, rerun with a 50 ms exclusion (>2,205 samples)
to test whether longer suppression alone restores full sets. Count
reference sets that cannot meet that spacing. Keep all other inputs,
scores and criteria frozen. Report detection and proposal results,
including any failures to return seven peaks. No parameter sweep.
