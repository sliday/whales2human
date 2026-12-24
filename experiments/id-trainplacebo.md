# Crop geometry and four-peak compatibility

Spectrum recovered 19 of 20 compatible sets. A post hoc rule using **crop edges then level also reached 19**, with a different miss. Crop edges followed by spectrum reached 20. Only clip 273 supports a distinction between the two tie-breakers.

[Plan](id-trainplacebo-plan.md) · [Clips](id-trainplacebo-clips.csv) · [Scores](id-trainplacebo-sets.csv) · [Daily totals, omissions and shared detections](id-trainplacebo-results.txt)

The same 20 supported 44.1 kHz mono S07 clips in 20 PCM components from fourtrains already passed template alignment near a half-second onset. Compatibility means the proposed catalogue row admits those four detections. Other rows and other detections may fit. Eight unsupported short clips are outside this comparison. All methods use identical candidates and average over top ties within 1e-12.

| Rank by | Expected compatible | Unique compatible wins | Tied clips | Guaranteed–possible |
|---|---:|---:|---:|---:|
| Normalized spectrum | 19 | 19 | 0 | 19–19 |
| Mean log RMS | 17 | 17 | 0 | 17–17 |
| Both edges | 8.44 | 4 | 16 | 4–20 |
| First alone | 7.52 | 3 | 17 | 4–20 |
| Span alone | 8.64 | 4 | 16 | 4–20 |

The edge loss sums absolute sample offsets of the first detection from 0.5 s and the last from file end minus 0.5 s. Span compares the time between them with file duration minus 1 s. The first-only loss omits the second offset. Every timing rule can include a compatible winner in every clip, so the planned strict rescue criterion fails.

Among 660 compatible–incompatible comparisons from 18 contested clips, spectral and level wins averaged 85.51% and 74.41% with equal clip weights. Even restricting to 144 comparisons sharing both endpoints in 17 clips gave 88.51% and 73.57%. For 0/1/2/3 shared detections, spectrum averaged 93.94/90.30/80.10/90.11% and edges 90.91/74.49/62.98/58.11%. Repeated sets share detections and clips.

## Post hoc tie resolution

[Second plan](id-trainplacebo-ties-plan.md) · [Tier decisions](id-trainplacebo-ties.csv)

Unrestricted level missed clips 273, 298 and 301. Spectrum missed only 298. Restricting to the best crop tier fixed 298 and 301 for level and 298 for spectrum. In clip 273 three sets share endpoints 22112 and 46393. The compatible internal pair 33476 and 41301 had the highest spectral score and lowest level of those three. Omitting Feb 7 erases the entire conditional advantage. Shape and level may both reflect recording quality, detector selection and waveform structure. No source identity or exact physical click sequence is established.

## Replay

Python standard library. Pass the original S07 WAV directory and the experiments directory from this checkout. Three CSV digests are checked. Only frame counts and WAV formats are read.

```
python3 -IB experiments/id_trainplacebo.py ../inputs/S07 experiments | cmp - experiments/id-trainplacebo-results.txt
git diff --exit-code -- 'experiments/id-trainplacebo-*.csv'
```
