# With past references, margin ranking moved six errors between groups

T-2213 supplement · [Post hoc plan 31b9f76e4](id-cohortnorm-forward-plan.md) · [Code](id_cohortnorm_forward.py) · [Decisions](id-cohortnorm-forward.csv) · [Dates and omissions](id-cohortnorm-forward.txt)

**No net improvement in the natural chronology.** At the same 43
issued names both shared-model rankings gave 32 correct answers and
11 errors. Using the winner's margin over the runner-up instead of
the winning score reduced false assignments to newcomers from eight
to two, but increased wrong names on enrolled queries from three
to nine. All six changes in error totals came on February 1, the
only date with natural absences. Every one of its nine issued names
was wrong under either ranking.

| Schedule | Issued | Known hits, score → margin | Known wrong | Hidden named | Natural absent named |
|---|---:|---:|---:|---:|---:|
| Unmasked |43|32 → 32 / 132|3 → 9|No trials|8 → 2 / 12|
| All artificial omissions |60|38 → 41 / 161|2 → 4|14 → 14 / 132|6 → 1 / 12|
| Calibration-supported omissions |50|37 → 39 / 126|2 → 4|11 → 7 / 81|No trials|

The second row includes naturally absent 5130 in a gallery also
missing 5560 on February 1. Its six issued names remained wrong
under either ranking. Five moved from natural to simulated absences.
The masked schedule gained all three additional hits on February 3,
with four original hits lost and seven gained. Dropping that date
eliminated the net gain. In the unmasked schedule, the margin gained
one hit on February 3 and lost one on February 17. The last row
is a subset of the second, selected by historical calibration support
as defined in [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198).
Neither method uses that study's calibrated threshold.

## Comparison

After seeing the [shared margin result](id-cohortnorm.md), repeat
the 20 chronological 2005 folds of #2198 using the same strictly
earlier component-weighted fits and purges. Verified all original
maximum scores within 1e-12 and exact .80 decisions. Rank unique
winners by score or top minus runner-up within date and omission
across statuses. Both rankings keep the original .80 volume. No
boundary ties or shortages occurred. The winner on a given clip
remains fixed. Only the set receiving names changes.

The comparison requires the entire batch. It cannot provide an
online threshold. Shared recordings, repeated exclusions and the
single natural arrival date limit interpretation. These labels
do not establish sound sources.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use the committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [#2198 decisions](https://github.com/alitsvin/whales2human/blob/bce7b181c5c73be828c843e850fdbc51d6ce5102/experiments/id-priorcut-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_cohortnorm_forward.py ../inputs | cmp - experiments/id-cohortnorm-forward.txt
git diff --exit-code -- experiments/id-cohortnorm-forward.csv
```
