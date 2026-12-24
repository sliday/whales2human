# Does joint height ranking recover two complete five-click series?

Exploratory @alitsvin follow-up to audioguarddual fc5950989,
whose oracle recovered both series on 3/13 pairs. #2183 chose
seven peaks without this two-crop five-plus-five constraint.
Here evaluate a fixed blind rank choice before matching marks.
The pair list and common clock are supplied. No caller inference.

Take the same 13 pairs in audioguardduplicate f278ebda7 wide
with both five-window matches. Use dual's raw PCM alignment
and check every pair's number of feasible assignments. In each
44100 Hz crop take 15 absolute local peaks from a fourth-order
3–20 kHz Butterworth SOS forward/backward filter, descending
amplitude then earliest, admitted >441 samples apart. Keep
chronological five-subsets with complete nonconstant [−88,353)
cuts. Compare free and guard separately. Guard requires inclusive
strictly earlier screened S01 1+1+3 minima and maxima of duration
and four gaps separately, positive inputs only. Remove both
endpoints of every same-date equal-count ≥2 pair within <2 ms
in every gap among all 8719 rows, before rounding.

Independent baseline minimizes sum of one-based admission ranks
per crop. Joint minimizes total across both with all cross-crop
centers ≥441 samples apart on the shared clock. Tie break by
lexicographically earliest five sorted centers in the lower clip
number then in the other clip. No candidate pair means abstain
and zero matches. Verify optima with independent rank-ordered
enumeration. Count all optimal assignments, distinct unordered
partitions and ten-center unions. Report best and worst scores
among optima for sensitivity only.

After selection count own-series #2144 matches within ±88 samples
inclusive one-to-one, then allow either whole-series permutation.
For partial totals maximize summed matches, separately maximize
complete series and complete pairs. Independent selection may
reuse PCM, so report distinct centers and a maximum one-to-one
matching of distinct centers to all ten marks ignoring partitions
as a diagnostic. Report by date, including refusals. Require more
complete pairs than independent selection and robustness to ties
for evidence of recovery. No training or threshold optimization.
