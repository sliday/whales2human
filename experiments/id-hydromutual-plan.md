# Does a reciprocal peak check reject the wrong minute?

Local post hoc extension of hydrodecoy. #2154 vetoed repeated
forward targets, #2151 and #2155 deleted time links. Mutual
and #2228 used AMAR tracks or time-selected matched peak sets.
Here every HydroMoth query including those with no timing link
competes in reverse. The prior-peak normalization, original
outcomes and decoy counts are known.

Freeze all 949 prior-peak normalized queries and intact B pools
from hydrocontext. Also use the same size-matched other-minute
candidates from hydrodecoy. Preserve the forward selection and
strict relative gap >0.20457400070136805. For each B winner
calculate reverse cosine distances to every A query in the
original file, whether issued or not. Use that same A pool
even if the forward decoy pool sizes differ across A queries.
Keep only the unique reverse nearest neighbor returning to
the query. As a secondary check also require the same frozen
gap cutoff in reverse. A tie, zero second distance or fewer
than three candidates fails the respective gate. No time
references used in the decision.

For each rule and file rank forward issues by descending
forward gap at its exact retained count, with proportional
boundary ties. Evaluate fixed 3 ms and local time references
separately. Show retained and lost agreements, wrong linked
and unlinked offers and abstentions. Report replacement false
offers by file and date, separating later from next. All
replacement offers are wrong by construction, so at equal
decoy volume the error count is identical. The useful test is
whether reciprocity lowers that count at the unchanged cutoff
while retaining at least as many intact agreements as gap at
equal volume within each date and stage. Require some reduction
in each stage-date with nonzero decoy offers. Reused windows
and instruments limit transfer. No inference of animal identity.
