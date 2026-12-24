# Pooled late energy can reflect differences between bouts and recording conditions


[T-2546](https://github.com/DenisSergeevitch/whales2human/pull/2546) · @mussolene with Codex · 2026-12-24 · exploratory measurement failure under [T02](../current/shared-rhythm.md)

The pooled 10 to 11 ms energy correlation alone cannot establish click-level agreement. In 15/19 it survives shuffling partners within bouts. In 16/21 the pooled score depends strongly on how the sample is divided, yet some association remains within bouts.

## What was compared

We reused the May 20, 2018 [S04 audio](../../SOURCES.md#s04-may-recordings) from Gubnitsky, Mevorach, Gero, Gruber and Diamant, including both overlapping B views. DSWP and Project CETI field and curation credits are in the ledger. We detected peaks from waveforms without annotation sheets. Treat this as one previously studied encounter, with no independent date reserved. Neither tag identifies the emitter. No listener or behavior is scored.

The [plan](../../experiments/late-tail/plan.md) records the prior search and the post hoc 0.30 cutoff. The score is the rank correlation between tags of the fraction of energy in the late millisecond, relative to a 14 ms window around each peak. Higher contrast means a higher ratio to the local background. It need not mean a higher absolute level or a particular head angle.

| A/B files | Detections A/B | All pairs (rho) | A higher (rho) | B higher or tied (rho) | Pairs at -1 s / +1 s |
| --- | --- | --- | --- | --- | --- |
| 15/19 | 948/1437 | 97 (0.688197) | 48 (0.564698) | 49 (0.827449) | 7 / 7 |
| 16/21 | 555/337 | 82 (0.572403) | 39 (0.125304) | 43 (0.016158) | 1 / 1 |

All retained pairs were scored. The time shifts check accidental matches only. Offsets were selected on these recordings, so the drop cannot independently establish synchrony. Nearby clicks share a scene and may share echoes. The detector enforces 40 ms spacing and the 12 ms tolerance admits timing error. We do not infer silence from unmatched peaks or count 179 pairs as independent encounters.

## Exploratory checks after [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2546#pullrequestreview-6491304862)

A gap over 1 s on A starts a bout. We centred pooled ranks within each bout and correlated the residuals. Separately, replacing each B rank by its bout mean gives the exact expected pooled rho under uniform shuffling within bouts, keeping the original denominator.

| Files | Bouts | Observed | Shuffle mean | Centred | Time vs share A / B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 13 | .688 | .693 | -.056 | -.844 / -.570 |
| 16/21 | 16 | .572 | .351 | .516 | .312 / .060 |

The slow trend in 15/19 can explain its apparent agreement. In 16/21 the median shares rise from .00176 to .01420 on A and .00393 to .03064 on B between the A-higher and B-higher groups. Removing group means from pooled ranks lowers rho to .282. Much of the association is between groups. Splitting on B contrast alone at its median also gives .183 and .042, while A alone gives .481 and .583. Only B in 16/21 has a strong own-contrast association (.602). No general level effect follows.

For 20,000 random 39/43 splits of 16/21, the median subgroup rho was .566 (central 95% .434 to .686). Eight splits had either score below .30 and none had both below. This descriptive control ignores dependence. Resampling whole bouts with replacement 5,000 times and separately omitting one occupied 10 s bin on A at a time gives the following sensitivity ranges (NumPy seed 2546 per scene).

| Files | Group | Bout percentiles 2.5% to 97.5% | Omit one bin |
| --- | --- | --- | --- |
| 15/19 | A higher | -.41 to .85 | .283 to .718 |
| 15/19 | B higher | .34 to .96 | .769 to .911 |
| 16/21 | A higher | -.57 to .67 | -.189 to .314 |
| 16/21 | B higher | -.28 to .36 | -.112 to .121 |

Both 16/21 point estimates miss the post hoc .30 floor. Only the B-higher score stays below it for every omitted bin. These ranges describe one encounter.

We screened 88 features on these data. The selected bin has the largest positive pooled rho of 14 bins in 16/21. Selection can inflate apparent agreement. Each column gives the start in ms of a 1 ms bin.

| Files | -1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 15/19 | .118 | .114 | .345 | .345 | .714 | -.063 | .421 | .863 | .446 | .097 | .623 | .688 | .522 | .748 |
| 16/21 | -.047 | -.186 | -.624 | -.844 | .328 | -.567 | -.844 | .392 | .144 | -.624 | -.053 | .572 | -.467 | -.472 |

At 1,500 m/s the delay would correspond to 15 to 16.5 m of extra path. A surface return or a later pulse near twice the internal pulse interval is possible. Neither was measured. A mixture of recording geometries, different sources, noise or restricted range after splitting could all contribute. We retire the use of pooled agreement alone to justify this feature. [Pulse views](../../discoveries/pulse-views.md), [wearer attribution](wearer-physics.md) and [PR 1987](https://github.com/DenisSergeevitch/whales2human/pull/1987) concern related but different measurements. This test does not alter those findings. A new test needs independent encounters and source locations verified without the energy feature.

## Reproduce

Obtain the four original FLACs from [S04](../../SOURCES.md#s04-may-recordings) outside the checkout. The file terms are unclear. Check with the providers before reuse.

| File | Public Drive ID |
| --- | --- |
| sw140a_Coda_15.flac | `1QkmCfDL35eTLE6vNf59HyI46lxTiWTbp` |
| sw140b_Coda_19.flac | `1eaZReWQArZxxszkEoo7uT-YPMz7a9DEs` |
| sw140a_Coda_16.flac | `1bQgLKQp41Pcg_-0nA_tHaHtfEa4t5ezI` |
| sw140b_Coda_21.flac | `10noC5iPSy2w9jBnmE7JmMsBan80RSosZ` |

Use Python 3.14, NumPy 2.4.2, SciPy 1.17.1 and ffmpeg 8.1.2. Set AUDIO_DIR to their containing directory and run from the repository root.

```sh
python3 -I experiments/late-tail/replay.py "$AUDIO_DIR"
```

The [script](../../experiments/late-tail/replay.py) checks four SHA-256 digests before using each file and prints the table values. Codex reimplemented the calculation from FLAC and compared all six correlations and counts against an earlier pipeline that used stored peak times and full feature vectors. All matched to six decimals. Both paths use SciPy. This is a computational cross-check by the same agent. The linked independent recount reproduced the original values. There is no biological replication.
