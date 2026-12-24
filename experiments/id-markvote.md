# A unanimous component veto loses 29 of 31 natural hits

[Plan](id-markvote-plan.md) · [Refits](id-markvote-trace.csv) · [Queries](id-markvote-queries.csv) · [Subgroups](id-markvote-summary.csv) · [Replay totals](id-markvote-results.txt)

**Retire the veto.** On natural queries it retained two hits and
one error, exactly the counts from ranking the original calls by
score or by score gap at the same volume within each date. The
surviving error is clip 192, provisionally labelled 5130 but
assigned 5727. The two retained hits are 350 and 351, both 5703
on Feb 18. The score selects the same hits and another error.
The gap selects 323 and 345 and the same error as unanimity.

## Natural chronology

The baseline requires .80 and agreement of the first-stage leader
with the all-prior two-name choice. For every historical component
in each fold, remove that component from both training and gallery
and repeat both fits. A baseline call must survive every deletion.

| Natural rule | Calls / 144 | Hits / 132 enrolled | Wrong enrolled | Wrong / 12 newcomers |
|---|---:|---:|---:|---:|
| Baseline |34|31|0|3|
| Unanimity |3|2|0|1|
| Score at same volume |3|2|0|1|
| Gap at same volume |3|2|0|1|

Across 14,730 dependent query variants the first choice changed on
28 distinct queries, the leading pair on 30, the direct rerank on
37 and threshold status on 65. At least one deletion changed the
gate on 59, including 31 initially issued. No baseline call changed
straight to another issued label. Removing January 26 component 161
alone withheld 25 of the 27 originally correct Feb 18 calls. It
removes the only 5703 example from one historical date, consistent
with the sensitivity seen on other folds in #2207. No natural hit
survives omission of Feb 18 from evaluation.

## Omitted-name diagnostics

| Rule | Calls / 305 | Hits / 161 enrolled | Wrong enrolled | Wrong / 12 natural | Wrong / 132 hidden |
|---|---:|---:|---:|---:|---:|
| Baseline |54|38|0|3|13|
| Unanimity |22|9|0|2|11|
| Score |22|10|0|2|10|
| Gap |22|10|0|2|10|

The one-hit disadvantage disappears without Feb 3. Masking reuses
clips and cannot supply independent new arrivals. Masked folds
provided 22,406 query variants. Across both schedules, 28 of 1,789
component omissions lost a label-date cell. No label disappeared.
All original pairs remained supported and all fits were valid.
There were no ties at a matched-volume boundary. These quotas
depend on the observed batch. A stable decision need not agree
with the proposed catalogue label.

## Replay

As in [#2221](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoff.md)
at 72e6cb5dc, keep its experiments directory in ../research-id-runoff and place id-pcmfolds-edges.csv, id-shortlist-decisions.csv
and id-frontier-witnesses.csv in ../inputs. Use Python 3.11,
NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. The script checks
both original source hashes before import and verifies all 449
initial decisions against id-runoffmask-decisions.csv.

```sh
PYTHON=python3 sh experiments/id-markvote-run.sh | cmp - experiments/id-markvote-results.txt
git diff --exit-code -- 'experiments/id-markvote-*.csv'
```
