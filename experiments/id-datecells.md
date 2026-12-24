# Balancing date pairs cuts output on single deletions and fails on double deletions

[T-2140](https://github.com/DenisSergeevitch/whales2human/pull/2140) · [Plan 93c009a88](id-datecells-plan.md) · [Daily counts and omissions](id-datecells-results.txt) · [Scores](id-datecells-decisions.csv)

**Reject the change.** With one name missing, equal date-pair weights
prevented 14 false names at the cost of 28 correct identifications.
At equal daily volume the advantage shrank to one false name. Removing
both 5560 and 5561 together increased false names under both comparisons.

| Held out | Rule | Missing named | Known correct | Known wrong | Total answers |
|---|---|---:|---:|---:|---:|
| One | Original .80 |20/190|143/393|2|165|
| One | Balanced .80 |6/190|115/393|0|121|
| One | Balanced equal volume |19/190|145/393|1|165|
| Both | Original .80 |43/111|67/79|0|110|
| Both | Balanced .80 |57/111|64/79|0|121|
| Both | Balanced equal volume |47/111|63/79|0|110|

The single deletion .80 result clears 10% false acceptance, 90%
known precision and 25% known hits, but fails the planned comparison
to original hits. At equal volume dropping Jan 23 reverses its false
name advantage (13 versus 12), and dropping Jan 26 gives a tie (18).
With both absent, false names increased under every date omission,
by 6–14 at .80 and 2–4 at equal volume. Omissions remove test scores
only. Known controls repeat clips, especially on Jan 23.

## What changed

Replay [#1538](id-verifier.md) and [#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138)
with 5130 enrolled. Hold each date and the omitted labels out before
training. Within each unordered ID pair distribute its original mass
equally over unordered distinct date pairs and uniformly within each
date pair. Apply these weights to standardization and fitting only.
The largest per-clip-pair weight increase ranged from 38.5× to 229.5×
across single folds and 11× to 79.33× across double folds. Rare date
pairs can carry considerable weight.

The equal-volume check ranks balanced winners together across missing
and known trials within a date and task, taking the original number of
answers. It requires the complete test batch. Neither this diagnostic
nor the fixed rule verifies source identity independently of reused,
partly acoustic catalogue labels.

## Replay

Follow [#1399](id-pulse.md) for S01 and S07 inputs (Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0). Tested on Python 3.11, NumPy
2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. Parent logs go to stderr.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_datecells.py ../inputs | cmp - experiments/id-datecells-results.txt
git diff --exit-code -- experiments/id-datecells-decisions.csv
```
