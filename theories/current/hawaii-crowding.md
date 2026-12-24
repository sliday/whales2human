# T-1539 · Crowding and planted coda recovery

@SeiOkami with Codex · [#1919](https://github.com/DenisSergeevitch/whales2human/pull/1919) · Plan: [experiments/hawaii-crowding-plan.md](../../experiments/hawaii-crowding-plan.md) · Reproduction: [experiments/hawaii_crowding.py](../../experiments/hawaii_crowding.py)

## Question

The Hawaii detector's published planted-coda control has a minute-level measure of how many directions were clicking. Does crowding lower recovery of real-path transplants more than recovery of synthetic `made` transplants within the same encounters and nominal level bins? This audits selection in the table. Direction count is only a coarse crowd proxy: it does not identify simultaneous overlap or a listener.

## Result

The fixed comparison uses the five development encounters and four 3-dB bins `[12,15)`, `[15,18)`, `[18,21)` and `[21,24)` dB (lower-edge labels 12, 15, 18 and 21 dB), with equal weight per eligible level cell and then per encounter. Every encounter had observations in all four nominal bins for both classes and both crowd groups. The primary interaction in any-run recovery, `[real(6+)−real(0–2)] − [made(6+)−made(0–2)]`, was `+0.0612, −0.1710, +0.0596, +0.0068, −0.0134` by encounter, mean `−0.0114`. Only two of five encounter contrasts were negative, so the frozen requirement of five negative contrasts failed.

The interaction in coda-run recovery averaged `+0.0648`; exact whole-coda recovery averaged `+0.1281`. Under the frozen plan this is inconclusive, not a consistent negative result: the all-five-sign criterion failed and the outcome definitions disagree. The lower-level 9-dB sensitivity had means `+0.0070` any-run, `+0.1006` coda-run and `+0.1073` exact whole; the 6-dB bin contains real transplants only and cannot supply the four-way comparison. The small negative any-run mean does not hold across encounters or outcome definitions.

**Planting-level correction, 2026-12-24.** Made codas were planted at 9–22 dB by `plant()` in [array_codas.py](../../experiments/array_codas.py). Real-path transplants were planted at 6–24 dB, as documented in the [parent plan](../../experiments/hawaii-codas-plan.md) and implemented in the [generator](../../experiments/hawaii_codas_quality.py). The 21-dB label groups made codas at 21–22 dB and real-path codas at 21–24 dB, giving the classes different level support. As a post-score sensitivity, dropping that bin and retaining the original weighting across the other three bins gives mean any-run interaction **−0.011207** across all five encounters, with three negative contrasts. The full comparison gives −0.011378 with two negative contrasts.

**Post-score diagnostics added after owner review.** Each cell below gives the number of hidden codas at 12, 15, 18 and 21 dB, in that order. The four real-path crowded cells on July 19 contain only 7, 2, 3 and 5 observations.

| Encounter | Real quiet | Real crowded | Made quiet | Made crowded |
|---|---|---|---|---|
| 2017-07-16 | 5, 3, 3, 5 | 31, 25, 16, 22 | 4, 8, 3, 1 | 39, 25, 38, 6 |
| 2017-07-19 | 141, 129, 143, 139 | 7, 2, 3, 5 | 198, 186, 209, 61 | 11, 4, 4, 3 |
| 2017-07-31 | 67, 48, 55, 55 | 16, 17, 12, 13 | 82, 81, 71, 30 | 23, 20, 20, 4 |
| 2017-09-18 | 39, 36, 34, 42 | 46, 27, 50, 36 | 52, 51, 55, 16 | 53, 62, 62, 18 |
| 2017-10-28 | 18, 22, 19, 17 | 51, 42, 34, 46 | 28, 28, 27, 8 | 63, 53, 69, 12 |

The delete-one-encounter jackknife standard errors are 0.042494 for any run, 0.079814 for a coda run and 0.098417 for exact whole recovery. Each equals the sample standard deviation of the five encounter contrasts divided by √5. With only five selected encounters these describe sensitivity to encounter composition.

Across all primary cells pooled by denominator, quiet `made` calls had 1,195/1,199 any-run detections (99.7%), a ceiling that limits a fair low-crowd comparison. Leave-one-encounter-out means are:

| Omitted encounter | Any-run | Coda-run | Exact whole |
| --- | ---: | ---: | ---: |
| 2017-07-16 | -0.029522 | +0.046547 | +0.093521 |
| 2017-07-19 | +0.028526 | +0.128303 | +0.214555 |
| 2017-07-31 | -0.029121 | +0.015914 | +0.106050 |
| 2017-09-18 | -0.015911 | +0.042159 | +0.077768 |
| 2017-10-28 | -0.010862 | +0.091154 | +0.148535 |

Omitting July 19 changes the primary any-run mean from -0.011378 to +0.028526, so that sign is highly dependent on one encounter. Coda-run and exact-whole leave-one-out means stay positive. These diagnostics use the same released controls and were added after the original score; they are not a new frozen test.

`hidden` is the denominator per aggregate cell. In the source generator, each insertion receives exactly one status: whole coda, changed coda, another run type, or lost. The first three counts are mutually exclusive and sum to no more than `hidden`; lost is the remainder. The aggregate scorer checks this bound and reports the remainder. An independent calculation using a separate grouping loop matches every encounter contrast and equal-encounter mean.

## Limits

All observations are reused exploratory controls from the five NOAA HICEAS development encounters. Recovered calls are not independent biological replicates; the comparison is weighted by encounter. `directions` counts pre-planting directions with at least five clicks in a minute, not events overlapping the planted coda. Real donors had been detected before and the controls do not settle performance for unseen caller types, species or recordings. This is a detector audit only: it says nothing about whale behavior or communication.

## Replay

From the repository root with Python 3.11+ and no external packages:

```sh
python -I experiments/hawaii_crowding.py --self-test
python -I experiments/hawaii_crowding.py --score
python -I experiments/hawaii_crowding_recount.py
```

The second command reads only `experiments/hawaii-codas-planted.csv`, whose SHA-256 and generator provenance are frozen in the plan. The independent calculation is `experiments/hawaii_crowding_recount.py`; it prints the leave-one-encounter-out and denominator diagnostics. No source audio or S02 rows are distributed.
