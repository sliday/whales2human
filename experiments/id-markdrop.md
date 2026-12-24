# Matched deletion accounts for much of the 19 lost rerank hits

[Plan](id-markdrop-plan.md) · [Deletion strata](id-markdrop-strata.csv) · [Draws](id-markdrop-draws.csv) · [Breakdowns](id-markdrop-summary.csv) · [Recount](id-markdrop-results.txt)

The original 144 chronological queries gave 92 correct forced rerank
choices. [Markfit](id-markfit.md)
gave 73 after removing ambiguous historical clips. Random removal
of the same counts per label and day gives **81.24** on average.
That places 10.76 of the observed 19-hit difference between the
original and the matched control, with another 8.24 between the
control and the observed exclusion. The latter gap is concentrated
on one evaluation date.

| Matched history deletion | Mean | Min–max | 5th / median / 95th | ≤73 |
|---|---:|---:|---:|---:|
| IDN × date |81.24|68–93|73.9 / 81 / 89|10/199|
| Also component status |81.14|69–95|72.9 / 81 / 89|11/199|

All 199 maps in each arm differ, including their restriction to
every one of the seven training histories. The counts of possible
maps exceed 10³¹ and 10²⁷ respectively. Each draw removes 64 of
231 historical candidates. Every fold retained training support
and all prior labels. Component status distinguishes singletons,
shared audio with only one label and mixed labels. It does not fix
which individual components survive. Refits keep the original
component membership and recompute within-component weights.

## Concentration

| Evaluation date | Full | Ambiguity filter | Mean matched |
|---|---:|---:|---:|
| Feb 1 |14|1|7.94|
| Feb 2 |2|1|2.28|
| Feb 3 |30|26|27.74|
| Feb 7 |10|8|7.73|
| Feb 17 |7|8|6.84|
| Feb 18 |28|28|28.00|
| Mar 2 |1|1|0.71|

Omitting Feb 1 from evaluation leaves 78 full, 72 filtered and
73.30 matched. Now 78/199 controls are at or below 72. Matching
component status gives 73.22 and 83/199. Omitting any other single
evaluation date leaves the primary gap between 6.50 and 9.40.
These omissions do not alter training on later dates.

5560 accounts for the excess loss (40 full, 20 filtered and 30.76
matched). On 5561 the direction reverses (19, 20 and 17.48).
Other labels were unchanged. All twelve naturally unavailable
queries receive wrong forced answers regardless of training history.

The first choice alone yields 73 full, 76 filtered and 75.89
matched. At .80 with pair agreement there were 31 hits and three
errors originally, 30 and four after filtering, and 30.71 and 5.95
on average under matched removal. The rerank loss concerns a forced
choice. Issuance differs across conditions.

## Scope and replay

These are conditional, exploratory comparisons after the loss was
known. We reuse gallery labels and queries, matching deletion counts
retrospectively. The fractions are empirical tail counts, with ties
included. They cannot establish that ambiguous detections are useful
biological features. The two arms have independent seeds and share
the same evaluation cases.

Use this checkout with Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and
scikit-learn 1.7.2. The [runner](id-markdrop-run.sh) expects ../research-id-runoff from
[runoff](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoff.md) at
72e6cb5dc, [markambiguity](id-markambiguity.md)
and [markfit](id-markfit.md) in this checkout. In ../inputs place
id-shortlist-decisions.csv, id-pcmfolds-edges.csv and
id-frontier-witnesses.csv as in the original runoff and runoffmask
replays. The script checks the fitting code and input digests and
reproduces all original and filtered decisions before simulation.

```sh
PYTHON=python3 sh experiments/id-markdrop-run.sh | cmp - experiments/id-markdrop-results.txt
git diff --exit-code -- 'experiments/id-markdrop-*.csv'
```
