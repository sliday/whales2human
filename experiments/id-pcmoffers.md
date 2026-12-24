# All three agreement errors survive every minimum gallery exclusion

[Plan](id-pcmoffers-plan.md) · [Ranges](id-pcmoffers-summary.csv) · [Query outcomes](id-pcmoffers-cases.csv) · [Distinct histories](id-pcmoffers-history.csv)

All 8,192 minimum deletion subsets from [pcmexclusive](id-pcmexclusive.md)
leave the same three incorrect .80 agreement calls. On Feb 1, label
5130 had no earlier clip. Query 185 still received 5561 and 187 and
192 still received 5727. All three remain even when excluded queries
are removed. No other label receives a wrong agreement call.

| All 144 original queries | Intact hits / errors | Gallery exclusions, hits / errors | Decisions changed together |
|---|---:|---:|---:|
| Forced leader |73 / 71|72–78 / 66–72|0–7|
| Score ≥ .80 |32 / 11|31–35 / 10–11|1–4|
| Also direct agreement |31 / 3|30–34 / 3|0–3|

Ten individual leaders can change, always between 5560 and 5561.
At .80 alone all eight 5130 errors stay. One of two errors on 177
and 219 clears in each subset. Two subsets flip 307 to a wrong
5560 call. Agreement converts that flip to abstention, losing one
correct 5561 answer on Feb 17. The only other agreement changes
are gains on 5561 on Feb 3 for clips 216, 217 and 256, in 4,096,
1,024 and 4,096 subsets respectively. These counts describe the
combinatorial possibilities. They do not measure error probabilities.

## Same retained queries on both sides

Each subset leaves 132 natural queries. Its intact-gallery forced
hits range from 64 to 70 and its reduced-gallery hits from 64 to 73.
At .80, intact-gallery calls have 32 hits and 10–11 errors, versus
31–35 and 9–11 after gallery edits. Agreement retains the same
counts as in the 144-query table. All four potentially changing
agreement cases and all three errors are present in every subset.
Bounds across columns need not occur together. In the case table
0 means no call and filtered=1 counts only subsets retaining that
query.

## Scope and replay

For each date fit #2221's original cross-day verifier and every
all-prior direct pair classifier on intact history. The intact replay
matches all 144 top scores, gaps and direct probabilities to 1e-12
and every leader and call. Deduplicate equivalent gallery masks within
date. Reweight surviving references by equal date and then equal
original #2141 component within label and date. Recompute the first
two names and apply the corresponding fixed direct classifier.
A gate call requires score ≥.80 and agreement on the winner.
All original query and reference features stay fixed. In particular,
an exclusion subset can require different tied timing solutions for
peak exclusivity. The original timing choices can still conflict.
Excluded clips inform both fits. This is a gallery sensitivity
diagnostic and cannot establish clean training or physical authorship.

Python 3.11, NumPy 2.4.6 and scikit-learn 1.7.2. Use #2144 anchors,
markambiguity sets, #2141 edges and both #2221 decision CSVs in the
same runoff directory. The script checks input hashes including the
local id-pooledlag-features.csv.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmoffers.py \
  ../inputs/id-sharedmarks-anchors.csv \
  ../research-id-markambiguity/experiments/id-markambiguity-sets.csv \
  ../inputs/id-pcmfolds-edges.csv \
  ../research-id-runoff/experiments/id-runoff-decisions.csv
git diff --exit-code -- 'experiments/id-pcmoffers-*.csv'
```
