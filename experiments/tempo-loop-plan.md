# T02 · Does acceleration persist around a complete turn?

@dKosarevsky with Codex. Exploratory S01 reuse after #307, #290,
#282 and #278. Saw some onset sequences and joint acceleration
outcomes. No unseen dates. Unlike #307 require consecutive starts
A B C A with three distinct local roles and test A's return too.

Seven T-11 development tags only, one per day. Within REC at each
A onset with two earlier A starts in 30 s, label acceleration when
its latest onset interval is shorter than its preceding one. Use
the same definition for B and C at their respective starts. Require
unique onsets for the four starts and all relevant histories, the
whole loop within 10 s and all three acceleration labels available.
Condition on this order and an accelerating A. A retains pace if its
return interval is at most the midpoint of its two earlier intervals
(at least half the reduction persists). Hit requires both B and C
accelerate and A retains pace. No inference from missing marks.

Primary statistic equal-date hit fraction. Keep A, its return and
role order fixed. Independently rotate each REC-role's chronological
sequence of available acceleration flags for B/C by a uniform offset,
including zero, once per draw. Use 9999 draws seed 307. Report
plus-one upper tail, eligible counts and misses. This preserves
individual flag runs but not simultaneous group state. Also use
the immediately preceding available flags within each role without
wraparound on common support to test pre-existing acceleration.
Check disjoint four-row targets greedily in time and remove recordings
with disputed role 1 copies (equal count >=4 and all gaps within
2 ms across same-day role 1 tags).

Require >=20 opportunities on >=3 dates, >=5 percentage points above
rotation mean, upper tail <=.05, positive excess omitting each date
and on disjoint targets, and more hits than preceding flags. Nonpositive
primary excess with support fails, other misses inconclusive. No
fitting. Recount independently. Seek new localized trios for replication.
Run python3 -I experiments/tempo_loop.py FILE on pinned S01.

## Post-score diagnostic

8/38, including three overlapping hits starting at 572–574. All hits
on March 2. Two dates instead of three, equal-date 10.81% vs 18.28%
rotated. Keep these results. Report how many hits retain the full
reduction (A's return interval no longer than its latest interval),
and the three consecutive windows as one descriptive example. This
sensitivity cannot rescue support or establish direction.
