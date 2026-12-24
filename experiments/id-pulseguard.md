# Pulse deletion stability loses to ranking by the original score

The [planned veto](id-pulseguard-plan.md) removes 13 of 18 false
issues when the query's catalogue name is missing. It also removes
36 correct answers. At the same **108 decisions**, keeping the highest
original verifier scores within each held date and exclusion removes
one more false issue and keeps one more correct answer. The planned
comparison fails. The small difference disappears without January 23.

## Unchanged queries

| Rule | False / 190 missing | Correct / 393 enrolled | Wrong / 393 enrolled | Issued |
|---|---:|---:|---:|---:|
| Original | 18 | 139 | 4 | 161 |
| Stable under each single deletion | 5 | 103 | 0 | 108 |
| Original score at matched count | 4 | 104 | 0 | 108 |

Only six of 15 folds have any difference in selected decisions. Excluding
January 23 leaves both at four false and 35 correct. Excluding any other
date leaves the original score ahead by one on each measure. Giving
each #2141 component equal weight within each status gives the veto
2.43% false issue, 30.79% correct coverage and 100% enrolled precision,
passing the absolute screens. The matched ranking gives 2.08%, 30.56%
and 100%. The match is on raw volume before component averaging.
Enrolled precision excludes missing-name errors.

The veto recomputes the pooled pulse features after removing each mark
in turn. It keeps timing and the #2144 block_base fit fixed. Each rerun
must issue the original unique winner above or at .80. The comparison
ranks original issues by their winning score in the entire fold. It
requires the batch and decision budget in advance. No label status
enters that ranking. Neither method estimates a probability of identity.

## Substituted queries only

There were 3,322 missing and 8,594 enrolled variants of the #2193
single exclusions over five dates. Each clip and mask has unit mass
across its variants, yielding 78 missing and 184 enrolled units.

| Rule | False | Correct | Wrong | Newly issued donor |
|---|---:|---:|---:|---:|
| Original on substituted data | 11.228 | 44.092 | 0.327 | 5.564 |
| Stable on substituted data | 2.441 | 33.421 | 0.011 | 0.757 |
| Score at matched volume | 2.031 | 33.842 | 0 | 0.280 |

New donor counts use the 262 variants where substitution alone issued
a different row's distinct label that the intact query did not issue.
This column overlaps the other errors. Fractional retention at tied
score cutoffs matches weighted volume. Eight of 13 folds differ. No
donor index was supplied to the veto. Ranking wins here too. This
intervention measures fragility on reused data. Its frequency in real
annotations is unknown. The six held dates can have later references,
the masks reuse clips, and acoustic cues may inform catalogue labels.

[Full results by date](id-pulseguard-results.txt) and
[decisions](id-pulseguard-decisions.csv) include empty answers for
refusal, chronological deletion answers separated by pipes, a binary
guard and score_keep as a retained fraction. All 583 intact decisions
and 11,916 substituted decisions are checked against the earlier runs.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use [#1399 audio](id-pulse.md#replay) in ../inputs/S07. Place
id-pcmfolds-edges.csv from [#2141](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments),
id-sharedmarks-anchors.csv and id-sharedmarks-decisions.csv from
[#2144](https://github.com/alitsvin/whales2human/tree/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments)
and id-crossedmark-decisions.csv from
[#2193](https://github.com/alitsvin/whales2human/tree/6619dd3d35f34ec426b1e8e0a1d41019c152fdcf/experiments)
directly in ../inputs. The local code adapts #2193 extraction and
#2141 fitting, with digest checks and batched predictions.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_pulseguard.py ../inputs > ../pulseguard.txt
cmp ../pulseguard.txt experiments/id-pulseguard-results.txt
git diff --exit-code -- experiments/id-pulseguard-decisions.csv
```
