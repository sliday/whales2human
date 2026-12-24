# T02 · Does order survive a common change of pace?

@dKosarevsky with Codex, 2026-12-23. Exploratory. [#315](../theories/current/tempo-loop.md)
and [#490](../theories/current/three-role-order.md) share Dominica
encounters including March 2, 2015. Unlike counting repeated orders,
test whether the old order wins when multiple assignments to the
same three return times preserve a common speed change. A forced
order cannot distinguish a turn rule from the timing constraint.
Saw #315 lines 572–577 and prior #278/#282/#290/#307 results.

Use only pinned S01 dialogue CSV, all available REC excerpts of
106a,114b,119b,061b,078a,085a,090b (Apr 16,24,29 2014 and Mar
2,19,26,31 2015 respectively). One view per date as in #315.
No training, reservation or transfer. All other views including
S19A reannotations excluded. Partial coverage, repeated animals and
unresolved paths preclude claims beyond REC-local label order.

Sort by TsTo within REC, break ties by CSV line. Slide one row.
After three consecutive distinct roles A B C within 10 seconds,
freeze ABC and the alternative order sorted by each role's current
start plus its interval from its immediately previous start (ties
by ABC). Require previous mark of each within 30 s of its own start
and unique times for those six marks in REC. No skipping intervening
rows. Score only if the next three starts are unique in REC and
within 10 s of C. Report all other trios separately as misses for
both. For the same three roles once each, compare each return
interval to its preceding interval. Classify all strictly shorter,
all strictly longer, otherwise mixed. Report exact ABC repeat and
clock forecast by class. This subgroup analysis uses future marks.

For each common change, assign all six orders to the observed return
times. Keep only orders giving the same three signs. Expected ABC
hit under uniform feasible assignment is 1/k if feasible else zero.
Report forced ABC, excluded ABC and genuine choices separately.
Primary equal-date mean of hit minus expectation on all common
changes. Require >=20 genuine choices on >=3 dates, >=5 percentage
points excess, positive after deleting each date and after greedy
chronological disjoint six-row windows among common changes per REC.
Nonpositive with support fails, other misses inconclusive. Recheck
excluding windows with any adjacent gap <=20 ms in the six starts
as a timing stress test, not a travel bound. Print individual cases.
Independently recount. Next test verified trios on new dates.
Run python3 -I experiments/feasible_trio.py FILE on the pinned CSV.

## 2026-12-23 · After scoring

16/22 common-change repeats on one date. Four forced, including
572–577. Add a retrospective challenge motivated by [#129](../theories/current/role-free.md).
Require each reassigned return to start strictly after its own first
series ends (TsTo plus sum of nClicks−1 ICI fields). Drop observed
violations. Recompute the uniform feasible expectation on otherwise
unchanged common-change windows. Report by recording and leave each
recording out. This uses full annotations, never a forecast feature.
