# Reproduce the matched motion check

[T02 report](../theories/failed/matched-settling.md) · [Plan](matched-settling-plan.md)

Use CPython 3.12.16 with numpy 2.3.5 and scipy 1.17.0, assertions enabled.
Run from the root with a new output directory. No raw tracks or annotations
are bundled.

1. Save the [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
   as data/retagged.csv. [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665),
   Dominica Sperm Whale Project fieldwork, retagged annotation table.
   Repository Apache 2.0, separate data license unclear. Link only.
2. Place the [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) files in data/S06.
   File names begin with sw14_119a, sw14_119b, sw15_078b, sw15_078c,
   sw15_090a, sw15_090b, sw15_091a and sw15_091b, each ending in prh10.mat.
   [Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024)](https://doi.org/10.1242/jeb.246442),
   CC BY 4.0. We used depth, pitch and three-axis acceleration at 10 Hz.
   The original recount checks all nine SHA-256 values.
3. Run the following from the root, replacing data with your input path.

```sh
python experiments/replay_settling.py data replay
```

This runs both original #1112 baselines, the new scorer and an independent
scalar implementation based on quiet_offsets.windows and two_listeners.
The latter uses exact fractions for day contrasts. Verification compares
all IDs, shifts, four motion indicators, date estimates and sign counts.
Additional checks test boundaries, changes to future movement and
the overlap result by explicit enumeration of compatible sets. The
post hoc nearby-start count uses all annotated S19A starts on either tag.
The new output directory contains reference.txt, offsets.txt, analysis.json,
independent.json, overlap.json and nearby.json. Where packaged, the four
reference JSONs are checked recursively within 1e-10 for floating values.

Expect 111/92/51 at selection, 41 eligible, 89 control uses and 14 joint
pitch hits. Equal-day difference 0.2763888889, excluding April 1
0.0351851852. The exact overlap diagnostic has 480 maximum subsets and
117 reach the target without April 1. The eligible case and control flags
are derived binary results in analysis.json. Each flags list starts with
the case, followed by its control uses in shifts order. Negative shifts
mean earlier in both tracks. All versions use local coda time on 091a as in
[the clock study](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/coda-clock.md).
See [source credits](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md)
and [#1112](https://github.com/DenisSergeevitch/whales2human/pull/1112).
