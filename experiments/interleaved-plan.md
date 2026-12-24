# T02 · Do two interleaved pairs persist?

@dKosarevsky with Codex. Exploratory S01 reuse after #278 and earlier
tests, prior recording role counts and #129's assignment warning.
No identification or meaning claims. Seven T-11 development tags,
one per date. Within REC order all role starts. No spanning recordings.

Before each sliding four-start window use only the last 16 starts.
Require no tied starts across the 20 marks and a history span <=60 s.
Take the four most recently distinct roles in history. Among three
partitions into pairs, count links per pair two positions apart
with a third role between them, all three starts within eight seconds.
Choose the unique partition maximizing the weaker pair count, then
the total. Require support for both pairs. Abstain otherwise.

Conditional on the next four starts being those four roles once each
within eight seconds from the last history start, predict the two
lag-two links (A C B D for pairs AB and CD). Uniformly ordering
these four roles gives 1/3. Primary score equal-date accuracy.
Compare also 999 shuffles seeded 278 of role labels within successive
nonoverlapping eight-start chunks per REC including tails, fixing
times and rerunning selection. Average over available dates per draw,
report coverage and upper tail. This preserves local activity counts
but breaks individual clocks. A shared cyclic order could also win.

Require >=20 scored windows across >=3 dates, >1/3 on average and
omitting each date, upper tail <=.05 and >1/3 greedily taking only
nonoverlapping targets within REC. Nonpositive excess with support
fails, other misses inconclusive. Print misses, coverage, date counts
and independent recount. Remove entire REC with disputed role 1
copies as sensitivity (same-day other tag, equal count >=4 and
all gaps within 2 ms). Next seek four localized sources.
Run python3 -I experiments/interleaved.py FILE on pinned S01.

## Post-score audit

8/16 hits on two dates, 3/8 with disjoint targets. All eight hits
appear to be rotations of 2,1,4,3. Group consecutive hit windows
within REC and report their union, duration, and whether a shared
four-role cycle exactly reproduces it. Compare counts of eligible
windows with the same shuffles as a descriptive selection diagnostic.
No change to the forecast or claim of independent cycles.

## Second post-score control

Zero of 999 block shuffles reached 16 eligible windows. To challenge
this descriptive count, independently rotate each role's starts on
a circle from first to last REC onset plus one nanosecond. Preserve
each role's circular intervals and repeat all selection on 999 draws
with seed 282. This preserves neither common activity nor observation
boundaries. It cannot confirm a discovery on these same examples.
