# Better type prediction adds no stable hits over plurality

On 2,676 named S01 calls, the nearest historical type centroid within supplied unit and click count matches **2,128 types (79.5%)** against 1,745 (65.2%) for the most frequent prior type. Giving each of 56 dates equal weight yields 75.13% versus 67.99%, counting abstentions as misses. Both meet the same downstream limit of 56 stable hits, all before 2011.

| Type input | Gate | Hits | Wrong | Withheld | Precision |
|---|---|---:|---:|---:|---:|
| Supplied | #2333 |164|247|2265|39.9%|
| Centroid | #2333 |162|248|2266|39.5%|
| Plurality | #2333 |134|219|2323|38.0%|
| Supplied | Stable |55|18|2603|75.3%|
| Centroid | Stable |56|18|2602|75.7%|
| Plurality | Stable |56|15|2605|78.9%|

**Type support.** Both predictors abstain on 240 queries across nine dates lacking prior unit/count examples. Another 68 calls on 14 dates have an unseen type in an existing cell. Of 2,368 calls with earlier examples of the supplied type, 2,128 and 1,745 match. Post hoc, on 2,266 calls with at least two type choices the scores are 1,992 and 1,609. Centroids lead on 26 dates, tie on 20 and lose on ten. Omitting any evaluation date keeps the advantage at 5.44–8.72 points with equal dates and 10.68–16.35 by calls.

**How routing changes names.** Centroids lose three original hits and gain one. Plurality loses 32 and gains two. Both retain all 55 supplied stable hits. Their one extra stable hit comes from a type error on March 4, 2010. Row 1595 has supplied 6R, unseen locally, and both route to the sole earlier type 6I and issue 5727. Of 1,066 queries lacking a template in the supplied cell, original wrong offers number 180, 179 and 160 in table order, stable errors five, five and four. Selected galleries lack the true name on 905 centroid and 870 plurality routes, excluding the 240 unrouted calls.

**Late dates.** In 2014–16, centroids restore 940 of 1,168 types and plurality 780. Original hits/errors are 23/156 supplied, 23/154 centroid and 1/149 plurality. Stable results are 0/2, 0/2 and 0/1. Both predictions leave 136 original errors on 5586 on March 2, 2015. None survives support.

## Scope and replay

[Plan](id-offerblindtype-plan.md) · [Code](id_offerblindtype.py) · [Calls](id-offerblindtype-queries.csv) · [Days, names and rates](id-offerblindtype-summary.csv) · [Checks](id-offerblindtype.txt)

The type model uses prior labelled types including unnamed calls, with no identity features. Input unit and count remain supplied. Daily deletion holds the chosen type fixed and refits name templates and radii. It tests stability of name assignment conditional on that route. The query panel itself depends on non-noise annotation, named availability and complete-day duplicate checks. No operational or source validation follows. Compared supplied winner, reason, support, two-date and stability fields on every row to offerexternal 4934ebde1, which matched offerstable. This extends calfblind's S24G routing test to local S01 units and the deletion rule on overlapping data.

```sh
python3 -IB experiments/id_offerblindtype.py ../inputs | diff - experiments/id-offerblindtype.txt
git diff --exit-code -- 'experiments/id-offerblindtype-*.csv'
```
