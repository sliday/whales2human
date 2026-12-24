# Replay the three-coda timing check

[T-2356](https://github.com/DenisSergeevitch/whales2human/pull/2356) ·
[Original plan](plan.md) · [Results](../../theories/failed/morse-timing.md)

Use Python 3.11 or newer (checked on 3.12.16), standard library only.
Keep these two unchanged files in a separate folder. Give its path as
`D`. Both implementations check SHA-256 against the [plan](plan.md).

- [S19A](../../SOURCES.md#s19a-retagged-deployment), saved as
  [retagged.csv](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665)
  supplied the retagged annotations. No clear separate data licence. Link only.
- [S01](../../SOURCES.md#s01-dominica-dialogues), saved as
  [sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
  [Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024)](https://doi.org/10.1038/s41467-024-47221-8),
  Project CETI. The [Zenodo copy](https://doi.org/10.5281/zenodo.10817697)
  is listed as CC BY 4.0 in the ledger. Preserve the original line endings.

Shane Gero and the Dominica Sperm Whale Project collected and originally
annotated the recordings. These releases overlap and were previously
examined. No audio or source rows are included. The comparison alphabet
and time ratios follow the International Telecommunication Union's
[ITU-R M.1677-1](https://www.itu.int/dms_pubrec/itu-r/rec/m/r-rec-m.1677-1-200910-i%21%21pdf-e.pdf),
2009, sections 1 and 2. Both mappings to clicks are hypotheses.

From the repository root run

```sh
E=experiments/morse-timing
python3 -I "$E/test_morse.py" "$D"
python3 -I "$E/morse_independent.py" "$D"
python3 -I "$E/check_shuffles.py" "$D"
python3 -I "$E/diagnostics.py" "$D"
```

The first command runs artificial S,O,S and broken-clock checks and prints
aggregate JSON. The second runs a separately written decoder. The third
checks the 1,999 shuffles with that decoder. The fourth adds exploratory
word spacing and shuffles within click count. Expect S19A onset 4, gap 0,
S01 onset 5, gap 0. For S19A, 38 original and 499 count-preserving
shuffles reach four onset matches. No manual classification.

OpenAI Codex wrote the main analysis. A separate agent worked from the plan
without seeing the first implementation. In its first shuffle check the
integer scale 120 was not divisible by seven. Changing it to 840 removed
a discrepancy of one shuffled gap-model hit, 10 down to 9 across 1,999
draws. Both implementations now agree on all four primary shuffle
histograms. No observed count or decision changed.
