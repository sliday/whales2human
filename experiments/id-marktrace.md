# No single historical edit both creates and reverses the same extra agreement error

[Plan](id-marktrace-plan.md) · [Counts](id-marktrace-results.txt) · [Query totals](id-marktrace-queries.csv) · [Decision changes and all five focal traces](id-marktrace-changes.csv)

The five additional natural agreement errors of markfactor were already known. The replay changes only historical autocorrelation bins from the original marks to an equal average over distinct optimal sets, or reverses one such change starting from the fully averaged history. Keep every training clip, component and query. Each full update refits the pair verifier, changes its comparison gallery and refits direct classifiers. A forward event requires the same erroneous name. A reverse event requires that offer to disappear.

| Query | Date in 2005 | Earlier ambiguous clips | Single edits creating error | Single restorations removing error |
|---|---|---:|---|---|
| 186 | Feb 1 | 31 | 107 | none |
| 188 | Feb 1 | 31 | none | none |
| 189 | Feb 1 | 31 | none | 29, 31, 107, 111 |
| 196 | Feb 1 | 31 | none | 29, 31, 107, 111 |
| 228 | Feb 3 | 39 | 110 | none |

All listed historical clips carry label 5560. The first four requests have finalists 5561 and 5727 at both endpoints. A training clip can change the score of two other labels through the shared verifier. The single-edit pattern above recurs with verifier refit alone. Gallery edits alone with frozen weights and scaling never cause these single-edit transitions. In each reverse transition the decision becomes abstention despite a leader score above .80.

Changing **all** historical curves in the verifier fit alone reproduces five errors. Changing the entire gallery alone reproduces two (186 and 228). Reverting just the verifier from the averaged endpoint removes three, whereas restoring the gallery alone removes none. Joint changes reverse all five. This is path-dependent sensitivity, not a division of errors into additive causes.

## Remaining 139 natural queries

At each stage and direction there are 6,383 single-edit comparisons. Counts below are unique queries followed by edit-query combinations. Multiple edits share history and outcomes.

| Full update | Gate changes | New errors | Removed errors | Hits gained | Hits lost | Leader changes | Direct changes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Insert | 3 / 8 | 1 / 2 | 1 / 3 | 1 / 3 | 0 / 0 | 5 / 7 | 16 / 81 |
| Restore | 5 / 31 | 4 / 10 | 0 / 0 | 0 / 0 | 2 / 22 | 11 / 53 | 18 / 53 |

Insertion changes gated decisions on 185 (error removed), 216 (hit gained) and 219 (new error). Restoration can introduce new errors on 184, 190, 191 and 221. Changes can both lose a hit and introduce a wrong label. The data do not establish which marks are physically correct. Results describe a selected catalogue and share recording dates.

## Replay

Use [markfactor](id-markfactor.md) inputs and environment. The fifth argument is its decisions CSV. Both whole-history endpoints are verified against prior decisions. The stage called both changes verifier and gallery while leaving direct training fixed. The changes CSV includes every focal and whole-history comparison plus other single-edit cases with a leader, direct or gate change. Query totals include unchanged cases too.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_marktrace.py ../inputs experiments/id-markambiguity-sets.csv ../inputs/id-pcmfolds-edges.csv ../research-id-runoff/experiments/id-markfactor-decisions.csv | cmp - experiments/id-marktrace-results.txt
```
