# Reproduce the gap-order study

[Plan](plan.md) · [Report](../../theories/failed/gap-order.md) · T02 · @eugeneasib

Use Python 3.11 or newer (tested on 3.12), standard library only. Put both
unchanged CSVs in one directory outside the checkout. The plan pins SHA-256.
The two inputs overlap and must never be treated as separate replications.

- S19A. Save [the retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `retagged.csv`. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics, 2026](https://doi.org/10.1080/09524622.2026.2684665). Field recordings by the Dominica Sperm Whale Project. Dataset terms unclear. No redistribution.
- S01. Save [the dialogue table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) as `sperm-whale-dialogues.csv`. Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas with Project CETI, [Nature Communications, 2024](https://doi.org/10.1038/s41467-024-47221-8). Shane Gero and the Dominica Sperm Whale Project collected and originally annotated the data. Sharma, Gero and the team curated them. The [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) is listed as CC BY 4.0 in the source ledger. Link only here.

From the root, replacing DATA_DIR with the input directory, run

```sh
python3 -IB experiments/gap-order/test_gap.py
python3 -IB experiments/gap-order/score.py DATA_DIR
python3 -IB experiments/gap-order/check.py DATA_DIR
python3 -IB experiments/gap-order/audit.py DATA_DIR
```

Five small tests check boundaries, ties, screening, matching and the sign
reference. Expect 150 primary pairs and 5 strict pairs. The pre-specified
block-weighted primary contrasts are +0.133782863 and +0.287491344 s,
reference fractions 224/1024 and 72/1024. The match identifiers hash to
8409b078c081089376341b6a513dd7107b958dfb69b102c55ebb34b591ee4c9d.
Score outputs contrasts in column order. Pooled columns give totals,
including summed waits. Wait contrasts are P minus L and other contrasts
L minus P. The automatic verdict applies only to the two planned tests.
Other variants are diagnostic. The audit script contains post-score checks.

OpenAI Codex wrote the plan, code and report. Another agent implemented
check.py using the plan and source CSVs without consulting score.py. It
uses rational contrasts and independent pair selection. Nine comparisons
agreed on pair digests, seven endpoint differences and both sign tails.
No independent biological sample. Do not share source rows or output
from the optional private --local-examples mode.

The post-score audit also prints the #2317 sensitivity. Expect 48 and 51
nonempty windows, two changes of local label and no A/B reversals.
