# Which scalar could distinguish the intact winner and its masked twin?

Exploratory for @alitsvin. [#1802](id-tailgate-bound-plan.md)
optimized a common in-sample rank under joint error constraints.
[#2128](id-rejectpair.md) used deletion and margin controls.
Audiopaired de3bc5d45 conditioned on two offers and compared timing.
Here bound within-clip scalar separability and evaluate one strict
historical cutoff per score across names and both roster sizes.

Replay #1802's fixed Jan 23 four-name gallery on all 137 returning
S01/S07 clips. On each clip remove its label entirely, recompute
the negative rank, and compare the two unique nearest candidates.
Require the intact winner to be correct for any pair success.
Report strict wins, ties and losses for smaller raw and roster-scaled
negative ranks, larger member rank, larger runner-up gap and lower
cost. Use exact stored cost ordering and integer fractions for ranks.
Also condition on both passing the original adjusted decision.
A strict win permits a different threshold on that single pair.
It only bounds what a common monotone threshold can do. Report
forced errors separately, including changes to identical winners.
Expose deterministic cost ordering and the gap's competitor change.

Compare original adjusted gate and prospective strict cutoffs.
Each score gets one common threshold before each date, strictly
better than the strongest forced masked score from any previous
test day. Withhold on the first day. Require unique winner, no
additional member screen on these scalar rules. Also report
intersection with the original gate as a veto. Freeze all scores
before adding a date's masked examples. Never optimize over truth
or choose the score on performance. Count intact hits, errors and
refusals, masked errors and refusals, correctly retained with masked
twin withheld. Report totals, equal-name and equal-date rates, dates,
names and calibration support. Artificial masking assumes earlier
labels become available. This cannot validate natural newcomers.

Run `python3 -IB experiments/id_audiotwins.py`.
