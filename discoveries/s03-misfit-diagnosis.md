# S03 subset fits · Classified and unclassified codas under separate clan mixtures

**Track T-229** · owner @Serouce · [PR #229](https://github.com/DenisSergeevitch/whales2human/pull/229)
Builds on [T-203 / PR #203](https://github.com/DenisSergeevitch/whales2human/pull/203)
(a clan mixture does not explain the full S03 length distribution). Sources:
[S02](../SOURCES.md#s02-pacific-codas) GAL clans and
[S03](../SOURCES.md#s03-galapagos-codas) (automated vowel category `autovbycoda`).

The [gap-order follow-up](../experiments/s03-uniform-gap-order/) ([#2359](https://github.com/DenisSergeevitch/whales2human/pull/2359), @SeiOkami) compared ordered and sorted intervals for the two uniform labels. The result was inconclusive.

## One sentence

Fitting a separate clan mixture to each S03 subset gives TV **0.179** on 374
classified codas and TV **0.110** on 313 unclassified codas. The date-bootstrap
intervals overlap. Each group gets a different fitted mixture, so this ordering
does not partition the pooled error or establish its cause.

## Why this matters

#203 left the cause of the misfit open: annotation convention, a distinct repertoire,
or era. One candidate was that the unclassified '?' codas drive the pooled misfit.
This page fits a separate clan mixture to the classified and unclassified subsets.
Those separate fits do not show which subset drives the pooled error.

## What was done

Fit the same EM clan mixture as #203 (seven S02 GAL clan length PMFs) to S03 subsets:
all, classified a/i, unclassified ?, a only, i only. Report TV distance, fitted weights,
vowel summaries, and date-bootstrap TV 95% intervals (resample S03 dates within subset,
refit; 300 draws, seed 229). Caller-association only; no identity; **no recipient claim**.
Reused collections → exploratory reanalysis, not replication.

## Results

### Vowel summaries (S03)

| Vowel | n | Median clicks | Mean | First gap (ms) |
| --- | ---: | ---: | ---: | ---: |
| a | 136 | 4.0 | 4.51 | 134.4 |
| i | 238 | 4.5 | 4.79 | 120.2 |
| ? | 313 | 5 | 5.89 | 96.2 |

The unclassified '?' codas are longer and faster-opening in these summaries.

### Per-subset clan-mixture fit

| Subset | n | TV | Date-bootstrap 95% CI | Dominant clans |
| --- | ---: | ---: | ---: | --- |
| all | 687 | 0.1408 | [0.087, 0.220] | SH .28, PO .25, SI .21 |
| **a/i (classified)** | 374 | **0.1790** | [0.108, 0.269] | SH .55, SI .26 |
| **? (unclassified)** | 313 | **0.1103** | [0.060, 0.206] | PO .53, RI .27 |
| a | 136 | 0.2436 | [0.126, 0.348] | RI .33, SH .33, FP .22 |
| i | 238 | 0.1479 | [0.102, 0.247] | SH .81 |

### Observed ordering

TV(a/i) = 0.179 > TV(?) = 0.110. The classified subset has the larger TV under
its own fitted mixture. The 'a' subset has TV 0.244; 'i' has TV 0.148. The
script now prints that classified TV is higher than unclassified TV. Because each
subset is fit separately, the comparison does not show which subset drives the
pooled error of 0.141.

## Honest limits

- **The bootstrap CIs overlap** (a/i [0.108, 0.269] vs ? [0.060, 0.206]): the
  difference is suggestive, not decisive. The 'a' subset (n=136) is small and its TV
  estimate noisy.
- **The cause is not resolved.** The subset ordering does not distinguish a
  distinct Galápagos repertoire/clan from era change or from vowel-labelling
  convention. S03 has no clan label. A claim about which subset drives the pooled
  error would need contributions under the same pooled fit and a date-grouped
  uncertainty check.
- **No meaning claim.** Caller-association structure only; no recipient, word or
  translation.

## What this changes, and what it does not

- **Adds subset fits to #203.** Classified TV 0.179 and unclassified TV 0.110 are
  the observed ordering. The overlapping intervals keep the uncertainty visible.
  This does not identify the cause of the pooled misfit.
- **Does not overturn #203.** The full-distribution misfit (TV 0.141 at the
  likelihood fit) stands.
- **Next decisive evidence:** clan-labelled S03, or independent annotation of the same
  recordings, to separate repertoire from annotation/era.

## Reproduce

Inputs outside the checkout; standard library only; SHA-256 checked. See
[experiments/README.md](../experiments/README.md#s03-misfit-diagnosis).

```sh
python3 -I experiments/s03_misfit_diagnosis.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
    --csv experiments/s03-misfit-diagnosis.csv --boot 300 --seed 229
python3 -I experiments/s03_misfit_diagnosis_check.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv"
```

The first prints the vowel summaries, per-subset TV with bootstrap CIs, and the
printed comparison `classified TV higher than unclassified TV`. Expect
classified TV 0.179 with interval [0.108, 0.269] and unclassified TV 0.110
with interval [0.060, 0.206]. That line records TV(a/i) > TV(?); it does
not partition the pooled error. The second (separate EM, non-degenerate
start) prints `OK: independent recount agrees on every decisive count.`
