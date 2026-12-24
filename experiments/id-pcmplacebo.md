# Matched deletion controls for two enrolled errors

[Plan 39f333c9d](id-pcmplacebo-plan.md) · [Strata](id-pcmplacebo-strata.csv) · [Draws](id-pcmplacebo-draws.csv) · [Date and name results](id-pcmplacebo-summary.csv) · [Recount](id-pcmplacebo-check.txt)

**Two enrolled errors are common under matched removals.** With the
same 144 chronological queries, .80 agreement originally made 31
correct assignments, zero wrong enrolled assignments and three
newcomer errors. Removing both ends of 13 unavoidable collisions and
refitting gave 35, two and three respectively. Both enrolled errors
occurred February 3 on 5561 clips 213 and 219. The frequency of at
least two errors exceeded the planned 5% screen under both controls.

| Matched history losses | Mean enrolled errors | Counts at 0 / 1 / 2 / 3 / 4 / 5 | At least two | Both 213 and 219 wrong |
|---|---:|---|---:|---:|
| Date and label |1.06|77 / 64 / 35 / 17 / 5 / 1|58/199 (29%)|21/199|
| Also component category |2.21|0 / 29 / 105 / 60 / 4 / 1|170/199 (85%)|109/199|

Without February 3, 180 and 188 draws respectively had no enrolled
errors. Agreement hits reached 35 or more in 16 and 100 draws.
Median newcomer errors were three in both controls. Forced reranking
retained 92 hits after endpoint removal versus a median 91 in both.
Every draw retained training support. The 199 distinct masks in each
condition shared 3–14 and 8–17 endpoints respectively with the target.
February 1 used only 162 and 94 distinct histories respectively.
All later folds had 199 in each condition. These frequencies describe
sensitivity to deleting historical examples on reused data. They cannot
identify a unique effect of shared peaks. A focused next check could
enumerate subsets of the four forced deletions and test whether these
alone switch the February 3 calls.

## What can be replaced?

All 26 endpoints are in mixed-label original #2141 components.
With date and label alone every deletion has an alternative outside
the target set. Matching component category as well forces the four
February 2 deletions. The only two mixed clips for each of 5130
and 5561 that day are targets. This constrains history for the
February 3 errors. Neither design matches exact component sizes or
requires choosing both sides of the same collision. The controls
sample from all eligible clips including targets.

This exploratory analysis uses catalogue identities on the same
S07 boat recordings joined to S01 as #2221. No independent emitter
or listener was confirmed. Credit Paradise et al., DSWP and Sharma
et al. [Sources](../SOURCES.md). The design adapts markdrop a51f0cd6d,
which targeted a different set of 64 clips with ambiguous detections.

## Replay

Python 3.11.6 with NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221
72e6cb5dc, pcmexclusive b7944d50e, pcmoffset b83553b41 and pcmpurge
9255dd66e. The inputs directory supplies #2141 edges, #2215 frontier
witnesses and #2218 shortlist decisions. The independent recount uses
pair minima and reconstructs the original components from their edges.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmplacebo.py ../inputs ../research-id-runoff/experiments experiments/id-pcmexclusive-clips.csv experiments/id-pcmpurge-decisions.csv | cmp - experiments/id-pcmplacebo-results.txt
python3 -IB experiments/id_pcmplacebo_check.py experiments/id-pcmoffset-pairs.csv ../inputs/id-pcmfolds-edges.csv | cmp - experiments/id-pcmplacebo-check.txt
git diff --exit-code -- 'experiments/id-pcmplacebo-*.csv'
```
