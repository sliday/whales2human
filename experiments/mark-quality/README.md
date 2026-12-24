# Reproduce the paired-mark and vessel-noise checks

[T02 report](../../theories/failed/mark-quality.md) · [Movement plan](visibility-plan.md) · [Label plan](label-plan.md) · [Additional model](click-plan.md)

This is a retrospective observability audit. Plans fabdb36 and 2ae82dd
were recorded locally before scoring. The public copy replaces a stale
administrative line in the movement plan. The later
[composition](composition.md), [fixed-query](visibility-addendum.md)
and [reselection](tolerance-addendum.md) checks are post hoc.
A CSV class was initially read with the wrong key type. The selector
also needed a conversion from calendar dates to year and day-of-year.
Both implementation fixes preserved the planned definitions.

Use CPython 3.12.16 with assertions enabled, numpy 2.3.5,
scipy 1.17.0 and openpyxl 3.1.5. Run from the repository root.
Use the original files without re-saving the workbook or changing line
endings. The scripts check all 11 SHA-256 digests. Source terms and
field credit remain as in [the source ledger](../../SOURCES.md).

- [S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica
  Sperm Whale Project. Save [Assayag et al.'s annotation table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as data/retagged.csv. The separate dataset terms are unclear.
- [S06](../../SOURCES.md#s06-depth-and-posture) from [Jacobs et al. v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. In data/S06 place files starting with sw14_119a, sw14_119b,
  sw15_078b, sw15_078c, sw15_090a, sw15_090b, sw15_091a, sw15_091b
  and ending in prh10.mat.
- [S82R](../../SOURCES.md#s82r-recording-identifiers) from
  [Diamant et al., Project CETI](https://github.com/Project-CETI/Database-for-ship-noise/tree/3c0fe9dc49c08c315995ae92e4de9045e07f2b82).
  Place Results.xlsx and codasp_w_urn.csv in vessel. No separate license
  found. All original files stay outside version control.

```sh
python -B experiments/mark-quality/replay_noise.py data vessel replay
```

Use a new output directory. No manual matching, waveform downloads or
network calls occur in the calculation. The runner makes the parent
experiments directory available to its child scripts for the two baseline
selectors, the workbook join and the matched-movement helpers. The
[matched movement plan](../matched-settling-plan.md) and its two scoring
helpers are shared verbatim with the separate matched-settling submission,
so both analyses can run in either merge order.

Expect four agreement messages and final gains −0.0813644, +0.1025157,
+0.0204254. Multiply differences of fractions by 100 for percentage points.

- visibility.json and motion_check.json hold denominator counts and the
  22 checked movement contrasts. Each implementation starts from original
  tags. Label coverage for the original pairs is 0/102.
- labels.json, label_check.txt and composition.json contain the openpyxl
  and separate cached XML analyses and the post hoc decomposition.
- clicks.json and laplace.json give 47/758 vs 33/356 and coefficients
  0.78686 and 0.78593 using different numerical integration methods.
  The within-REC comparison is +0.01818 over five dates.
- diagnostic.json holds fixed-query counts. tolerance.json and
  tolerance_check.txt check both selectors at 1, 2, 5 and 10 ms.
  april.json explains the dropped April pair. No original data are
  needed beyond the 11 files above.
