# Unanimous refits matched the original margin at equal workload

T-2217 · @alitsvin with Codex · [Plan 4f869eb38](id-refitconsensus-plan.md) · [Code](id_refitconsensus.py) · [Checks](id_refitconsensus_check.py) · [Votes](id-refitconsensus-votes.csv) · [Decisions](id-refitconsensus-decisions.csv) · [All dates and exclusions](id-refitconsensus-summary.csv) · [Results](id-refitconsensus-results.txt)

**No incremental safety advantage over the original gap.** On chronological
masked folds, requiring every valid verifier to agree on the original
winner reduced false calls for hidden names from 14 to 1. It also
dropped ten correct answers. At the same workload the original gap
matched both counts. Only four selections differed. The prespecified
criterion failed.

## Supported masked trials

Each row below covers 161 enrolled and 115 artificially hidden queries.
Each date and mask has its own matched budget, pooling both statuses.
The gate restricts original unique .80 calls. Ranking can promote a
winner below .80. Score breaks ties in vote fraction, which straddled
the ranking cutoff in ten folds across both schedules. No final ties.

| Rule | Calls | Hits | Wrong enrolled | Issued hidden | Abstentions |
|---|---:|---:|---:|---:|---:|
| Original .80 | 54 | 38 | 2 | 14 | 222 |
| Unanimous gate | 29 | 28 | 0 | 1 | 247 |
| Score at gate volume | 29 | 27 | 0 | 2 | 247 |
| Gap at gate volume | 29 | 28 | 0 | 1 | 247 |
| Agreement rank at original volume | 54 | 39 | 2 | 13 | 222 |
| Gap at original volume | 54 | 41 | 4 | 9 | 222 |

The gate returned 28/161 correct (17.4%), with 28/29 issued correct.
February 18 supplied 27 hits. Without it only one hit on February 3
and one hidden call on February 17 remained. Removing February 3
erased the one-call advantage over score. Gate and matched gap tied in
aggregate counts on every date. Date deletions remove test outcomes
only. Later histories still include earlier dates.

## Natural gallery and unsupported trials

On 115 supported natural trials, all enrolled, the original issued 32
correct and two wrong. Unanimity and both matched controls kept exactly
the same 29 correct and nothing else. At the original 34-call budget
agreement ranking was perfect against 32 hits for either control. Both
extra hits came on February 3. Excluding refits with only one name
supplying positive pairs erased the difference, with 32 hits and two
errors for all three on 104 eligible trials. The stricter masked gate
then kept 28 hits and three hidden calls, tying both matched controls
on 150 enrolled and 104 hidden.

February 1 lost all refits. Default abstention there removed eight
naturally absent calls and one wrong enrolled call in the natural
schedule (12 absent, 17 enrolled), and six naturally absent calls in
the masked schedule (12 naturally absent, 17 hidden). Neither schedule
had hits that day. No naturally absent query permits measuring the
value of consensus. Requiring two positive names per refit additionally
loses February 2. Unsupported rankings are excluded from comparisons.

## What varied

Each of 20 earlier-only #2198 folds keeps its full gallery after any
mask and associated PCM exclusions. Recompute scaling and fit the
component-weighted verifier without each training date, then restore
all gallery references for scoring. Every valid refit gets one vote
on the unique winner irrespective of score. A tied refit cannot agree.
Unlike #2145 the omitted date still contributes to every gallery
average. Unlike #2207 no component disappears from the gallery.

Of 99 attempted refits, seven lost all positive pairs, seven retained
positives from only one name and 85 had at least two such names.
The original winner lost its positive training support in 578/1890
valid query-refit comparisons. These votes share clips and histories.
Masks repeat queries and some recordings share PCM. Matched budgets
need a batch. This exploratory replay measures catalogue agreement on
reused data and cannot verify caller identity or behavior.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv),
[#2198 decisions](https://github.com/alitsvin/whales2human/blob/bce7b181c5c73be828c843e850fdbc51d6ce5102/experiments/id-priorcut-decisions.csv)
and [#2213 scores](https://github.com/alitsvin/whales2human/blob/210398520fdfef5238cb202dbdf2bd2004d04020/experiments/id-cohortnorm-forward.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_refitconsensus.py ../inputs | cmp - experiments/id-refitconsensus-results.txt
python3 -IB experiments/id_refitconsensus_check.py
git diff --exit-code -- 'experiments/id-refitconsensus-*.csv'
```
