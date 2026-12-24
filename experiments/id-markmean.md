# Averaging over plausible alignments loses 11 reranked hits

[Plan](id-markmean-plan.md) · [Query decisions](id-markmean-queries.csv) · [Individual deletions](id-markmean-decisions.csv) · [Strata and omissions](id-markmean-summary.csv)

All 231 clips remain. Each of the 64 ambiguous clips contributes one vector, averaged across distinct maximum-hit detection sets. Average all 40 coordinates after extraction without weighting duplicate alignments. Seventeen expected lags are fractional samples with no direct peak interpretation. Apply the same representation to historical training, gallery and current queries with frozen #2221 chronology and component masks.

| Natural schedule | Original hits | Mean hits | Original errors | Mean errors | Original refusals | Mean refusals |
|---|---:|---:|---:|---:|---:|---:|
| Leader | 73 | 69 | 71 | 75 | 0 | 0 |
| Direct reranker | 92 | 81 | 52 | 63 | 0 | 0 |
| .80 | 32 | 33 | 11 | 11 | 101 | 100 |
| .80 and agreement | 31 | 31 | 3 | 8 | 110 | 105 |

The direct classifier loses 15 hits and gains four on the same 144 queries. Of these, 132 were enrolled and 12 new (5130 on 1 February). Agreement errors rise from three naturally absent to seven absent plus one enrolled. Direct hits change for 5560 (40→36) and 5561 (19→12). Results stay at 27 for 5703, six for 5727 and zero for 5130. Net declines are limited to 1 February (14→7) and 3 February (30→26). Excluding either date or either affected label leaves a loss of four or seven. The 111 unique queries lose seven hits despite unchanged query vectors.

The 305 repeated mask decisions include 161 enrolled, 132 hidden and 12 naturally absent. Direct hits change from 124 to 122. The agreement gate goes from 38 to 39 hits, 251 to 249 refusals, 13 to 13 hidden errors and three to four naturally absent errors. No enrolled errors occur with this gate on these masks.

## Query sensitivity under fixed mean history

Remove one admissible set at a time from the query average. Count a request once if any deletion changes the decision. Variants share fitted models per fold and finalist pair.

| Schedule | Sets | Requests | Direct changed | Gate changed |
|---|---:|---:|---:|---:|
| Natural | 2 | 24 | 5 | 0 |
| Natural | 3 | 9 | 1 | 0 |
| Masked | 2 | 53 | 6 | 5 |
| Masked | 3 | 22 | 0 | 5 |

Of six natural changes, three lose a correct direct choice and three gain one. Just one of the 33 ambiguous natural queries passed agreement to begin with. Its apparent stability mostly reflects refusal. In masks four correct gate decisions can be lost and one gained. Masks and deletion variants overlap. Equal weighting fails the planned improvement criterion. No physical center or identity is verified.

## Replay

Use the [markfit](id-markfit.md) environment with D at ../inputs and R at ../research-id-runoff/experiments. Use S07 in D/S07, #2141 edges, markambiguity b5058e110 sets and #2221 decisions in R. The extractor and fitting functions follow [markstress](id-markstress.md). Verify original vectors and all original leader, direct, threshold and gate decisions before averaging. A zero deletion index denotes the complete mean. Positive indices follow input order within clip starting at one.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_markmean.py ../inputs experiments/id-markambiguity-sets.csv ../inputs/id-pcmfolds-edges.csv ../research-id-runoff/experiments
git diff --exit-code -- 'experiments/id-markmean-*.csv'
```
