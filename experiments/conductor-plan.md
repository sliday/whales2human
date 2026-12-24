# T02 · Can one faster return forecast two more?

@dKosarevsky with Codex. Exploratory S01 reuse after #278, #282,
#290 and reports including #65 and #269. Saw onset sequences and
examples of early returns. Unlike within-coda tempo tests, use
intervals between starts and a joint target. No identity claims.

Use seven T-11 development tags, one per date. At every unique
onset of local role A in REC, compare A's last two start intervals.
Select two most recently active distinct other roles B and C in
the preceding 30 seconds. Require two earlier A starts and two
starts per listener in that window. Reject ties in the history,
and if either listener's elapsed time already reaches its previous
interval. At forecast time record whether A's latest interval is
shorter. Predict both B and C shorten their own current intervals.
Require both next marked starts strictly after A within ten seconds
and untied. No inference from missing marks.

Leave one date out. Baseline uses 15 nearest training examples on
the two listeners' log previous intervals and elapsed fractions in
recency order, log previous A interval (before the new one), log
number of prior starts over 30 s and log median gap between successive
group starts in that history. Standardize on training rows. Euclidean
distance, ties by A CSV line. Forecast their fraction of joint hits.
Add 0.10 if A accelerated, subtract 0.10 otherwise, clip to [0,1].
Compare to baseline and same adjustment using cyclically preceding
scored cue within REC and A role. Report raw joint rates as well.

Primary equal-date Brier gain >=.005 vs baseline and positive vs
shift, both remaining positive dropping each scored date. Require
>=3 scored dates, >=30 cases, >=15 training rows and both outcomes
per fold. Nonpositive vs baseline with support fails, other misses
inconclusive. Repeat after excluding REC with disputed role 1 copies
(>=4 clicks, identical counts, all gaps within 2 ms on another
same-date role 1 tag), and greedily retaining only targets unused
by earlier kept forecasts. Report every error. Recount independently.
Next test identified trios. Run python3 -I experiments/conductor.py
FILE on the pinned dialogue CSV.

## After the support check

18/58 versus 13/63. All 18 positive fast cases are on March 2.
Excluding it leaves only 13 training cases, below 15. The primary
test is inconclusive. Keep the 15-neighbor scores for supported
folds only and run a separately labeled seven-neighbor sensitivity
(half the original size rounded down), still requiring both outcomes.
Do not average partial folds as a complete score. Report the two
recipient outcomes separately and the frequency of exactly one faster
return. This diagnostic cannot rescue the original forecast.
