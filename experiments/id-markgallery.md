# Refitting the verifier reproduces 19 of 21 gate changes

[Plan](id-markgallery-plan.md) · [Edits](id-markgallery-edits.csv) · [All cells, dated strata and omissions](id-markgallery-summary.csv)

[The exclusion audit](id-markdistractor.md) produced 403 nonfinalist exclusions on 144 original #2221 natural requests. In 15 the excluded label is the correct one, already outside the original pair. Exclude these from the main comparison, leaving 388 edits on the same 144 requests. These comprise 364 enrolled edits and 24 edits on 12 newcomers, all 5130 on 1 February. The estimates describe repeated perturbations, not 388 independent requests.

Each letter changes one stage from original (O) to fully component-purged (P). The first is verifier training and scaling, the second is scoring gallery, the third is direct classifier training. Even O galleries drop the excluded label, preserving every surviving reference. Removing a nonfinalist alone leaves ranks and scores of the surviving pair untouched. OOO and PPP match markdistractor exactly within 1e-10 for scores. Hybrid cells retain information about the excluded label and serve only to diagnose mechanisms.

## Agreement at .80

| Cell | Changes vs OOO | Requests affected | Of 21 PPP changes reproduced | Hits | Errors | Refusals |
|---|---:|---:|---:|---:|---:|---:|
| OOO | 0 | 0 | 0 | 93 | 6 | 289 |
| OOP | 1 | 1 | 0 | 93 | 7 | 288 |
| OPO | 4 | 4 | 1 | 94 | 7 | 287 |
| OPP | 5 | 5 | 1 | 94 | 8 | 286 |
| POO | 29 | 24 | 19 | 101 | 13 | 274 |
| POP | 27 | 23 | 19 | 100 | 12 | 276 |
| PPO | 23 | 21 | 21 | 99 | 11 | 278 |
| PPP | 21 | 19 | 21 | 98 | 10 | 280 |

POO alone creates ten changes where PPP returns to the original answer. On the 21 final transitions, starting from PPP and reverting just the verifier loses 20, reverting just the gallery loses two, and reverting direct training loses none. Contributions overlap. Across requests equally weighted, 5.44% of other-name removals change agreement under PPP.

For forced leaders POO reproduces 48 of 63 final transitions and OPO eight. At raw .80 those figures are 41 and two of 45. For forced direct decisions they are four and one of 15. The verifier result does not generalize uniformly across decision rules.

## Dependence

Of the final changes by date, POO reproduces 4/5 on Feb 1, 6/7 on Feb 3, 4/4 on Feb 7, 4/4 on Feb 17 and 1/1 on Feb 18. Feb 2 and Mar 2 have none. Removing any one date leaves at least 13 reproduced transitions. Removing natural newcomers leaves 16/17. On 5560 queries POO reproduces all five. Among newcomer edits, errors increase from six to eight under PPP and to ten under POO. Shared recordings and dates preclude a population error estimate. The comparison locates a dependence on refitting without identifying its particular training examples.

## Replay

Follow [the exclusion audit](id-markdistractor.md) for #2221 inputs in ../inputs and environment. The final argument is its edit table. Run from repository root.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_markgallery.py ../inputs ../research-id-runoff/experiments experiments/id-markdistractor-edits.csv
git diff --exit-code -- 'experiments/id-markgallery-*.csv'
```
