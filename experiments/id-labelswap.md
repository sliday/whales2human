# Refitting after a single name exchange changes more decisions

The [planned sensitivity test](id-labelswap-plan.md) passes for
disruption. Swapping names in one training component changes **1.84%**
of held decisions with a frozen fit and **3.39%** with full refitting.
The difference survives each held-date omission. Almost every change
crosses the refusal boundary. This test assumes an exchange for
diagnosis and does not establish that either catalogue entry is wrong.

## What was exchanged?

Keep [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
block_base single exclusions. The 172 fitting components from #2141
and the 173 stricter recording clocks from #2144 differ only on
66/77/84, a triple under the former and 66/84 plus 77 under the
latter. Require two labelled clips under both definitions with
different enrolled names. The 37 pairs span six dates, with 21
pairing 5560 and 5561. Eligibility uses the complete blocks before
exclusion. Neither clip can come from the held date or carry the
omitted label. No query or feature is changed.

Exchange only the names used in the gallery, keeping pair scores
frozen. Then also refit the scaler and #2141 weighted logistic model
from the exchanged training labels with the same .80 gate.
Name counts within each day and component stay constant. The 302
eligible fold and pair combinations yield 10,592 dependent trials.
A separate replay exchanged the two feature rows while keeping
labels fixed in #2141. All 302 refits reproduced the same answers.

## Equal weight per original query and exclusion

First average over eligible swaps for each query in each fold.
Consequently these are expected counts on the original denominators,
not counts of observed animals.

| Method | Missing false / 190 | Correct / 393 enrolled | Wrong / 393 enrolled | Enrolled refusal |
|---|---:|---:|---:|---:|
| Unchanged | 18 | 139 | 4 | 250 |
| Gallery only | 16.683 | 133.453 | 3.773 | 255.774 |
| Gallery and refit | 20.214 | 132.911 | 2.981 | 257.108 |

Gallery only creates 1.304 missing issues and prevents 2.621. Refitting
creates 5.171 and prevents 2.957 relative to the unchanged model. The
corresponding losses of correct answers are 6.047 and 8.052, offset by
0.500 and 1.964 new hits. Comparing refit directly with the exchanged
gallery gives 13.651 changed decisions out of 583. The two effects do
not simply add.

| Comparison to unchanged | Changed rows / 10,592 | Direct name changes | Distinct query clips | Training pairs with any change |
|---|---:|---:|---:|---:|
| Gallery only | 126 | 1 | 24 | 27/37 |
| Gallery and refit | 215 | 3 | 43 | 32/37 |

Giving each of 144 query components equal weight within each status
changes missing false rates from 9.72% to 8.94% and 10.49% and correct
coverage from 40.28% to 38.80% and 39.08%. The relative coverage
order changes under this weighting. These results cannot justify
deploying either method.

| Held 2005 date | Gallery only changed (%) | Refit changed (%) |
|---|---:|---:|
| Jan 23 | 1.670 | 2.601 |
| Jan 26 | 0 | 2.098 |
| Feb 3 | 3.368 | 4.607 |
| Feb 7 | 0 | 8.333 |
| Feb 17 | 2.455 | 8.036 |
| Feb 18 | 0 | 0.315 |

The largest percentages occur on small dates. Omitting each date
leaves rates of 1.36–2.04% and 3.00–4.29%. Gallery dates can follow
the query. The uniform stress gives every eligible exchange the same
chance within a fold. It cannot establish real mislabelling rates,
physical sources or causation.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Put id-pcmfolds-edges.csv from [#2141](https://github.com/alitsvin/whales2human/tree/a0a91d012083103887596795f7a09ffbc7f5049f/experiments)
and id-sharedmarks-anchors.csv and id-sharedmarks-decisions.csv from
[#2144](https://github.com/alitsvin/whales2human/tree/676467c20b76b8c25db8b325f1bd5dd5f1c78dd2/experiments)
directly in ../inputs. No audio or external scripts required.
The [script](id_labelswap.py) verifies digests and all 583 original
predictions. [Decisions](id-labelswap-decisions.csv) use blank for
refusal. In the [summary](id-labelswap-summary.csv), swap rows give
raw support per changed training block, block rows average swaps per
query component and components gives equal component mass per status.
Per-date and omission rows use the primary weighting. The changed_rows
and distinct clip and block columns always count raw support.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB experiments/id_labelswap.py ../inputs
git diff --exit-code -- experiments/id-labelswap-*.csv
```
