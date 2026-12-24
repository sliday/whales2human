# A choice between two unfamiliar labels does not verify either

[Plan](id-pooledlag-plan.md) e88aaa84b · [Fold counts](id-pooledlag-results.txt) · [Query decisions](id-pooledlag-decisions.csv)

**The three-distance rule failed.** It ranked the right label above
the other in 92.24% of chronological comparisons after balancing,
but accepted a wrong candidate independently in 14.81% (limit 10%).
It uniquely accepted the true candidate in 19.49%, only 1.36 points
above the original model (target five). The single lag feature was
nearly as effective at ranking and better at unique acceptance.

| Model | Forced choice | Accept true | Accept other | Both | Only true |
|---|---:|---:|---:|---:|---:|
| Pooled, all other dates |90.99%|46.52%|16.59%|15.68%|30.84%|
| Original, all other dates |75.28%|52.20%|20.93%|14.25%|37.95%|
| Pooled, earlier only |92.24%|33.19%|14.81%|13.70%|19.49%|
| Original, earlier only |73.83%|24.84%|11.03%|6.71%|18.13%|
| Log lag, earlier only |91.84%|32.94%|9.69%|8.99%|23.94%|
| Profiles, earlier only |87.49%|36.01%|16.00%|15.26%|20.75%|
| Direct radius, earlier only |90.81%|72.21%|14.32%|13.25%|58.96%|

Use an earlier reference day and a later query day shared by the same
two IDs. Fit on other labels and other dates. For chronological tests,
also exclude all dates after the query. Jan 23 to Jan 26 has no earlier
training support, leaving nine of ten splits across four pairs. No
prior enrollment is required for the training animals at prediction
time. Candidate references remain necessary. The score columns average
over true labels, then date pairs within a label pair, then label pairs.
Repeated queries are dependent. Before balancing, 178/206 chronological
choices were right, with 41 unique true matches, six unique errors,
42 double acceptances and 117 abstentions. A separate [Newton fit](id_pooledlag_check.py)
reproduced both primary comparisons from the [features](id-pooledlag-features.csv).

On Jan 23 to Feb 18 for 5703 and 5727, all 28 choices were right
with neither ID in training. In particular, the fit excludes clip 161
from #1729. Only one test clip was 5727.
Neither candidate reached .80 on any query. Giving the choice task
only one candidate would conceal this failure.

All chronological wrong acceptances came from 5560/5561. Leaving this
pair out gives zero false acceptances but only 23.86% true acceptance.
Restricting references and queries to 1+1+3 yielded 98.18% forced
and 20.44% false. After also removing both sides of exact waveform
overlaps from all pools only 5560/5561 remained. Forced accuracy
was 90%, with 42.5% false acceptance. No independent replication.

## Isolating references by their median lag

[Follow-up plan](id-pooledlag-separation-plan.md) 7b6c01d4e · [Daily counts](id-pooledlag-separation.txt).
After seeing those errors, withhold labels with another median
within 8.82 samples and require query distance at most 4.41 samples.
For each subsequent date use the latest earlier day with at least two
labels, or keep Jan 23 fixed. Recompute separation after hiding a name.

| Gallery | Veto | Known right / wrong / withheld | Unenrolled named | Masked named |
|---|---|---:|---:|---:|
| Latest | No |37 / 1 / 21|30/94|9/59|
| Latest | Yes |17 / 0 / 42|14/94|9/59|
| Fixed | No |100 / 23 / 14|0/16|83/137|
| Fixed | Yes |39 / 7 / 91|0/16|83/137|

On the latest gallery, 38 of 59 removals force abstention by leaving
one option. On the fixed gallery, removal can make a previously
confusable reference eligible. On Feb 18 the fixed veto got 27/28,
yet the latest gallery had neither true name and named six of 28.
The fixed veto named 7/13 later absences on each channel in 2007
versus 8/13 without the veto. The apparent benefit depends on which
animals are missing.

## Neither candidate present

[Post-score plan](id-pooledlag-absent-plan.md) a19aa4120 · [Full counts](id-pooledlag-absent.txt).
Freeze Jan 23 enrollment and fit on all remaining 2005 dates
without either candidate label. Use the same thirteen absent-label
queries for each row and each channel. Both channels gave identical
counts. Known controls use later 2005 queries of either label with
only earlier training dates, even if the other label is absent on
the query day. Training support and case mix differ between panels.

| Candidates | Any name / 13 absent | Only true / supported known | Only wrong | Eligible known |
|---|---:|---:|---:|---:|
| 5560 / 5561 |2|3/71|6|95|
| 5560 / 5703 |1|27/72|0|90|
| 5560 / 5727 |3|31/51|0|76|
| 5561 / 5703 |1|17/53|0|61|
| 5561 / 5727 |4|20/32|0|47|
| 5703 / 5727 |0|1/33|0|42|

Only two pairs met both descriptive goals of at most one false issue
and at least 25% unique known hits. The pair with zero false issues
barely responded to known examples. Do not select successful pairs
as deployment rules. The two channels are repeated views and there
are only twelve audio components. Apparatus, repertoire and year can
coincide with IDs. Catalogue labels may use the very pulse structure
under test. None of these comparisons localizes a caller or recipient.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips).
Follow [#1535](id-outsiders.md#offline-replay) for clips 1–362 and
777–816 and Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and scikit-learn
0.22.2.post1. To rebuild the derived clip tables from audio run

```sh
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_pooledlag_data.py ../inputs
python3 -IB experiments/id_pooledlag_later.py ../inputs
python3 -IB experiments/id_pooledlag_absent.py ../inputs > ../raw-absent.txt
cmp ../raw-absent.txt experiments/id-pooledlag-absent.txt
```

For scoring alone start here with the committed CSVs. The x columns
contain nine normalized gaps, 30 profile bins and lag in samples.
The c columns are the aligned cepstrum. Clean excludes all 105 clips
sharing a nonconstant block with another of the 231. The negative
distance score in the direct rows is measured in samples.

```sh
export OPENBLAS_NUM_THREADS=1
for part in main separation absent; do
  case "$part" in
    main) script=id_pooledlag.py; out=results ;;
    *) script=id_pooledlag_$part.py; out=$part ;;
  esac
  python3 -IB experiments/$script > ../$out.txt
  cmp ../$out.txt experiments/id-pooledlag-$out.txt
done
git diff --exit-code -- 'experiments/id-pooledlag*.csv'
```

With Python 3.11, NumPy 2.3.5 and SciPy 1.17.1 run
`python3 -IB experiments/id_pooledlag_check.py` and compare
[Newton counts](id-pooledlag-check.txt). This checks scoring
conditional on extracted clips, not the catalogue links.
